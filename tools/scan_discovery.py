"""Static action/script reachability. No module text is ever evaluated.

Coverage model. Recognized calls (interpreters, wrappers, sourcing, imports and
process APIs) refine resolution: they supply the exact working directory,
import roots and language. They never bound coverage:

1. Every literal (a shell word after quote removal, a Python string constant
   or an action YAML scalar) that names a tracked shell, PowerShell or Python
   script is included and traversed, resolved against every candidate base,
   whatever consumes it. So is every local Python module that a literal `-m`
   operand names or a literal `-c` operand imports.
2. Indirection that the model does not resolve fails with a source diagnostic.
3. In a test source that only unittest selection and other test sources reach,
   an unresolved process launch, execution literal or dynamic load is a
   boundary observation instead of a diagnostic, provided every unittest
   invocation that selects it provably starts without the workflow command
   file variables.
"""
from __future__ import annotations

import ast
from collections import deque
from fnmatch import fnmatchcase
from functools import cached_property, lru_cache
import hashlib
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import shlex
import subprocess
import sys
import tomllib

import yaml

from delivery_runtime import DeliveryError, clean


class ForwardedWrapperErrors(DeliveryError):
    """One diagnostic for each failing call site of a forwarding wrapper."""

    def __init__(self, messages):
        super().__init__(messages[0])
        self.messages = list(messages)


class UnauthorizedPinnedSourceError(DeliveryError):
    """A pinned-source request targets a gitlink not authorized by committed setup."""

FORMATS = {".yml": "yaml", ".yaml": "yaml", ".sh": "bash", ".bash": "bash",
           ".ps1": "powershell", ".psm1": "powershell", ".py": "python",
           ".js": "javascript", ".mjs": "javascript", ".cjs": "javascript",
           ".ts": "typescript", ".mts": "typescript", ".cts": "typescript",
           ".jsx": "javascript", ".tsx": "typescript"}
SCRIPTS = {"bash", "powershell", "python", "javascript", "typescript"}
MAX_FILES = 2000
MAX_BYTES = 32 * 1024 * 1024
MAX_LITERAL = 4096
MAX_PYTHON_PROOF_NODES = 16384
# Environment variables that change which local Python sources are imported,
# an environment-file selector that can set them, and the PowerShell module and
# shell cd search paths, which redirect name-based module and directory lookup.
RESOLUTION = {"PYTHONPATH", "PYTHONHOME", "PYTHONSAFEPATH", "PYTHONUSERBASE", "UV_ENV_FILE", "PSMODULEPATH",
              "CDPATH", "NODE_PATH", "NODE_OPTIONS", "NPM_CONFIG_SCRIPT_SHELL", "NPM_CONFIG_NODE_OPTIONS",
              "NPM_CONFIG_USERCONFIG", "NPM_CONFIG_GLOBALCONFIG", "NPM_CONFIG_PREFIX", "NPM_CONFIG_WORKSPACE",
              "HEXALITH_CI_PYTHON"}
ENVIRON = {"os.environ", "os.environb"}
ENVIRON_WRITES = {"setdefault", "update", "__setitem__", "__ior__"}
MODULE = re.compile(r"[A-Za-z_][\w-]*(?:\.[A-Za-z_][\w-]*)*")
# Python modules that run tracked module files by convention: test discovery.
TEST_RUNNERS = {"pytest": "pytest", "py.test": "pytest", "unittest": "unittest", "nose2": "nose2"}
# unittest command-line flags that take no value and select no tests.
UNITTEST_FLAGS = {"-v", "--verbose", "-q", "--quiet", "-f", "--failfast", "-c", "--catch", "-b", "--buffer", "--locals"}
DOTTED_NAME = re.compile(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*")
# Commands that execute their operand after this many fixed positional values.
WRAPPERS = {"env": 0, "exec": 0, "command": 0, "builtin": 0, "coproc": 0, "time": 0, "nohup": 0, "nice": 0,
            "sudo": 0, "doas": 0, "setsid": 0, "stdbuf": 0, "ionice": 0, "unbuffer": 0, "xargs": 0,
            "timeout": 0, "flock": 1, "chrt": 1}
TIMEOUT_DURATION = r"[0-9]+(?:\.[0-9]+)?[smhd]?"
DOTNET_BUILD_OPERATIONS = ("build", "pack", "restore", "msbuild")
DOTNET_NUGET_VERIFY_VALUE_FLAGS = {"--certificate-fingerprint", "-v", "--verbosity"}
DOTNET_NUGET_VERIFY_FLAGS = {"--all"} | DOTNET_NUGET_VERIFY_VALUE_FLAGS
# Windows process-tree termination forms that execute no tracked code.
TASKKILL_OPERATIONS = (
    ("taskkill", "/PID", None, "/T", "/F"),
    ("taskkill", "/PID", None, "/F", "/T"),
    ("taskkill", "/F", "/T", "/PID", None),
    ("taskkill", "/T", "/F", "/PID", None),
)
TASKKILL_EXECUTABLES = {"taskkill", "taskkill.exe", "taskkill.cmd", "taskkill.bat", "taskkill.com"}
DOCKER_EXECUTABLES = {"docker", "docker.exe", "docker.cmd", "docker.bat", "docker.com"}
GIT_EXECUTABLES = {"git", "git.exe", "git.cmd", "git.bat", "git.com"}
ASPIRE_EXECUTABLES = {"aspire", "aspire.exe", "aspire.cmd", "aspire.bat", "aspire.com"}
DAPR_EXECUTABLES = {"dapr", "dapr.exe", "dapr.cmd", "dapr.bat", "dapr.com"}
OPENSSL_EXECUTABLES = {"openssl", "openssl.exe", "openssl.cmd", "openssl.bat", "openssl.com"}
PYTHON_EXECUTABLES = {"python", "python3", "python.exe", "python3.exe", "python.cmd", "python3.cmd", "python.bat", "python3.bat"}
# Distinct operand sets discovered for one (directory, recipe) npm invocation.
MAX_NPM_OPERAND_SETS = 32
# These Docker forms manage image data, read-only metadata, and stopped containers
# without running arbitrary module code. Match the literal operation and option positions in argv.
DOCKER_DATA_OPERATIONS = (
    ("docker", "pull", "--platform", "linux/amd64", None),
    ("docker", "create", "--network", "none", None, "/bin/true"),
    ("docker", "create", None, "/sentry"),
    ("docker", "cp", None, None),
    ("docker", "rm", None),
    ("docker", "rm", "-f", None),
    ("docker", "rm", "--force", None),
    ("docker", "stop", "--time", "15", None),
    ("docker", "inspect", None),
    ("docker", "volume", "inspect", None),
    ("docker", "ps", "--all", "--quiet", "--no-trunc"),
    ("docker", "exec", None, "redis-cli", "-n", None, "DBSIZE"),
    ("docker", "exec", None, "redis-cli", "--raw", "INFO", "server"),
)
SIMPLE_SHELL_PARAMETER = r"\$(?:\{[A-Za-z_]\w*\}|[A-Za-z_]\w*)"
SIMPLE_SHELL_PARAMETER_UNQUOTED = (
    r"\$(?:\{[A-Za-z_]\w*(?:(?::-|-|:\?|\?)[A-Za-z0-9_./:+=-]*|(?:#{1,2}|%{1,2})[A-Za-z0-9_./:*?-]+|\[(?:[0-9]+|@|\*)\])?\}|"
    r"\{[1-9](?:(?::-|-|:\?|\?)[A-Za-z0-9_./:+=-]*)?\}|[A-Za-z_]\w*|[1-9?#!@*])"
)
SIMPLE_SHELL_PARAMETER_READ = (
    r"\$(?:\{[A-Za-z_]\w*(?:(?::-|-|:\?|\?)[A-Za-z0-9_./:+ =?-]*|(?:#{1,2}|%{1,2})[A-Za-z0-9_./:*?-]+|\[(?:[0-9]+|@|\*)\])?\}|"
    r"\{[1-9](?:(?::-|-|:\?|\?)[A-Za-z0-9_./:+ =?-]*)?\}|\{[*@]:[ \t]+-[1-9][0-9]*\}|[A-Za-z_]\w*|[1-9?#!@*])"
)
BASH_STRING_OPERAND = (
    rf'''(?:[A-Za-z0-9_./*?+=:-]+|{SIMPLE_SHELL_PARAMETER_UNQUOTED}|'[^']*'|"(?:[^"\\$`]|{SIMPLE_SHELL_PARAMETER_READ})*")+'''
)
BASH_REGEX_OPERAND = (
    rf'''(?:[^\s;&|`$()<>'"]|\$(?![({{A-Za-z0-9_@#?*!-])|\([A-Za-z0-9_\[\]{{\}}\.\*\+\?\^\$\-\|\:\\,]+\)|"(?:[^"\\$`]|{SIMPLE_SHELL_PARAMETER_READ})*"|'[^']*')+'''
)
BASH_STRING_COMPARISON = (
    rf"(?:![ \t]+)?(?:-(?:n|z|e|f|d|L|h|r|w|x|s)[ \t]+{BASH_STRING_OPERAND}|"
    rf"{BASH_STRING_OPERAND}[ \t]+(?:==|!=|=)[ \t]+{BASH_STRING_OPERAND}|"
    rf"{BASH_STRING_OPERAND}[ \t]+(?:-(?:eq|ne|lt|le|gt|ge))[ \t]+{BASH_STRING_OPERAND}|"
    rf"{BASH_STRING_OPERAND}[ \t]+=~[ \t]+{BASH_REGEX_OPERAND})"
)
BASH_STRING_TEST = re.compile(
    r"[ \t]*(?:(?:if|elif|then|do|else|while|until|!)[ \t]+)*\[\[[ \t]+"
    rf"{BASH_STRING_COMPARISON}(?:[ \t]+(?:&&|\|\|)[ \t]+{BASH_STRING_COMPARISON})*"
    r"[ \t]+\]\]"
)
# A pipe or ampersand immediately after a redirection operator is not a
# command boundary. Do not retry at a later character of the same operator.
BASH_LIST_OPERATORS = re.compile(r"(?<![<>&|;])[;&|]+")
BASH_TEST_END = re.compile(r"[ \t]*(?:[;&|]|\Z)")
BASH_SHEBANG = re.compile(r"#![ \t]*(?:/(?:usr/)?bin/bash|/usr/bin/env[ \t]+(?:-S[ \t]+)?bash)(?:[ \t]|\Z)")
BASH_ENUM_ARGUMENT_GUARD = (
    r'(?P<option>[a-z][a-z0-9_]*)="\$\{1-[A-Za-z0-9_-]+\}"\n'
    r'if \(\( \$# > 1 \)\) \|\| \[\[ "\$(?P=option)" != [A-Za-z0-9_-]+'
    r' && "\$(?P=option)" != [A-Za-z0-9_-]+ \]\]; then\n'
    r'[ \t]+echo "[A-Za-z0-9_./: |\[\]-]+" >&2\n'
    r'[ \t]+exit [1-9][0-9]?\nfi\n'
)
SOURCE_RELATIVE_PROLOGUE = re.compile(
    r'\A#!/usr/bin/env bash\nset -euo pipefail\n(?:[ \t]*(?:#[^\n]*)?\n)*'
    rf'(?:(?P<guard>{BASH_ENUM_ARGUMENT_GUARD})(?:[ \t]*(?:#[^\n]*)?\n)*)?'
    r'(?P<assignment>(?P<root>[a-z][a-z0-9_]*)="\$\(cd "\$\(dirname "\$\{BASH_SOURCE\[0\]\}"\)'
    r'(?P<parents>(?:/\.\.){1,8})" && pwd\)")\n'
    r'(?P<scratch>[a-z][a-z0-9_]*)="\$\(mktemp -d\)"\n'
    r'''trap 'rm -rf "\$(?P=scratch)"' EXIT\ncd "\$(?P=root)"$''', re.M)
BASH_SOURCE_DIR_ASSIGN = re.compile(
    r'^[ \t]*(?P<var>[A-Za-z_][A-Za-z0-9_]*)=(?P<q>"?)\$\(cd(?:[ \t]+--)?[ \t]+"'
    r'\$\(dirname(?:[ \t]+--)?[ \t]+"\$\{BASH_SOURCE\[0\]\}"\)'
    r'(?P<parents>(?:/\.\.){0,8})"[ \t]+&&[ \t]+pwd\)(?P=q)[ \t]*$'
)
BASH_DERIVED_DIR_ASSIGN = re.compile(
    r'^[ \t]*(?P<var>[A-Za-z_][A-Za-z0-9_]*)=(?P<q>"?)\$\(cd(?:[ \t]+--)?[ \t]+"'
    r'\$(?P<base>[A-Za-z_][A-Za-z0-9_]*)(?P<parents>(?:/\.\.){1,8})"[ \t]+&&[ \t]+pwd\)(?P=q)[ \t]*$'
)
BASH_LITERAL_ARRAY_START = re.compile(r"[ \t]*(?P<name>[a-z][a-z0-9_]*)=\(")
BASH_LITERAL_ARRAY_LINE = re.compile(r"[A-Za-z0-9_./ \t-]*(?P<close>\)[ \t]*)?")
BASH_SAFE_ARRAY_ASSIGN = re.compile(
    r"^[ \t]*(?:local[ \t]+)?(?P<name>[A-Za-z_][A-Za-z0-9_]*)(?P<op>\+?=)\((?P<body>[^()`]*)\)[ \t]*$"
)
# After the stdin marker Python treats these words as arguments to the body.
# Quoted parameter expansion cannot add shell words or redirect the input.
PYTHON_HEREDOC = re.compile(
    r"""[ \t]*(?:if[ \t]+)?python(?:3(?:\.\d+)?)?[ \t]+-"""
    rf"""(?:[ \t]+(?:[A-Za-z0-9_./-]+|"(?:[^"\\$`]|{SIMPLE_SHELL_PARAMETER_READ})*"))*"""
    r"""[ \t]+<<[ \t]*(?P<quote>['"])[A-Za-z_]\w*(?P=quote)"""
    r"""(?:[ \t]+(?:>/dev/null|2>&1|>&2|[12]?>/dev/null))*[ \t]*""")
PYTHON_HEREDOC_ASSIGN = re.compile(
    r"""^[ \t]*(?P<var>[A-Za-z_][A-Za-z0-9_]*)=(?P<oq>"?)\$\(python(?:3(?:\.\d+)?)?[ \t]+-"""
    rf"""(?:[ \t]+(?:[A-Za-z0-9_./-]+|"(?:[^"\\$`]|{SIMPLE_SHELL_PARAMETER_READ})*"))*"""
    r"""[ \t]+<<[ \t]*(?P<quote>['"])(?P<delim>[A-Za-z_]\w*)(?P=quote)[ \t]*$"""
)
# Safe built-in PowerShell data/filesystem/pipeline cmdlets whose operands do
# not execute commands or change script resolution (inner AST nodes of script
# blocks and subexpressions are still visited by scan_powershell.ps1).
PS_SAFE_DATA_CMDLETS = frozenset({
    "echo", "write-output", "write-host", "write-warning", "write-verbose",
    "write-error", "write-debug", "write-information",
    "cat", "get-content", "out-file", "out-null", "out-string",
    "join-path", "split-path", "test-path", "resolve-path", "get-childitem", "get-item",
    "get-filehash",
    "select-object", "sort-object", "group-object", "measure-object", "compare-object",
    "select-string", "convertfrom-json", "convertto-json", "test-json",
    "format-table", "format-list", "get-date", "get-member", "where-object",
})
# Built-in PowerShell command-execution, type-loading, module, alias, drive,
# location, variable, and provider-mutation cmdlets/aliases that a file-local
# function definition must never shadow and that never qualify as safe data cmdlets.
PS_UNSHADOWABLE_COMMANDS = frozenset({
    "invoke-expression", "iex", "eval", "invoke-command", "icm", "invoke-item", "ii",
    "start-process", "saps", "start", "start-job", "sajb", "start-threadjob",
    "add-type", "import-module", "ipmo", "import-clixml",
    "set-alias", "sal", "new-alias", "nal", "import-alias", "ipal", "remove-alias",
    "new-psdrive", "ndr", "remove-psdrive", "rdr",
    "set-location", "push-location", "pop-location", "cd", "sl", "chdir", "pushd", "popd",
    "set-item", "si", "new-item", "ni", "remove-item", "ri", "clear-item", "cli",
    "copy-item", "cpi", "cp", "copy", "move-item", "mi", "mv", "move", "rename-item", "rni", "ren",
    "set-content", "sc", "add-content", "ac", "clear-content", "clc",
    "set-itemproperty", "sp", "new-itemproperty", "remove-itemproperty", "rp",
    "clear-itemproperty", "clp", "copy-itemproperty", "cpp", "move-itemproperty", "mp",
    "rename-itemproperty", "rnp",
    "set-variable", "sv", "new-variable", "nv", "remove-variable", "rv", "clear-variable", "clv",
    "foreach-object", "%",
})
PS_SAFE_STATIC_METHODS = {
    "string": frozenset({"isnullorwhitespace", "isnullorempty", "join", "concat", "equals", "compare", "format"}),
    "system.string": frozenset({"isnullorwhitespace", "isnullorempty", "join", "concat", "equals", "compare", "format"}),
    "regex": frozenset({"match", "matches", "ismatch", "replace", "escape", "split", "new"}),
    "system.text.regularexpressions.regex": frozenset({"match", "matches", "ismatch", "replace", "escape", "split", "new"}),
    "path": frozenset({"getfullpath", "getrelativepath", "combine", "join", "getfilename",
                       "getfilenamewithoutextension", "getdirectoryname", "getextension",
                       "changeextension", "ispathrooted"}),
    "system.io.path": frozenset({"getfullpath", "getrelativepath", "combine", "join", "getfilename",
                                 "getfilenamewithoutextension", "getdirectoryname", "getextension",
                                 "changeextension", "ispathrooted"}),
    "file": frozenset({"readalltext", "readalllines", "readallbytes", "exists"}),
    "system.io.file": frozenset({"readalltext", "readalllines", "readallbytes", "exists"}),
    "directory": frozenset({"exists", "getfiles", "getdirectories", "createdirectory"}),
    "system.io.directory": frozenset({"exists", "getfiles", "getdirectories", "createdirectory"}),
    "convert": frozenset({"tobase64string", "frombase64string", "toint32", "toint64", "toboolean"}),
    "system.convert": frozenset({"tobase64string", "frombase64string", "toint32", "toint64", "toboolean"}),
    "encoding": frozenset({"getbytes", "getstring", "new"}),
    "system.text.encoding": frozenset({"getbytes", "getstring", "new"}),
    "utf8encoding": frozenset({"getbytes", "getstring", "new"}),
    "system.text.utf8encoding": frozenset({"getbytes", "getstring", "new"}),
    "sha256": frozenset({"hashdata", "create"}),
    "system.security.cryptography.sha256": frozenset({"hashdata", "create"}),
    "randomnumbergenerator": frozenset({"fill"}),
    "system.security.cryptography.randomnumbergenerator": frozenset({"fill"}),
    "bitconverter": frozenset({"touint64", "toint64", "toint32", "tostring"}),
    "system.bitconverter": frozenset({"touint64", "toint64", "toint32", "tostring"}),
    "math": frozenset({"min", "max", "round", "floor", "ceiling", "abs"}),
    "system.math": frozenset({"min", "max", "round", "floor", "ceiling", "abs"}),
    "guid": frozenset({"newguid", "parse", "tryparse"}),
    "system.guid": frozenset({"newguid", "parse", "tryparse"}),
    "datetime": frozenset({"parse", "tryparse", "utcnow"}),
    "system.datetime": frozenset({"parse", "tryparse", "utcnow"}),
    "datetimeoffset": frozenset({"parse", "tryparse", "utcnow"}),
    "system.datetimeoffset": frozenset({"parse", "tryparse", "utcnow"}),
    "timespan": frozenset({"fromseconds", "frommilliseconds", "parse", "tryparse"}),
    "system.timespan": frozenset({"fromseconds", "frommilliseconds", "parse", "tryparse"}),
    "uri": frozenset({"trycreate", "new"}),
    "system.uri": frozenset({"trycreate", "new"}),
    "version": frozenset({"parse", "tryparse", "new"}),
    "system.version": frozenset({"parse", "tryparse", "new"}),
    "jsonserializer": frozenset({"serialize", "deserialize"}),
    "system.text.json.jsonserializer": frozenset({"serialize", "deserialize"}),
    "jsondocument": frozenset({"parse"}),
    "system.text.json.jsondocument": frozenset({"parse"}),
    "char": frozenset({"isletter", "isdigit", "iswhitespace", "iscontrol"}),
    "system.char": frozenset({"isletter", "isdigit", "iswhitespace", "iscontrol"}),
    "int": frozenset({"parse", "tryparse"}),
    "int32": frozenset({"parse", "tryparse"}),
    "int64": frozenset({"parse", "tryparse"}),
    "double": frozenset({"parse", "tryparse"}),
    "decimal": frozenset({"parse", "tryparse"}),
    "bool": frozenset({"parse", "tryparse"}),
    "byte[]": frozenset({"new"}),
}
PS_SAFE_GENERIC_CTORS = re.compile(
    r"^(?:system\.collections\.generic\.)?(?:list|hashset|dictionary|sortedset|sorteddictionary)\[[a-z0-9_.,\[\]\s]+\]\Z"
)
PS_SAFE_INSTANCE_METHODS = frozenset({
    "add", "addrange", "remove", "removeall", "clear", "contains", "containskey",
    "containsvalue", "trygetvalue", "startswith", "endswith", "substring", "trim",
    "trimstart", "trimend", "replace", "split", "tolower", "tolowerinvariant",
    "toupper", "toupperinvariant", "indexof", "lastindexof", "padleft", "padright",
    "tostring", "equals", "compareto", "toarray", "tolist", "sort", "reverse",
    "count", "any", "getattribute", "trygetproperty", "enumeratearray",
    "enumerateobject", "getstring", "getint32", "getint64", "getboolean",
    "getdouble", "getdecimal", "getrawtext", "getvaluekind", "hasproperty",
    "keys", "values", "append", "appendline", "insert", "getvalue", "dispose",
    "clone", "copyto",
})
SHELL_SAFE_DATA_UTILITIES = frozenset({
    "echo", "printf", "cat", "[", "[[", "test",
    "rm", "rmdir", "cp", "mv", "touch", "chmod", "sleep",
    "tail", "head", "wc", "cut", "uniq", "tr", "basename",
    "dirname", "realpath", "readlink", "date", "mktemp", "true", "false",
    "exit", "return", "seq", "stat", "sha256sum", "jq",
    "kill", "wait", "tee", "cmp", "pwd", "nproc", "uname", "lscpu",
})
SHELL_SUBSHELL_PURE_UTILITIES = frozenset({
    "echo", "printf", "cat", "[", "[[", "test",
    "tail", "head", "wc", "cut", "uniq", "tr", "basename",
    "dirname", "realpath", "readlink", "date", "mktemp", "true", "false",
    "seq", "stat", "sha256sum", "jq", "cmp", "pwd", "nproc", "uname", "lscpu",
})
BASH_UNSHADOWABLE_FUNCTIONS = (
    SHELL_SAFE_DATA_UTILITIES | {"cd", "pushd", "popd", "eval", "exec", "source", ".", "export", "declare",
                                 "typeset", "readonly", "local", "read", "trap", "find", "grep", "sed", "awk",
                                 "sort", "ps", "curl", "git", "docker", "dotnet", "aspire", "dapr", "node",
                                 "nodejs", "npm", "npx", "playwright", "python", "python3", "for", "case",
                                 "if", "then", "else", "elif", "fi", "while", "until", "do", "done", "esac"}
)


def safe_powershell_member(event):
    """Allow only curated pure/data static and instance .NET methods in PowerShell."""
    member = event.get("member", "").lower()
    if not member:
        return False
    if event.get("static"):
        type_name = event.get("type", "").strip().lower()
        if member in PS_SAFE_STATIC_METHODS.get(type_name, ()):
            return True
        return member == "new" and bool(PS_SAFE_GENERIC_CTORS.fullmatch(type_name))
    return member in PS_SAFE_INSTANCE_METHODS


def safe_powershell_foreach(words):
    """Allow ForEach-Object only with script-block operands, never -MemberName or method names."""
    index = 1
    while index < len(words):
        word = words[index]
        if word["type"] == "CommandParameterAst":
            param = word["value"].lower()
            if param in {"-process", "-begin", "-end"}:
                index += 1
                if index >= len(words) or words[index]["type"] != "ScriptBlockExpressionAst":
                    return False
                index += 1
                continue
            return False
        if word["type"] != "ScriptBlockExpressionAst":
            return False
        index += 1
    return len(words) > 1


# Words that only introduce the next command of a list, condition or block.
KEYWORDS = {"then", "do", "else", "if", "elif", "while", "until", "!", "&", "{", "}", "try", "catch", "finally"}
SHELLS = {"bash": "bash", "sh": "bash", "dash": "bash", "zsh": "bash", "ksh": "bash",
          "pwsh": "powershell", "powershell": "powershell"}
OTHER_LANGUAGES = {".rb", ".pl", ".pm", ".php"}
COMMAND_APIS = {"subprocess.run", "subprocess.call", "subprocess.Popen", "subprocess.check_call",
                "subprocess.check_output", "subprocess.getoutput", "subprocess.getstatusoutput",
                "os.system", "os.popen", "runpy.run_path", "runpy.run_module"}
UNSUPPORTED_PREFIXES = ("os.exec", "os.spawn", "os.posix_spawn", "asyncio.create_subprocess_",
                        "asyncio.subprocess.create_subprocess_", "pty.spawn")
UNSUPPORTED_CALLS = {"importlib.util.spec_from_file_location", "importlib.machinery.SourceFileLoader",
                     "importlib.machinery.SourcelessFileLoader", "exec", "eval", "compile"}
PROCESS_MODULES = {"subprocess", "os", "runpy", "importlib", "importlib.util", "importlib.machinery",
                   "asyncio", "pty", "contextlib", "functools", "builtins", "__builtins__"}
# Calls that change the working directory, environment or import path.
MUTATORS = {"os.chdir", "os.fchdir", "contextlib.chdir", "os.putenv", "site.addsitedir", "dotenv.load_dotenv",
            *(environ + "." + write for environ in ENVIRON for write in ENVIRON_WRITES)}
# Builtins that inspect a process/import API without invoking it.
BENIGN = {"hasattr", "isinstance", "issubclass", "callable", "print", "repr", "str", "id", "type", "dir", "len",
          "bool"}
# uv run options, so that an option value never becomes the child command.
UV_FLAGS = {"--locked", "--frozen", "--no-sync", "--isolated", "--no-project", "--script", "-s", "--gui-script",
            "--quiet", "-q", "--verbose", "-v", "--offline", "--no-cache", "-n", "--native-tls", "--all-extras",
            "--no-dev", "--dev", "--active", "--no-active", "--exact", "--inexact", "--no-env-file",
            "--no-editable", "--all-packages", "--all-groups", "--no-default-groups", "--only-dev",
            "--compile-bytecode", "--refresh", "--reinstall", "--upgrade", "-U", "--no-build-isolation",
            "--no-build", "--no-binary", "--no-config", "--no-python-downloads", "--managed-python",
            "--no-managed-python", "--preview", "--no-preview", "--no-progress", "--show-resolution",
            "--no-sources", "--no-index", "--system-certs"}
UV_VALUES = {"--python", "-p", "--project", "--with", "-w", "--with-editable", "--with-requirements", "--extra",
             "--group", "--no-group", "--only-group", "--package", "--index", "--default-index", "--index-url",
             "-i", "--extra-index-url", "--find-links", "-f", "--index-strategy", "--keyring-provider",
             "--resolution", "--prerelease", "--fork-strategy", "--exclude-newer", "--exclude-newer-package",
             "--link-mode", "--cache-dir", "--config-file", "--color", "--refresh-package",
             "--reinstall-package", "--no-build-package", "--no-binary-package", "--upgrade-package", "-P",
             "--python-platform", "--allow-insecure-host", "--no-sources-package"}
# Task runners whose recipes, when tracked, are module files outside this model.
RECIPES = {"make": ("Makefile", "makefile", "GNUmakefile"), "gmake": ("Makefile", "makefile", "GNUmakefile"),
           "just": ("justfile", "Justfile", ".justfile", "JUSTFILE"),
           "task": ("Taskfile.yml", "Taskfile.yaml", "taskfile.yml", "taskfile.yaml"),
           "invoke": ("tasks.py",), "inv": ("tasks.py",), "nox": ("noxfile.py",), "tox": ("tox.ini",),
           "poe": ("pyproject.toml",), "rake": ("Rakefile", "rakefile"),
           "pre-commit": (".pre-commit-config.yaml", ".pre-commit-config.yml")}
RECIPE_LOCATIONS = {"-f", "--file", "--makefile", "-C", "--directory", "--justfile", "--working-directory", "-d",
                    "--dir", "--taskfile", "-t", "--prefix", "--cwd", "--rakefile", "-c", "--noxfile",
                    "--project", "--project-dir"}
NODE_RUNNERS = {"npm", "pnpm", "yarn", "bun"}
NODE_SAFE = {"view", "info", "show", "config", "ls", "list", "outdated", "help", "whoami", "ping",
             "--version", "-v", "--help", "-h"}
NODE_FLAGS = {"--ignore-scripts", "--offline", "--foreground-scripts", "--silent", "--quiet", "--verbose",
              "--json", "--no-audit", "--no-fund", "--global", "-g"}
PYTHON_RUNNERS = {"uv", "poetry", "pipenv", "pdm", "hatch"}
REDIRECTION = re.compile(r"(\d*|&|\*)(>>|>\||>&|>|<<<|<<-|<<|<>|<&|<)(.*)", re.S)

# These committed sources prove the computed checkouts used by the registered
# Works parity job. A changed materializer must establish provenance again.
WORKS_PLATFORM_WORKFLOW = ".github/workflows/ci.yml"
WORKS_PLATFORM_ACTION = ".github/actions/platform-parity/action.yml"
WORKS_PLATFORM_ROOT = "references/Hexalith.Platform"
WORKS_PLATFORM_PREPARE = "scripts/prepare-platform-builds.py"
WORKS_PLATFORM_COORDINATOR = "scripts/verify-platform-parity-ci.py"
WORKS_PLATFORM_INPUTS = {
    # The reviewed v6.8.1 rendering (SHA-256 489af315...) with each immutable
    # Builds release tag masked; see works_fingerprint.
    WORKS_PLATFORM_WORKFLOW: "528c2bb1cafa7a77df61731089671981b4e791fb7b02bafed0341f0cc485502e",
    WORKS_PLATFORM_ACTION: "83b29524bf654025ce4260f0ab1917272b406750621a9212dfb7c2c559fcf8a2",
    WORKS_PLATFORM_PREPARE: "5fa6f5012381e6d64154c10999396a35a2f21a96d6cce0245d8b19f82d01cddf",
    WORKS_PLATFORM_COORDINATOR: "4e84e8280841785b694c3d22cb951a0e492e08e25a846a2d52d165bd0f34f127",
}
# The coordinator loads this standard-library-only Platform implementation
# from the initialized checkout and executes its sealed export. The proof
# assumes, rather than traces, that the export reproduces the committed
# bytes, so it binds these reviewed bytes (Git blob 52dfe0ea...) in the tree
# of whatever commit the Works gitlink records, not a list of Platform commits.
WORKS_PLATFORM_EXPORT = {
    "eng/works_host_snapshot.py": "a80fb6fa9be866236fed99bd337eeee716440ea5f36ee5615033e0e5260a8a77",
}
# A Builds reference at an immutable vX.Y.Z release tag. Builds releases are
# delivered and qualified through CiCd, so only these tags may vary.
BUILDS_RELEASE = re.compile(rb"(?<![A-Za-z0-9_./-])(Hexalith/Hexalith\.Builds(?:/[A-Za-z0-9_.-]+)*@)"
                            rb"v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?![A-Za-z0-9_.+/-])")
BUILDS_RELEASE_MASK = b"vX.Y.Z"
NATIVE_PYTHON_EXPANSION = '"${HEXALITH_CI_PYTHON:?Shared prepared Python is required}"'
NATIVE_PYTHON_COMMAND = re.compile(
    rf'[ \t]*(?P<timeout>timeout --signal=TERM --kill-after={TIMEOUT_DURATION} {TIMEOUT_DURATION} )'
    rf'{re.escape(NATIVE_PYTHON_EXPANSION)}(?P<arguments> [A-Za-z0-9_./-]+\.py(?: [A-Za-z0-9_./-]+)*)[ \t]*\n?')
NATIVE_PYTHON_HOOK = ".github/actions/after-unit-tests"
# The immutable v6 Builds contract prepares the venv in the shared hook and
# the Linux prepare composite (using per-job setup) from v6.2.0 onward.
# A new major release needs explicit qualification.
NATIVE_PYTHON_RELEASE = re.compile(r"v6\.(?:[2-9]|[1-9][0-9]+)\.(?:0|[1-9][0-9]*)")
MANAGED_CI_WORKFLOW = ".github/workflows/ci.yml"
MCPCLI_ACTION_DIGESTS = {
    # Exact reviewed action blobs at McpCli 2ac2ed19d71df24696f7e2a5522e33db70fff852.
    "after-unit-tests": "071e2039d227d750aee193fe30989a03eeee952e1c7b8a8bb43d7d875586bd6d",
    "linux-packages": "72d3de46dfc932b6fa9560e8486394234a56fe1b9853569ec01c6180d61ccfdf",
    "linux-conformance": "4ea4987c6e4e5cd75d9793d5e178498275240fe1f7fbe49afe92d1f7d21834b6",
    "linux-live": "bc1d8e2e939a226aa264416e707e2c2d6b4b3b739a35cd192f0385762b6bac00",
}
ACTION_METADATA = ("action.yml", "action.yaml")
MCPCLI_ACTION_ROLES = {f".github/actions/{role}/{name}": role for role in MCPCLI_ACTION_DIGESTS
                       for name in ACTION_METADATA}
MCPCLI_PREPARED_CALLS = {
    "linux-packages": ((300, "linux-packages"),),
    "linux-conformance": ((900, "linux-census"), (3300, "linux-conformance")),
}
MCPCLI_VERSION_SOURCE = ('from importlib.metadata import version; import sys; '
                         'sys.exit(None if version("jsonschema") == "4.26.0" else '
                         '"Shared prepared Python requires jsonschema 4.26.0.")')
MCPCLI_VERSION_GUARD = (
    f"test -x {NATIVE_PYTHON_EXPANSION} || {{\n"
    '  echo "Shared prepared Python is not executable." >&2\n'
    "  exit 1\n"
    "}\n"
    f'''"$HEXALITH_CI_PYTHON" -c '{MCPCLI_VERSION_SOURCE}'\n'''
)
WORKS_PLATFORM_ENTRIES = {
    (WORKS_PLATFORM_PREPARE, 52, "subprocess.run"): ("eng/bound_builds.py", "python"),
    (WORKS_PLATFORM_PREPARE, 55, "subprocess.check_output"): ("eng/prepare_builds_artifacts.py", "python"),
    (WORKS_PLATFORM_COORDINATOR, 69, "importlib.util.spec_from_file_location"): ("eng/works_host_snapshot.py", "python"),
    (WORKS_PLATFORM_COORDINATOR, 201, "subprocess.run"): ("eng/verify-works-host.sh", "bash"),
}
# These fixed Git calls read metadata/archives or materialize a local checkout.
# Their arguments are data from the review-bound files above: paths rooted in
# the job and revision data from Git or the stable numeric SDK version.
WORKS_PLATFORM_GIT_CALLS = {
    (WORKS_PLATFORM_PREPARE, 48, "subprocess.run"),  # clone local Platform owner
    (WORKS_PLATFORM_PREPARE, 50, "subprocess.run"),  # detach at the recorded HEAD
    (WORKS_PLATFORM_COORDINATOR, 44, "subprocess.check_output"),  # SDK archive/show with verified revision
    (WORKS_PLATFORM_COORDINATOR, 118, "subprocess.run"),  # clone local Platform owner
    (WORKS_PLATFORM_COORDINATOR, 119, "subprocess.run"),  # detach at the snapshot's revision
}
# Reviewed Git wrapper callsite inside the hash-pinned Platform export module.
WORKS_PLATFORM_EXPORT_GIT_CALLS = {
    (WORKS_PLATFORM_ROOT + "/eng/works_host_snapshot.py", 65, "subprocess.check_output"),
}
GIT_READ_FLAGS = {
    "rev-parse": {"--verify", "-q", "--quiet", "--show-toplevel", "--show-prefix", "--show-cdup", "--git-dir",
                  "--absolute-git-dir", "--is-inside-work-tree", "--is-bare-repository", "--short", "--end-of-options",
                  "--show-superproject-working-tree"},
    "ls-files": {"-v", "-z", "-c", "-o", "-s", "-t", "--cached", "--others", "--stage", "--exclude-standard",
                 "--full-name", "--error-unmatch", "--modified", "--deleted", "--directory"},
    "ls-tree": {"-r", "-t", "-d", "-z", "-l", "--name-only", "--name-status", "--full-name", "--full-tree"},
    "status": {"-s", "-b", "-z", "--short", "--branch", "--porcelain", "--untracked-files", "--ignore-submodules"},
    "cat-file": {"-t", "-s", "-e", "-p", "--batch-check"},
    "diff": {"-z", "--exit-code", "--quiet", "--name-only", "--name-status", "--stat", "--raw", "--cached",
             "--staged", "--no-index", "--no-ext-diff", "--no-textconv", "--binary", "--no-renames",
             "--end-of-options", "--ignore-submodules=none"},
    "show": {"-s", "--no-patch", "--format=", "--pretty=", "--no-ext-diff", "--no-textconv", "--name-only",
             "--name-status", "--end-of-options"},
    "archive": {"--format=tar", "--format=zip", "--prefix=", "--worktree-attributes"},
    "remote": {"--all", "--push"},
}
GIT_LOCAL_FLAGS = {
    "clone": {"-q", "--quiet", "--shared", "--local", "--no-hardlinks", "--no-checkout", "--no-tags"},
    "fetch": {"-q", "--quiet", "--depth", "--no-auto-maintenance", "--no-recurse-submodules", "--no-tags",
              "--no-write-fetch-head", "--refmap"},
    "checkout": {"-q", "--quiet", "--detach", "--no-recurse-submodules"},
}
GIT_ENV_PREFIXES = ("GIT_", "LD_", "DYLD_")
# Git flags that only disable ambient replacements, lazy fetching or optional locks.
SAFE_GIT_ENV_KEYS = frozenset({"GIT_NO_REPLACE_OBJECTS", "GIT_NO_LAZY_FETCH", "GIT_OPTIONAL_LOCKS"})
# .NET/MSBuild switches that only disable server/node reuse or format output (never load code).
SAFE_DOTNET_LITERAL_ENV_KEYS = frozenset({
    "DOTNET_CLI_DO_NOT_USE_MSBUILD_SERVER", "DOTNET_CLI_USE_MSBUILD_SERVER",
    "MSBUILDDISABLENODEREUSE", "DOTNET_CLI_UI_LANGUAGE",
    "DOTNET_NOLOGO", "DOTNET_CLI_TELEMETRY_OPTOUT", "MSBUILDTERMINALLOGGER",
})
# Private NuGet restore cache directory location (cannot redirect tool/host lookup).
SAFE_DOTNET_DATA_ENV_KEYS = frozenset({"NUGET_PACKAGES"})
# A computed working directory can let the .NET host select another SDK or tool.
DOTNET_ENV_PREFIXES = ("DOTNET_", "MSBUILD", "NUGET_", "COREHOST_", "CORECLR_", "COMPLUS_", "LD_", "DYLD_")
DOTNET_EXECUTABLES = {"dotnet", "dotnet.exe", "dotnet.cmd", "dotnet.bat", "dotnet.com"}
# The SDK runs a dotnet-prefixed command found on PATH, also with a Windows PATHEXT suffix.
DOTNET_COMMAND = re.compile(r"\.dll(?:\.[^./]*)?\Z")
# Selected test sources that keep the test boundary.
TEST_SOURCE = "test*.py"
# Workflow command files and stdout commands that change later steps, compared case-insensitively.
WORKFLOW_COMMANDS = ("github_env", "github_path", "github_output", "github_state", "github_step_summary",
                     "::set-env", "::add-path", "::set-output", "::save-state")
# The variables that locate the workflow command files. A selected test source
# keeps the boundary only when every unittest invocation reaching it provably
# starts without all of them.
WORKFLOW_FILES = frozenset({"GITHUB_ENV", "GITHUB_PATH", "GITHUB_OUTPUT", "GITHUB_STATE", "GITHUB_STEP_SUMMARY"})
# How a source was reached: a unittest selection proved to start without the
# workflow command file variables, and one that can inherit them.
TEST_ORIGIN = ("test",)
INHERITING_TEST_ORIGIN = ("test", "inherits workflow command files")
WORKFLOW_FILE_NAME = re.compile(r"github_(?:env|path|output|state|step_summary)", re.I)
ENVIRONMENT_PROTECTED = RESOLUTION | {"PATH", "BASH_ENV", "ENV", "SHELLOPTS", "BASHOPTS", "ZDOTDIR", "FPATH"}
ENVIRONMENT_PROTECTED_PREFIXES = ("PYTHON", "NODE", "NPM_CONFIG_", "PS", "POWERSHELL")
ENVIRONMENT_LOCATIONS = {"HOME", "USERPROFILE", "HOMEDRIVE", "HOMEPATH", "APPDATA", "LOCALAPPDATA", "XDG_CONFIG_HOME",
                         "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME", "XDG_CONFIG_DIRS", "XDG_DATA_DIRS"}
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef, ast.Module,
          ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
MAX_FORWARDED_DEPTH = 8
MAX_FORWARDED_VARIANTS = 128


def works_fingerprint(path, data):
    """SHA-256 of a reviewed Works proof input.

    Only the workflow masks its Builds release tags. Input that already holds
    the mask is never proved, so the mask cannot stand in for a tag.
    """
    if path == WORKS_PLATFORM_WORKFLOW:
        if BUILDS_RELEASE_MASK in data:
            return None
        data = BUILDS_RELEASE.sub(rb"\1" + BUILDS_RELEASE_MASK, data)
    return hashlib.sha256(data).hexdigest()


def environment_names(word):
    return re.search(r"(?<![A-Za-z0-9_])GITHUB_ENV(?![A-Za-z0-9_])", word) is not None


def path_names(word):
    return re.search(r"(?<![A-Za-z0-9_])GITHUB_PATH(?![A-Za-z0-9_])", word) is not None


def path_component(component):
    """A PATH entry may add only absolute literal or home directories."""
    if component in {"$PATH", "${PATH}"}:
        return True
    for home in ("$HOME", "${HOME}", "~"):
        if component == home or component.startswith(home + "/"):
            return not re.search(r"[$`*?]|(?:^|/)\.\.(?:/|$)", component[len(home):])
    if component.startswith("/") or re.match(r"[A-Za-z]:[\\/]", component):
        return not re.search(r"[$`*?%]", component)
    return False


def check_path(value, *, append=False, message="unsupported PATH change affecting script resolution"):
    """Reject relative, workspace, action-path and computed PATH entries."""
    value = re.sub(r"(?i)\$\{?env:(\w+)\}?", lambda match: "$" + match[1].upper(), value.strip().strip("\"'"))
    value = value.replace("${PATH}", "$PATH").replace("${HOME}", "$HOME")
    tokens = re.split(r"[;:]", value)
    parts = []
    for token in tokens:
        # Rejoin a Windows drive letter that the separator split.
        if parts and re.fullmatch(r"[A-Za-z]", parts[-1]) and token[:1] in {"\\", "/"}:
            parts[-1] += ":" + token
        else:
            parts.append(token)
    if append and parts and parts[0] == "":
        parts = parts[1:]
    if not parts or not all(path_component(part) for part in parts):
        raise DeliveryError(message)


def assignment(word):
    """Return whether a shell word is NAME=value or NAME+=value.

    Import-path overrides fail; a PATH value must pass check_path.
    """
    match = re.match(r"([A-Za-z_]\w*)(\+?)=(.*)", word, re.S)
    if not match:
        return False
    if match[1].upper() in RESOLUTION:
        raise DeliveryError("unsupported environment assignment affecting script resolution")
    if match[1] == "PATH":
        check_path(match[3], append=bool(match[2]))
    return True


def executes(name):
    return (name in COMMAND_APIS or name in UNSUPPORTED_CALLS or name.startswith(UNSUPPORTED_PREFIXES)
            or name in {"importlib.import_module", "__import__"})


def reflective_api(name):
    return executes(name) or name in MUTATORS


# Namespaces whose members can import a module by name, location or source text.
IMPORT_NAMESPACES = ("importlib", "runpy", "builtins", "__builtins__")
# Import machinery that finds or loads a module by a name or location the
# import index cannot read. A spec or loader reaches a module only through one.
IMPORT_FINDERS = {"importlib.__import__", "importlib.find_loader", "importlib.util.find_spec",
                  "importlib.util.spec_from_loader", "pydoc.locate"}
IMPORT_FINDER_PREFIXES = ("importlib.machinery.", "pkgutil.", "zipimport.")
# Module attributes that read no namespace binding.
SAFE_DUNDERS = {"__name__", "__file__", "__doc__", "__version__"}
# Reflection that reads another module's globals without importing it by name.
GLOBALS_ATTRIBUTES = {"__globals__", "f_globals", "f_locals"}
GLOBALS_CALLS = {"inspect.getmodule", "inspect.getmembers", "inspect.getmembers_static", "gc.get_objects",
                 "gc.get_referrers", "gc.get_referents"}
# Builtins that only inspect the object they receive.
INSPECTING_BUILTINS = {"isinstance", "issubclass", "callable", "print", "repr", "str", "id", "type", "len", "bool",
                       "hasattr", "dir"}
# Reported when a wrapper's name could be re-exported beyond the proof budgets.
EXPOSURE_LIMIT = "<module re-export limit>"


def unsafe_dunder(name):
    """A dunder attribute that can read or replace namespace bindings."""
    return len(name) > 4 and name.startswith("__") and name.endswith("__") and name.casefold() not in SAFE_DUNDERS


def import_api(name):
    """An import API, or a namespace holding one, that code could use to import any module."""
    return (name in {"__import__", "exec", "eval", "compile"} or name in UNSUPPORTED_CALLS
            or name.split(".", 1)[0] in IMPORT_NAMESPACES)


def literal_key(node):
    return (isinstance(node, ast.Constant) and isinstance(node.value, str)
            and node.value.upper() not in RESOLUTION | {"PATH"})


def unique_json_object(pairs):
    """JSON object without duplicate or case-variant keys, which readers may resolve differently."""
    if len({key.casefold() for key, _ in pairs}) != len(pairs):
        raise ValueError("duplicate JSON key")
    return dict(pairs)


def json_has_key(value, name, depth=0):
    if depth > 64:
        raise ValueError("JSON nesting limit exceeded")
    if isinstance(value, dict):
        return any(key.casefold() == name or json_has_key(item, name, depth + 1) for key, item in value.items())
    if isinstance(value, list):
        return any(json_has_key(item, name, depth + 1) for item in value)
    return False


def tool(word):
    """An absolute wrapper or runner path names the same tool."""
    return PurePosixPath(word).name if word.startswith("/") else word


def env_unsets(words):
    """(names, end) for words that start with env and only its workflow command file unset options.

    Each option is -u NAME, -uNAME, --unset NAME or --unset=NAME, and NAME is
    exactly one of WORKFLOW_FILES; end indexes the word after the options. Any
    other option or name, a computed (None) word or an env without options
    gives None, so the ordinary wrapper rules apply.
    """
    if not words or not isinstance(words[0], str) or tool(words[0]) != "env":
        return None
    names, index = set(), 1
    while index < len(words) and isinstance(words[index], str) and words[index].startswith("-"):
        option = words[index]
        if option in {"-u", "--unset"}:
            name = words[index + 1] if index + 1 < len(words) else None
            index += 2
        elif option.startswith("--unset="):
            name, index = option[len("--unset="):], index + 1
        elif option.startswith("-u"):
            name, index = option[2:], index + 1
        else:
            return None
        if name not in WORKFLOW_FILES:
            return None
        names.add(name)
    return (frozenset(names), index) if names else None


def shebang(first):
    if not first.startswith(b"#!"):
        return None
    return "python" if b"python" in first else "powershell" if b"pwsh" in first else (
        "bash" if re.search(rb"\b(?:ba)?sh\b", first) else None)


def lexical(line, powershell):
    """Return the comment cut, quote-blanked structure and substitution flag."""
    single, double, escaped, syntax, cut, substitution = False, False, False, [], len(line), False
    for index, char in enumerate(line):
        if escaped:
            escaped = False
            syntax.append(" ")
            continue
        # A comment starts only at a word boundary: $#, ${#x} and a#b are words.
        if char == "#" and not single and not double and (index == 0 or line[index - 1] in " \t;&|()<>"):
            cut = index
            break
        if char == ("`" if powershell else "\\") and not single:
            escaped = True
            syntax.append(" ")
            continue
        if char == "'" and not double:
            single = not single
        elif char == '"' and not single:
            double = not double
        elif not single and (line[index:index + 2] == "$(" or (char == "`" and not powershell)):
            substitution = True
        syntax.append(char if not single and not double and char not in "'\"" else " ")
    return cut, "".join(syntax), substitution


def shell_words(text, powershell):
    """Shell words after quote removal; tolerant, because literals are data."""
    try:
        lex = shlex.shlex(text, posix=True, punctuation_chars=";&|()")
        if powershell:
            lex.escape = ""
        lex.whitespace_split, lex.commenters = True, ""
        return [word for word in lex if word and not set(word) <= set(";&|()")]
    except ValueError:
        return [word.strip("'\"") for word in text.split()]


def bash_segments(line, structure, *, string_tests, numeric_vars=frozenset(), numeric_placeholders=frozenset()):
    """Split Bash lists, keeping proved string tests as one data command."""
    def ordinary(text):
        lex = shlex.shlex(text, posix=True, punctuation_chars=";&|()")
        lex.whitespace_split, lex.commenters = True, ""
        words = []
        for word in lex:
            if word and set(word) <= set(";&|()"):
                if words:
                    yield words
                    words = []
            else:
                words.append(word)
        if words:
            yield words

    if not string_tests:
        yield from ordinary(line)
        return
    start = ordinary_start = 0
    while True:
        condition = BASH_STRING_TEST.match(line, start, min(len(line), start + MAX_LITERAL))
        if (condition and BASH_TEST_END.match(line, condition.end())
                and bash_test_valid(condition[0], numeric_vars, numeric_placeholders)):
            yield from ordinary(line[ordinary_start:start])
            yield shlex.split(condition[0])
            start = ordinary_start = condition.end()
        separator = BASH_LIST_OPERATORS.search(structure, start)
        if separator is None:
            yield from ordinary(line[ordinary_start:])
            return
        start = separator.end()


def simple_param_only(word):
    """Return whether a shell word contains no expansions beyond SIMPLE_SHELL_PARAMETER_READ."""
    remaining = re.sub(SIMPLE_SHELL_PARAMETER_READ, "", word)
    return not any(token in remaining for token in ("$", "`", "<(", ">("))


def bash_test_valid(text, numeric_vars=frozenset(), numeric_placeholders=frozenset()):
    """Verify a matched Bash [[ ... ]] test has no unvalidated arithmetic evaluation.

    In Bash, -eq/-ne/-lt/-le/-gt/-ge evaluate operands as arithmetic expressions,
    which can execute command substitutions inside untrusted array subscripts.
    Only literal integers, proved numeric variables/placeholders, or BASH_REMATCH[N]
    captured as pure digits earlier in the same && chain are accepted.
    """
    inner = re.sub(r"^[ \t]*(?:(?:if|elif|then|do|else|while|until|!)[ \t]+)*\[\[[ \t]+", "", text)
    inner = re.sub(r"[ \t]+\]\][ \t]*$", "", inner)
    try:
        tokens = shlex.split(inner)
    except ValueError:
        return False
    # Split into comparisons joined by && or ||.
    clauses, current, op_before = [], [], None
    for tok in tokens:
        if tok in {"&&", "||"}:
            clauses.append((op_before, current))
            current, op_before = [], tok
        else:
            current.append(tok)
    clauses.append((op_before, current))
    digit_groups = set()
    numeric_ops = {"-eq", "-ne", "-lt", "-le", "-gt", "-ge"}
    for join_op, clause in clauses:
        if join_op == "||":
            digit_groups = set()
        if clause and clause[0] == "!":
            clause = clause[1:]
        if len(clause) == 3 and clause[1] == "=~":
            # Record 1-based capture groups that only match ASCII digits.
            pattern = clause[2]
            group_idx = 0
            pos = 0
            while pos < len(pattern):
                if pattern[pos] == "\\":
                    pos += 2
                    continue
                if pattern[pos] == "(":
                    group_idx += 1
                    end = pattern.find(")", pos + 1)
                    if end != -1:
                        body = pattern[pos + 1:end]
                        if re.fullmatch(r"(?:\[0-9\]|\[1-9\]\[0-9\](?:\*|\+|\{\d+(?:,\d*)?\})?|[0-9]+)+", body):
                            digit_groups.add(str(group_idx))
                pos += 1
            continue
        if len(clause) == 3 and clause[1] in numeric_ops:
            for operand in (clause[0], clause[2]):
                if re.fullmatch(r"[0-9]+", operand):
                    continue
                if operand in numeric_placeholders:
                    continue
                m = re.fullmatch(r"\$\{?([A-Za-z_]\w*)\}?", operand)
                if m and m[1] in numeric_vars:
                    continue
                rm = re.fullmatch(r"\$\{BASH_REMATCH\[([1-9][0-9]*)\]\}", operand)
                if rm and rm[1] in digit_groups:
                    continue
                return False
    return True


def extract_bash_substitutions(line):
    """Extract balanced $((...)), $(...) and <(...) spans outside single quotes.

    Returns (cleaned_line, spans) or None if unbalanced or backticks appear.
    Each span is (kind, placeholder, inner, start, end, in_double_quote).
    """
    single, double, escaped = False, False, False
    out, spans = [], []
    i, n = 0, len(line)
    while i < n:
        ch = line[i]
        if escaped:
            escaped = False
            out.append(ch)
            i += 1
            continue
        if ch == "#" and not single and not double and (i == 0 or line[i - 1] in " \t;&|()<>"):
            out.append(line[i:])
            break
        if ch == "\\" and not single:
            escaped = True
            out.append(ch)
            i += 1
            continue
        if ch == "'" and not double:
            single = not single
            out.append(ch)
            i += 1
            continue
        if ch == '"' and not single:
            double = not double
            out.append(ch)
            i += 1
            continue
        if not single and ch == "`":
            return None
        kind = None
        prefix_len = 0
        if not single and line[i:i + 3] == "$((":
            kind, prefix_len = "arith", 3
        elif not single and line[i:i + 2] == "$(":
            kind, prefix_len = "sub", 2
        elif not single and not double and line[i:i + 2] == "<(":
            kind, prefix_len = "procsub", 2
        elif not single and not double and line[i:i + 2] == ">(":
            return None
        if kind is not None:
            start = i
            j = i + prefix_len
            depth = 2 if kind == "arith" else 1
            s_q, d_q, esc = False, False, False
            while j < n and depth > 0:
                c = line[j]
                if esc:
                    esc = False
                    j += 1
                    continue
                if c == "\\" and not s_q:
                    esc = True
                    j += 1
                    continue
                if c == "'" and not d_q:
                    s_q = not s_q
                elif c == '"' and not s_q:
                    d_q = not d_q
                elif not s_q:
                    if c == "`":
                        return None
                    if kind == "arith":
                        if not d_q and line[j:j + 2] == "))" and depth == 2:
                            depth = 0
                            j += 2
                            break
                        if not d_q and c == "(":
                            depth += 1
                        elif not d_q and c == ")":
                            depth -= 1
                    else:
                        if line[j:j + 2] == "$(":
                            depth += 1
                            j += 2
                            continue
                        if not d_q and c == "(":
                            depth += 1
                        elif not d_q and c == ")":
                            depth -= 1
                            if depth == 0:
                                j += 1
                                break
                        elif d_q and c == ")" and depth == 1:
                            # Closing ) inside double quotes is literal, keep scanning
                            pass
                j += 1
            if depth != 0:
                return None
            inner = line[start + prefix_len:j - (2 if kind == "arith" else 1)]
            idx = len(spans)
            placeholder = (f"__ARITH_{idx}__" if kind == "arith"
                           else f"__SUB_{idx}__" if kind == "sub"
                           else f"__PROCSUB_{idx}__")
            spans.append((kind, placeholder, inner, start, j, double))
            out.append(placeholder)
            i = j
            continue
        out.append(ch)
        i += 1
    return "".join(out), spans


def safe_bash_sed(args):
    """Allow only read-only line-print or pure s///[gp]* sed expressions."""
    remaining = list(args)
    while remaining and remaining[0] in {"-n", "--quiet", "--silent"}:
        remaining.pop(0)
    if remaining and remaining[0] == "--":
        remaining.pop(0)
    if not remaining:
        return False
    script = remaining.pop(0)
    if "$" in script or "`" in script:
        return False
    if not (re.fullmatch(r"[0-9]+(?:,[0-9]+)?p", script)
            or re.fullmatch(r"s([/|#@])(?:(?!\1).)*\1(?:(?!\1).)*\1[gp]*", script)):
        return False
    return all(not a.startswith("-") and simple_param_only(a) for a in remaining)


def safe_bash_awk(args, raw_text):
    """Allow only single-quoted pure-expression awk scripts without system/getline/pipes/writes."""
    remaining = list(args)
    while len(remaining) >= 2 and remaining[0] == "-v":
        remaining.pop(0)
        assign = remaining.pop(0)
        name, eq, value = assign.partition("=")
        if not eq or not re.fullmatch(r"[A-Za-z_]\w*", name) or not simple_param_only(value):
            return False
    if not remaining:
        return False
    program = remaining.pop(0)
    # Require the awk program to appear single-quoted in the source line so shell
    # parameter expansion cannot inject code into the awk program.
    if ("'" + program + "'") not in raw_text:
        return False
    if re.search(r"\b(?:system|getline|include|load)\b|[|>]|`|\$\(", program):
        return False
    return all(not a.startswith("-") and simple_param_only(a) for a in remaining)


def safe_bash_find_readonly(args):
    """Allow only read-only find queries without -exec/-ok/-delete/file-output actions."""
    unsafe = {"-exec", "-ok", "-execdir", "-okdir", "-delete", "-fprint", "-fprint0", "-fprintf", "-fls"}
    if any(a in unsafe for a in args):
        return False
    return all(simple_param_only(a) for a in args)


def safe_bash_sort(args):
    """Allow sort only with safe non-executing flags (never --compress-program)."""
    safe_flags = {"-u", "-r", "-n", "-V", "-f", "-b", "-d", "-g", "-h", "-M", "-R", "-c", "-C",
                  "--unique", "--reverse", "--numeric-sort", "--version-sort", "--"}
    for a in args:
        if a.startswith("-"):
            if a not in safe_flags:
                return False
        elif not simple_param_only(a):
            return False
    return True


def safe_bash_ps(args):
    """Allow only read-only ps queries (-o, -p, etc.) with simple-param operands."""
    value_flags = {"-o", "-p"}
    bare_flags = {"-e", "-f", "-a", "-u", "-x", "--no-headers"}
    i = 0
    while i < len(args):
        a = args[i]
        if a in value_flags:
            i += 1
            if i >= len(args) or not simple_param_only(args[i]):
                return False
        elif a in bare_flags:
            pass
        else:
            return False
        i += 1
    return len(args) > 0


def safe_bash_curl(args):
    """Allow curl with fixed HTTP probe flags (never -K/--config) and simple-param data."""
    value_flags = {"-o", "-w", "-X", "-H", "--max-time", "--connect-timeout", "--output", "--write-out"}
    bare_flags = {"-s", "-S", "-sS", "-f", "-fsS", "-L", "-I", "--fail", "--silent", "--show-error", "--location"}
    i = 0
    while i < len(args):
        a = args[i]
        if a in value_flags:
            i += 1
            if i >= len(args) or not simple_param_only(args[i]):
                return False
        elif a in bare_flags:
            pass
        elif a.startswith("-"):
            return False
        elif not simple_param_only(a):
            return False
        i += 1
    return len(args) > 0


def safe_bash_docker(args):
    """Allow only read-only Docker metadata/port queries, rm, or fixed Redis container run."""
    if not args or not all(simple_param_only(a) for a in args):
        return False
    sub = args[0]
    if sub == "inspect":
        i = 1
        targets = 0
        while i < len(args):
            if args[i] in {"--type", "--format", "-f"}:
                i += 2
                if i > len(args):
                    return False
            elif args[i].startswith("-"):
                return False
            else:
                targets += 1
                i += 1
        return targets >= 1
    if sub == "port":
        return len(args) == 3 and not args[1].startswith("-") and bool(re.fullmatch(r"[0-9]+/(?:tcp|udp)", args[2]))
    if sub == "rm":
        rest = args[1:]
        if rest and rest[0] in {"-f", "--force"}:
            rest = rest[1:]
        return len(rest) == 1 and not rest[0].startswith("-")
    if sub == "run":
        # Strictly fixed isolated Redis container launch: no bind mounts, no entrypoint, no trailing command.
        return (len(args) == 6 and args[1:5] == ["--rm", "--detach", "--publish", "127.0.0.1::6379"]
                and not args[5].startswith("-"))
    return False


def safe_bash_aspire(args):
    """Allow only fixed read-only Aspire CLI inspection, wait, certs trust, and version queries."""
    if not args or not all(simple_param_only(a) for a in args):
        return False
    if args == ["--version"] or args == ["ps", "--format", "Json"] or args == ["certs", "trust", "--non-interactive"]:
        return True
    if args[0] == "describe":
        return (len(args) == 6 and args[1] == "--apphost" and not args[2].startswith("-")
                and args[3:6] == ["--format", "Json", "--non-interactive"])
    if args[0] == "wait":
        return (len(args) == 9 and re.fullmatch(r"[A-Za-z0-9_-]+", args[1]) is not None
                and args[2] == "--status" and re.fullmatch(r"[A-Za-z0-9_-]+", args[3]) is not None
                and args[4] == "--timeout" and re.fullmatch(r"[1-9][0-9]*", args[5]) is not None
                and args[6] == "--apphost" and not args[7].startswith("-")
                and args[8] == "--non-interactive")
    return False


def safe_bash_git(args):
    """Allow only fixed read-only Git queries (rev-parse, diff) with no computed flags."""
    if not args or not all(simple_param_only(a) for a in args):
        return False
    verb = args[0]
    if verb == "rev-parse":
        for a in args[1:]:
            if a.startswith("-") and a not in GIT_READ_FLAGS["rev-parse"]:
                return False
        return len(args) >= 2
    if verb == "diff":
        rest = args[1:]
        stop = rest.index("--") if "--" in rest else len(rest)
        for a in rest[:stop]:
            if a.startswith("-") and a not in GIT_READ_FLAGS["diff"]:
                return False
        return len(rest) >= 1
    return False


def safe_bash_grep(args):
    """Allow grep with safe read-only flags and simple-param data operands."""
    value_flags = {"-m", "--max-count", "-A", "-B", "-C"}
    bare_flags = {"-o", "-q", "-E", "-F", "-i", "-v", "-c", "-n", "-h", "-H", "-l", "-L", "-s", "-w", "-x", "--"}
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--":
            i += 1
            break
        if a in value_flags:
            i += 1
            if i >= len(args) or not re.fullmatch(r"[0-9]+", args[i]):
                return False
        elif a in bare_flags or re.fullmatch(r"-[oqEFivcnhHlLsxw]+", a):
            pass
        elif a.startswith("-"):
            return False
        else:
            rem = re.sub(SIMPLE_SHELL_PARAMETER_READ, "", a)
            if rem.endswith("$") and not rem.endswith("$$"):
                rem = rem[:-1]
            if any(tok in rem for tok in ("$", "`", "<(", ">(")):
                return False
        i += 1
    for a in args[i:]:
        rem = re.sub(SIMPLE_SHELL_PARAMETER_READ, "", a)
        if rem.endswith("$") and not rem.endswith("$$"):
            rem = rem[:-1]
        if any(tok in rem for tok in ("$", "`", "<(", ">(")):
            return False
    return len(args) > 0


def strip_safe_bash_array_assigns(line, structure):
    """Replace proved safe Bash array assignments var=(...) / var+=(...) with empty assignments."""
    pattern = re.compile(r"(?:^|(?<=[;&| \t]))(?:local[ \t]+)?([A-Za-z_][A-Za-z0-9_]*)\+?=\(([^()]*)\)(?=$|[ \t;&|])")
    matches = list(pattern.finditer(structure))
    if not matches:
        return line, structure
    out = []
    pos = 0
    changed = False
    for m in matches:
        snippet = line[m.start():m.end()]
        if safe_bash_array_assign(snippet) is None:
            continue
        out.append(line[pos:m.start()])
        # Keep the variable assignment prefix without parentheses.
        eq_idx = snippet.index("=")
        out.append(snippet[:eq_idx + 1] + '""')
        pos = m.end()
        changed = True
    if not changed:
        return line, structure
    out.append(line[pos:])
    new_line = "".join(out)
    _, new_structure, _ = lexical(new_line, False)
    return new_line, new_structure


def strip_safe_error_brace(line, structure):
    """Strip a proved trailing `|| { echo/printf ...; exit N; }` error-exit brace group."""
    m = re.search(r"\|\|[ \t]*\{([^{}]*)\}[ \t]*$", structure)
    if not m:
        return line, structure
    body = line[m.start(1):m.end(1)]
    b_cut, b_struct, b_sub = lexical(body, False)
    if b_sub or "(" in b_struct or ")" in b_struct or "{" in b_struct or "}" in b_struct:
        return line, structure
    if environment_names(body) or path_names(body):
        return line, structure
    # Split on unquoted semicolons (preserving redirections like >&2 intact).
    stmts, start = [], 0
    for idx, ch in enumerate(b_struct[:b_cut]):
        if ch == ";":
            part = body[start:idx].strip()
            if part:
                stmts.append(part)
            start = idx + 1
    tail = body[start:b_cut].strip()
    if tail:
        stmts.append(tail)
    if not stmts:
        return line, structure
    segs = []
    for stmt in stmts:
        try:
            segs.append(shlex.split(stmt))
        except ValueError:
            return line, structure
    last, _ = redirections(segs[-1])
    if not (last == ["exit"] or (len(last) == 2 and last[0] == "exit" and re.fullmatch(r"[1-9][0-9]*", last[1]))):
        return line, structure
    for seg in segs[:-1]:
        clean_seg, stdin = redirections(seg)
        if stdin or not clean_seg or clean_seg[0] not in {"echo", "printf"}:
            return line, structure
        if clean_seg[0] == "printf" and any(a.startswith("-v") for a in clean_seg[1:]):
            return line, structure
        if not all(simple_param_only(w) for w in clean_seg[1:]):
            return line, structure
    new_line = line[:m.start()]
    _, new_structure, _ = lexical(new_line, False)
    return new_line, new_structure


def resolve_bash_path_vars(word, source_dirs, static_paths):
    """Substitute proved source_dirs / static_paths variables inside a path operand."""
    if "$" not in word:
        return word
    ok = True
    def repl(match):
        nonlocal ok
        name = match[1] or match[2]
        if name in static_paths:
            return static_paths[name]
        if name in source_dirs and source_dirs[name] is not None:
            return source_dirs[name]
        ok = False
        return match[0]
    resolved = re.sub(r"\$\{([A-Za-z_]\w*)\}|\$([A-Za-z_]\w*)", repl, word)
    if not ok or "$" in resolved or "`" in resolved:
        return None
    return resolved


def safe_bash_array_assign(line):
    """Match a bounded empty or simple-data Bash array assignment (never BASH_ALIASES or subscripts)."""
    m = BASH_SAFE_ARRAY_ASSIGN.fullmatch(line)
    if not m:
        return None
    name, body = m["name"], m["body"].strip()
    if name in {"auto_resume", "histchars", "BASH_ALIASES", "PATH"} or name.upper() in RESOLUTION:
        return None
    if not body:
        return name, []
    try:
        words = shlex.split(body)
    except ValueError:
        return None
    for w in words:
        if w.startswith("[") or not simple_param_only(w):
            return None
    return name, words


def analyze_bash_script(physical, path, source_root):
    """Pre-scan a standalone Bash script for proved source anchors, digit guards, numeric vars, and local functions."""
    info = {
        "source_dirs": {},          # var -> repo-relative directory (e.g. '.' or 'tests/...')
        "source_dir_lines": set(),  # 1-based lines holding proved source_dir assignments
        "static_paths": {},         # var -> resolved static path string (e.g. 'src/.../AppHost.dll')
        "digit_vars": {},           # var -> 1-based line after which var is proved ^[1-9][0-9]*$
        "numeric_vars": set(),      # vars assigned ONLY from proved numeric producers
        "func_headers": set(),      # 1-based lines of 'name() {'
        "func_footers": set(),      # 1-based lines of '}'
        "func_body_lines": set(),   # 1-based lines inside multi-line functions
        "local_data_funcs": set(),  # multi-line local functions that never execute positional args
        "local_forward_funcs": {},  # name -> (shift_n, body_timeout_line) for forwarding wrappers like run_chromium
        "brace_open_lines": set(),  # 1-based lines of '... || {' multi-line error brace openers
        "brace_close_lines": set(), # 1-based lines of matching '}'
        "numeric_funcs": set(),     # local functions whose stdout is proved numeric (e.g. cpu_snapshot)
    }
    n = len(physical)
    # 1. Count assignments per variable across the whole script (to prove single-assignment).
    assign_lines = {}
    def record_assign(var, lineno):
        assign_lines.setdefault(var, []).append(lineno)

    for idx, raw in enumerate(physical, 1):
        stripped = raw.lstrip(" \t")
        if not stripped or stripped.startswith("#"):
            continue
        m = re.match(r"^(?:export[ \t]+|local[ \t]+|readonly[ \t]+)?([A-Za-z_][A-Za-z0-9_]*)\+?=", stripped)
        if m:
            record_assign(m[1], idx)
        for fm in re.finditer(r"\bfor[ \t]+([A-Za-z_][A-Za-z0-9_]*)[ \t]+in\b", stripped):
            record_assign(fm[1], idx)
        rm = re.match(r"^read\b([^<#;]*)", stripped)
        if rm:
            for tok in rm[1].split():
                if not tok.startswith("-") and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", tok):
                    record_assign(tok, idx)

    # 2. Identify multi-line top-level Bash functions: ^name() {$ ... ^}$
    func_defs = {}
    func_order = []
    i = 0
    while i < n:
        hm = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*)\(\)[ \t]*\{[ \t]*", physical[i])
        if hm:
            fname = hm[1]
            start = i
            j = i + 1
            while j < n and not re.fullmatch(r"\}[ \t]*", physical[j]):
                j += 1
            if j < n:
                func_defs.setdefault(fname, []).append((start + 1, j + 1))
                func_order.append((fname, start + 1, j + 1))
                i = j + 1
                continue
        i += 1

    for fname, ranges in func_defs.items():
        if len(ranges) != 1 or fname.lower() in BASH_UNSHADOWABLE_FUNCTIONS or fname.lower() in SHELLS or fname.lower() in WRAPPERS or fname.lower() in PYTHON_RUNNERS:
            continue
        start_ln, end_ln = ranges[0]
        body = physical[start_ln:end_ln - 1]
        info["func_headers"].add(start_ln)
        info["func_footers"].add(end_ln)
        for ln in range(start_ln + 1, end_ln):
            info["func_body_lines"].add(ln)
        # Check if function body executes positional parameters ($@, $*, $1..$9) or eval/source/cd.
        body_text = "\n".join(body)
        if re.search(r"(?:^|[;&|])[ \t]*(?:eval|source|\.|cd)\b", body_text, re.M):
            continue
        # Detect forwarding wrapper: shift N + single timeout ... "$@"
        shift_m = re.search(r"^[ \t]*shift[ \t]+([1-9][0-9]*)[ \t]*$", body_text, re.M)
        timeout_at = [start_ln + 1 + k for k, bl in enumerate(body)
                      if re.search(r'\btimeout\b[^;&|]*"\$@"', bl)]
        exec_pos = any(re.search(r'(?:^|[;&|]|then|do|else|if)[ \t]*(?:![ \t]+)?(?:[A-Za-z_]\w*=\S+[ \t]+)*"?\$(?:@|\*|[1-9]|\{[1-9]\})"?', bl)
                       for bl in body)
        if shift_m and len(timeout_at) == 1 and not exec_pos:
            info["local_forward_funcs"][fname] = (int(shift_m[1]), timeout_at[0])
        elif not exec_pos and not timeout_at:
            info["local_data_funcs"].add(fname)
            # Check if body only prints numbers (e.g. awk printf "%.0f %.0f\n" /proc/stat)
            non_empty = [bl.strip() for bl in body if bl.strip() and not bl.strip().startswith("#")]
            if (len(non_empty) == 1 and non_empty[0].startswith("awk ")
                    and 'printf "%.0f %.0f\\n"' in non_empty[0]):
                info["numeric_funcs"].add(fname)

    # 3. Multi-line error-exit brace groups: ... || {\n  echo/printf ... \n  exit N\n}
    i = 0
    while i < n:
        if re.search(r"\|\|[ \t]*\{[ \t]*$", physical[i]):
            j = i + 1
            while j < n and not re.fullmatch(r"[ \t]*\}[ \t]*", physical[j]):
                j += 1
            if j < n and j - i <= 8:
                body = [physical[k].strip() for k in range(i + 1, j) if physical[k].strip() and not physical[k].strip().startswith("#")]
                if (body and re.fullmatch(r"exit(?:[ \t]+[1-9][0-9]*)?", body[-1])
                        and all(re.match(r"^(?:echo|printf)\b", b) and "GITHUB_ENV" not in b and "GITHUB_PATH" not in b
                                for b in body[:-1])):
                    info["brace_open_lines"].add(i + 1)
                    info["brace_close_lines"].add(j + 1)
                    i = j + 1
                    continue
        i += 1

    # 4. Source-relative directory bindings (before any cd, without unset/rebind of BASH_SOURCE).
    cand_dirs = {}
    cand_lines = {}
    saw_cd_or_bad = False
    for idx, raw in enumerate(physical, 1):
        if idx in info["func_body_lines"]:
            continue
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if re.search(r"\bunset\b.*\bBASH_SOURCE\b|\bBASH_SOURCE\+?=", stripped):
            saw_cd_or_bad = True
            break
        if re.match(r"^(?:if[ \t]+|then[ \t]+|else[ \t]+)?(?:cd|eval|source|\.)\b", stripped) or "((" in stripped:
            saw_cd_or_bad = True
            break
        m1 = BASH_SOURCE_DIR_ASSIGN.fullmatch(raw)
        if m1 and len(assign_lines.get(m1["var"], ())) == 1:
            parent = PurePosixPath(path).parent
            depth = m1["parents"].count("/")
            escaped = False
            for _ in range(depth):
                if str(parent) == source_root:
                    escaped = True
                    break
                parent = parent.parent
            cand_dirs[m1["var"]] = None if escaped else str(parent)
            cand_lines[m1["var"]] = idx
            continue
        m2 = BASH_DERIVED_DIR_ASSIGN.fullmatch(raw)
        if m2 and len(assign_lines.get(m2["var"], ())) == 1 and m2["base"] in cand_dirs:
            base_dir = cand_dirs[m2["base"]]
            if base_dir is None:
                cand_dirs[m2["var"]] = None
            else:
                parent = PurePosixPath(base_dir)
                depth = m2["parents"].count("/")
                escaped = False
                for _ in range(depth):
                    if str(parent) == source_root:
                        escaped = True
                        break
                    parent = parent.parent
                cand_dirs[m2["var"]] = None if escaped else str(parent)
            cand_lines[m2["var"]] = idx

    # Only activate BASH_SOURCE dir bindings if at least one bound var is used in `cd "$var"`.
    cd_targets = {m[1] for raw in physical for m in [re.fullmatch(r'[ \t]*cd[ \t]+"?\$([A-Za-z_][A-Za-z0-9_]*)"?[ \t]*', raw)] if m}
    if any(v in cd_targets for v in cand_dirs):
        info["source_dirs"] = cand_dirs
        info["source_dir_lines"] = set(cand_lines.values())

    # 5. Equality-validated literal variables (e.g. [[ "$target_framework" == "net11.0" ]] || { ... exit 1; })
    literal_validated = {}
    for idx, raw in enumerate(physical, 1):
        if idx in info["func_body_lines"]:
            continue
        em = re.fullmatch(
            r'[ \t]*\[\[[ \t]+"?\$([A-Za-z_][A-Za-z0-9_]*)"?[ \t]+==?[ \t]+"?([A-Za-z0-9_.-]+)"?[ \t]+\]\][ \t]+\|\|[ \t]+'
            r'(?:\{[^`$;]*;[ \t]*exit[ \t]+[1-9][0-9]*;[ \t]*\}|exit[ \t]+[1-9][0-9]*)[ \t]*',
            raw,
        )
        if em and all(ln <= idx for ln in assign_lines.get(em[1], ())):
            literal_validated[em[1]] = em[2]

    # Static paths derived from proved source_dirs + literal/validated segments (single-assigned).
    if info["source_dirs"]:
        for idx, raw in enumerate(physical, 1):
            if idx in info["func_body_lines"]:
                continue
            pm = re.fullmatch(r'[ \t]*([A-Za-z_][A-Za-z0-9_]*)="([^"$`\\]*\$([A-Za-z_][A-Za-z0-9_]*)[^"`\\]*)"[ \t]*', raw)
            if not pm or len(assign_lines.get(pm[1], ())) != 1:
                continue
            var, val = pm[1], pm[2]
            ok = True
            def subst(match):
                nonlocal ok
                vname = match[1] or match[2]
                if vname in info["source_dirs"] and info["source_dirs"][vname] is not None:
                    return info["source_dirs"][vname]
                if vname in literal_validated:
                    return literal_validated[vname]
                ok = False
                return match[0]
            resolved = re.sub(r"\$\{([A-Za-z_]\w*)\}|\$([A-Za-z_]\w*)", subst, val)
            if ok and "$" not in resolved and ".." not in resolved.split("/"):
                info["static_paths"][var] = posixpath.normpath(resolved)

    # 6. Digit-validated variables (for timeout durations and numeric tests).
    for idx, raw in enumerate(physical, 1):
        dm1 = re.fullmatch(
            r'[ \t]*\[\[[ \t]+"?\$([A-Za-z_][A-Za-z0-9_]*)"?[ \t]+=~[ \t]+\^\[1-9\]\[0-9\]\*\$[ \t]+\]\][ \t]+\|\|[ \t]+'
            r'(?:exit[ \t]+[1-9][0-9]*|\{[^`$;]*;[ \t]*exit[ \t]+[1-9][0-9]*;[ \t]*\})[ \t]*',
            raw,
        )
        if dm1 and all(ln < idx for ln in assign_lines.get(dm1[1], ())):
            info["digit_vars"][dm1[1]] = idx
            continue
        dm2 = re.fullmatch(
            r'[ \t]*if[ \t]+\[\[[ \t]+![ \t]+"?\$([A-Za-z_][A-Za-z0-9_]*)"?[ \t]+=~[ \t]+\^\[1-9\]\[0-9\]\*\$[ \t]+\]\];[ \t]*then[ \t]*',
            raw,
        )
        if dm2 and all(ln < idx for ln in assign_lines.get(dm2[1], ())):
            # Look ahead for unconditional exit before fi
            j = idx
            exits = False
            while j < n and not re.fullmatch(r"[ \t]*fi[ \t]*", physical[j]):
                if re.fullmatch(r"[ \t]*exit[ \t]+[1-9][0-9]*[ \t]*", physical[j]):
                    exits = True
                j += 1
            if j < n and exits:
                info["digit_vars"][dm2[1]] = j + 1

    # 7. Proven numeric variables (only ever assigned from proved numeric producers).
    numeric_producers = {}
    for idx, raw in enumerate(physical, 1):
        stripped = raw.strip()
        m_num = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*)=\$\((nproc|awk[ \t]+'/[^']*'[ \t]+/proc/(?:stat|meminfo))\)", stripped)
        if m_num:
            numeric_producers.setdefault(m_num[1], set()).add(idx)
            continue
        m_read = re.fullmatch(r"read[ \t]+-r[ \t]+([A-Za-z_][A-Za-z0-9_ ]*)[ \t]+<[ \t]+<\(([A-Za-z_][A-Za-z0-9_]*)\)", stripped)
        if m_read and m_read[2] in info["numeric_funcs"]:
            for v in m_read[1].split():
                numeric_producers.setdefault(v, set()).add(idx)
    info["numeric_vars"] = {v for v, lns in numeric_producers.items() if set(assign_lines.get(v, ())) == lns}
    info["numeric_vars"].update(info["digit_vars"].keys())
    # Propagate single-assigned $(( ... )) over already-numeric vars.
    for _ in range(4):
        added = False
        for idx, raw in enumerate(physical, 1):
            ma = re.fullmatch(r"[ \t]*([A-Za-z_][A-Za-z0-9_]*)=\$\(\(([ \tA-Za-z0-9_+\-*/%()]+)\)\)[ \t]*", raw)
            if ma and ma[1] not in info["numeric_vars"] and len(assign_lines.get(ma[1], ())) == 1:
                idents = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", ma[2])
                if idents and all(ident in info["numeric_vars"] for ident in idents):
                    info["numeric_vars"].add(ma[1])
                    added = True
        if not added:
            break
    return info


@lru_cache(maxsize=128)
def powershell_ast(text):
    """Use the language parser, with source only on stdin, never as code."""
    try:
        result = subprocess.run(
            ["pwsh", "-NoLogo", "-NoProfile", "-NonInteractive", "-File",
             str(Path(__file__).with_name("scan_powershell.ps1"))],
            input=text, text=True, encoding="utf-8", capture_output=True, timeout=30,
            cwd=Path(__file__).resolve().parent)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise DeliveryError("PowerShell parser unavailable: " + clean(error)) from None
    if result.returncode:
        raise DeliveryError("PowerShell parser failed: " + clean(result.stderr))
    try:
        events = json.loads(result.stdout)["events"]
        if not isinstance(events, list):
            raise ValueError("invalid event list")
        for event in events:
            if (not isinstance(event, dict) or type(event.get("line")) is not int or event["line"] < 1
                    or event.get("kind") not in {"error", "command", "literal", "assignment", "member",
                                                 "function", "module", "here-expansion", "sequence", "unsupported"}):
                raise ValueError("invalid parser event")
            if event["kind"] == "sequence":
                if not isinstance(event.get("values"), list) or not all(isinstance(v, str) for v in event["values"]):
                    raise ValueError("invalid literal sequence")
                continue
            if not isinstance(event.get("text"), str):
                raise ValueError("invalid parser text")
            if event["kind"] == "command":
                if (event.get("invocation") not in {"Unknown", "Ampersand", "Dot"}
                        or not isinstance(event.get("words"), list) or not event["words"]
                        or any(not isinstance(w, dict) or not isinstance(w.get("type"), str)
                               or not isinstance(w.get("value"), str) or type(w.get("splatted")) is not bool
                               or type(w.get("computed")) is not bool
                               for w in event["words"])
                        or not isinstance(event.get("redirects"), list)
                        or not all(isinstance(r, str) for r in event["redirects"])):
                    raise ValueError("invalid command event")
            if event["kind"] == "assignment" and (
                    type(event.get("simple")) is not bool or type(event.get("increment")) is not bool
                    or event.get("targetKind") not in {"variable", "variable-member", "other"}
                    or not isinstance(event.get("operator"), str)
                    or not isinstance(event.get("variables"), list)
                    or not all(isinstance(v, str) for v in event["variables"])):
                raise ValueError("invalid assignment event")
            if event["kind"] == "member" and (
                    type(event.get("static")) is not bool
                    or not isinstance(event.get("type"), str)
                    or not isinstance(event.get("member"), str)):
                raise ValueError("invalid member event")
        return events
    except (KeyError, ValueError, TypeError):
        raise DeliveryError("invalid PowerShell parser output") from None


def powershell_comments(text):
    """Blank actual block comments, preserving quotes, positions and lines."""
    result, quote, here, comment, index = [], None, None, False, 0
    newline = re.compile(r"[ \t]*\r?\n")
    while index < len(text):
        char, pair = text[index], text[index:index + 2]
        if here:
            if (index == 0 or text[index - 1] == "\n") and pair == here + "@":
                result.extend(pair)
                here, index = None, index + 2
                continue
            result.append(char)
        elif comment:
            if pair == "#>":
                result.extend("  ")
                comment, index = False, index + 2
                continue
            result.append("\n" if char == "\n" else " ")
        elif quote:
            result.append(char)
            if char == "`" and quote == '"' and index + 1 < len(text):
                index += 1
                result.append(text[index])
            elif char == quote:
                if quote == "'" and index + 1 < len(text) and text[index + 1] == "'":
                    index += 1
                    result.append(text[index])
                else:
                    quote = None
        elif char == "`" and index + 1 < len(text):
            result.extend(text[index:index + 2])
            index += 1
        elif char == "@" and len(pair) == 2 and pair[1] in "'\"" and newline.match(text, index + 2):
            result.extend(pair)
            here, index = pair[1], index + 2
            continue
        elif char in "'\"":
            result.append(char)
            quote = char
        elif pair == "<#":
            result.extend("  ")
            comment, index = True, index + 2
            continue
        elif char == "#":
            # A line comment's quotes and delimiters are all inert.
            end = text.find("\n", index)
            end = len(text) if end < 0 else end
            result.extend(text[index:end])
            index = end
            continue
        else:
            result.append(char)
        index += 1
    return "".join(result)


def tokens(value):
    """A literal and the path-shaped pieces of a word or Python string."""
    if not isinstance(value, str) or not value or len(value) > MAX_LITERAL:
        return set()
    return {value, *(part for part in re.split(r"[\s;&|()<>`'\",=\[\]]+", value) if part)}


def module_references(words, depth=0):
    """Python modules that a literal -m operand names or a -c operand imports.

    The words are one literal sequence: a line's shell words, a container's
    elements or a call's arguments. A word holding whitespace is tokenized
    again, so command strings and nested shell or interpreter calls count too.
    """
    found = set()
    for index, word in enumerate(words):
        if not isinstance(word, str) or not word:
            continue
        option = (re.fullmatch(r"-[bBdEhiIOPqRsSuvVx]*([mc])(.*)", word, re.S)
                  or re.fullmatch(r"--(module)(?:=(.*))?", word, re.S))
        if option:
            value = option[2] or (words[index + 1] if index + 1 < len(words) else None)
            if isinstance(value, str) and len(value) > MAX_LITERAL:
                raise DeliveryError("execution literal coverage limit exceeded")
            if isinstance(value, str) and option[1] == "c":
                found |= imported(value, depth)
            elif isinstance(value, str) and MODULE.fullmatch(value):
                found.add(value)
        if len(word) > MAX_LITERAL:
            # Search the entire already-bounded source literal with constant
            # parser state. Never feed an oversized string to shlex, or let a
            # harmless prefix conceal an execution-bearing suffix.
            interpreter = re.search(r"(?<![\w.])(?:(?:python|pypy)(?:\d+(?:\.\d+)*)?|py|"
                                    + "|".join(map(re.escape, sorted(SHELLS))) +
                                    r")(?:\.exe)?(?=[\s'\";&|()]|$)", word, re.I)
            option = re.compile(r"(?:^|[\s'\";&|()])(?:-[bBdEhiIOPqRsSuvVx]*[cm]|(?i:-command))")
            if interpreter and option.search(word, interpreter.end()):
                raise DeliveryError("execution literal coverage limit exceeded")
            continue
        if depth < 3 and re.search(r"\s", word):
            found |= module_references(shell_words(word, False), depth + 1)
    return found


def sequences(node):
    """The literal word sequences of one Python node."""
    def word(item):
        return item.value if isinstance(item, ast.Constant) and isinstance(item.value, str) else None
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [[node.value]]
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return [[word(item) for item in node.elts]]
    if isinstance(node, ast.Call):
        return [[word(item) for item in node.args]]
    return []


def imported(code, depth):
    """Modules that literal Python code imports, never failing on other text."""
    if depth >= 3 or len(code) > MAX_LITERAL:
        raise DeliveryError("execution literal coverage limit exceeded")
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError, RecursionError):
        return set()
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(item.name for item in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            found.add(node.module)
            found.update(node.module + "." + item.name for item in node.names if item.name != "*")
        elif (isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant)
              and isinstance(node.args[0].value, str)
              and getattr(node.func, "attr", getattr(node.func, "id", None)) in {"import_module", "__import__",
                                                                                 "run_module"}):
            found.add(node.args[0].value)
        for sequence in sequences(node):
            found |= module_references(sequence, depth + 1)
    return {name for name in found if MODULE.fullmatch(name)}


def redirections(words):
    """Remove redirection operators and their targets.

    Return the remaining words and whether stdin is a heredoc or other input.
    """
    result, stdin, skip = [], None, False
    for word in words:
        if skip:
            skip = False
            continue
        match = REDIRECTION.fullmatch(word)
        if match and not (match[1] == "*" and match[2] not in {">", ">>"}):
            if match[2] in {"<<", "<<-"}:
                stdin = "heredoc"
            elif match[2] in {"<<<", "<", "<>", "<&"} and stdin is None:
                stdin = "stdin"
            skip = not match[3]
            continue
        result.append(word)
    return result, stdin


def heredoc_word(text, start):
    """Quote-remove the complete delimiter word, including mixed E'OF' forms."""
    result, quote, quoted, index = [], None, False, start
    while index < len(text):
        char = text[index]
        if quote:
            if char == quote:
                quote = None
            elif char == "\\" and quote == '"':
                raise DeliveryError("unsupported heredoc delimiter syntax")
            else:
                result.append(char)
        elif char in " \t;&|<>()":
            break
        elif char == "$" and text[index + 1:index + 2] in {"'", '"'}:
            raise DeliveryError("unsupported heredoc delimiter syntax: ANSI/locale quoting")
        elif char in "'\"":
            quote, quoted = char, True
        elif char == "\\":
            quoted, index = True, index + 1
            if index >= len(text):
                raise DeliveryError("unsupported heredoc delimiter syntax")
            result.append(text[index])
        else:
            result.append(char)
        index += 1
    if quote or index == start:
        raise DeliveryError("unsupported heredoc delimiter syntax")
    return "".join(result), not quoted


class ActionLoader(yaml.SafeLoader):
    """Ambiguous YAML keys cannot silently replace a script invocation."""


class ActionMap(dict):
    pass


def mapping(loader, node):
    value = ActionMap()
    value.locations = {}
    value.line = node.start_mark.line + 1
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=True)
        if not isinstance(key, str) or key in value:
            raise DeliveryError("invalid or duplicate action mapping key")
        value[key] = loader.construct_object(value_node, deep=True)
        value.locations[key] = value_node.start_mark.line + 1 + int(getattr(value_node, "style", None) in {"|", ">"})
    return value


ActionLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)


class WorkflowLoader(ActionLoader):
    """Keep GitHub workflow keys such as plain `on` as strings."""

    yaml_implicit_resolvers = {
        first: [(tag, pattern) for tag, pattern in resolves if tag != "tag:yaml.org,2002:bool"]
        for first, resolves in ActionLoader.yaml_implicit_resolvers.items()
    }


WorkflowLoader.add_implicit_resolver("tag:yaml.org,2002:bool",
                                     re.compile(r"^(?:true|True|TRUE|false|False|FALSE)$"), list("tTfF"))


def safe_path(value):
    if (not isinstance(value, str) or not value or value.startswith("/") or "\\" in value
            or any(ord(c) < 32 or ord(c) == 127 for c in value)
            or any(p in {"", ".", "..", ".git"} for p in value.split("/"))):
        raise DeliveryError("unsafe source path: " + clean(value))
    return value


def scalars(value, skip=()):
    if isinstance(value, dict):
        for key, item in value.items():
            if key not in skip:
                yield from scalars(item, skip)
    elif isinstance(value, list):
        for item in value:
            yield from scalars(item, skip)
    elif isinstance(value, str):
        yield value


BUILDS_ROOT = "references/Hexalith.Builds"
BUILDS_CATALOG = "Props/Directory.Packages.props"


class Discovery:
    def __init__(self, git, revision, *, javascript_parser=None, pinned_source=None, module=None):
        self.git, self.revision = git, revision
        self.module = module
        self.items = git.items(revision)
        self.directories = set()
        self.index_directories(self.items)
        self.pinned_source = pinned_source
        self.pins, self.pin_errors, self.pin_probe_errors = {}, {}, {}
        self.builds_pin = None
        self.builds_catalog_checked = False
        self.files, self.errors, self.queue, self.visited = {}, [], deque(), set()
        self.headers, self.recipes = {}, {}
        self.total = 0
        self.javascript_parser = javascript_parser
        self.npm_seen = set()
        self.npm_roots = set()
        self.works_platform_targets = None
        self.proof_cache = {}
        # Fixed .NET calls whose computed working directory is directory data;
        # SDK selection is rechecked once pinned sources have been acquired.
        self.dotnet_directory_sites = []
        # Managed-assembly launches; their SDK fallback is rechecked the same way.
        self.dotnet_assembly_sites = []
        # Windows taskkill launches; rechecked if pinned sources acquired later add a shadow binary.
        self.taskkill_sites = []
        # Fixed Docker, Git, Aspire, Dapr, OpenSSL and Python launches; rechecked after later pins.
        self.docker_sites = []
        self.git_sites = []
        self.aspire_sites = []
        self.dapr_sites = []
        self.openssl_sites = []
        self.python_exec_sites = []
        self.forward_stack, self.forward_budget = (), 0
        # Sources other discovered code imports, the files importing each, and
        # proofs that only see callers and mutations inside their own source.
        self.imported_sources, self.importers, self.exported_proofs = set(), {}, []
        # Cross-module environment helper and forwarded-env parameter proofs,
        # verified once the complete discovered import graph is known.
        self.env_helper_proofs, self.forwarded_env_proofs = [], []
        self.parsed_python, self.python_context = {}, {}
        # Name-based import index: the dotted-name patterns that each source's
        # Python code imports, and sources holding an import that names no module.
        self.import_names, self.unresolved_imports = {}, {}
        # How each source binds and uses the modules it imports, so that a
        # module-level wrapper proof can tell whether an importer reaches its name.
        self.import_records, self.import_record_keys = {}, set()
        # Sources that hand their own bindings on through globals(), locals() or vars().
        self.namespace_reflection = set()
        # Python sources whose literal text names a workflow command file or form.
        self.workflow_text = set()
        # Test boundary: how each file was reached, and diagnostics at process,
        # execution-literal and dynamic-load sites, decided once all paths are known.
        self.origins, self.tentative, self.observations = {}, [], []
        self.window, self.importer, self.exhausted = None, None, False
        # Literal argvs that a proved forwarded wrapper ran, keyed by id and
        # holding the node so that the id stays unique.
        self.forwarded_argvs = {}

    def index_directories(self, paths):
        for item in paths:
            parts = item.split("/")
            self.directories.update("/".join(parts[:index]) for index in range(1, len(parts)))

    def acquire_builds(self, *, tools=False, catalog=False):
        """Authenticate once. Only a runtime import can expose Tools/ to discovery."""
        path = BUILDS_ROOT
        if path in self.pin_errors:
            raise DeliveryError(self.pin_errors[path])
        try:
            if self.builds_pin is None:
                item = self.items.get(path)
                if item is None or item[:2] != ("160000", "commit") or not hasattr(self.pinned_source, "builds"):
                    raise DeliveryError("missing or unsafe Builds gitlink")
                revision = item[2]
                self.builds_pin = (self.pinned_source.builds(path, revision), revision)
            source, revision = self.builds_pin
            if catalog and not self.builds_catalog_checked:
                item = source.items(revision, BUILDS_CATALOG).get(BUILDS_CATALOG)
                if item is None or item[:2] not in (("100644", "blob"), ("100755", "blob")):
                    raise DeliveryError("missing or unsafe Builds package catalog")
                self.builds_catalog_checked = True
            if not tools or path in self.directories:
                return
            entries = {
                path + "/" + item_path: value
                for item, value in source.items(revision).items()
                for item_path in (safe_path(item),)
                if item_path.startswith("Tools/")
            }
            self.items.update(entries)
            self.index_directories(entries)
            self.directories.add(path)
        except (ValueError, UnicodeError) as error:
            self.pin_errors[path] = str(error)
            raise

    def acquire(self, path, *, record_error=True):
        if path in self.pins:
            return
        if path in self.pin_errors:
            raise DeliveryError(self.pin_errors[path])
        if path in self.pin_probe_errors:
            message = self.pin_probe_errors[path]
            if record_error:
                self.pin_errors[path] = message
                raise DeliveryError(message)
            raise UnauthorizedPinnedSourceError(message)
        try:
            mode, kind, revision = self.items[path]
            if self.pinned_source is None or (mode, kind) != ("160000", "commit"):
                raise DeliveryError("unsafe non-directory source path component: " + clean(path))
            source = self.pinned_source(path, revision)
            entries = {path + "/" + safe_path(item): value for item, value in source.items(revision).items()}
            self.items.update(entries)
            self.index_directories(entries)
            self.directories.add(path)
            self.pins[path] = (source, revision)
        except (ValueError, UnicodeError) as error:
            if not record_error and isinstance(error, UnauthorizedPinnedSourceError):
                self.pin_probe_errors[path] = str(error)
            else:
                self.pin_errors[path] = str(error)
            raise

    def source_root(self, path):
        return next((root for root in self.pins if path == root or path.startswith(root + "/")), None)

    def blob(self, path):
        if self.builds_pin is not None and path in self.items and path.startswith(BUILDS_ROOT + "/Tools/"):
            git, revision = self.builds_pin
            return git.blob(revision, path.removeprefix(BUILDS_ROOT + "/"))
        root = self.source_root(path)
        if root is not None:
            git, revision = self.pins[root]
            return git.blob(revision, path.removeprefix(root + "/"))
        return self.git.blob(self.revision, path)

    def error(self, path, line, message, *, boundary=False):
        if boundary or (self.window is not None and path == self.window):
            # A test boundary site; discover() decides it from the paths to its source.
            self.tentative.append((path, line, message))
        else:
            self.errors.append(f"{clean(path)}:{line}: {clean(message)}")

    def regular(self, path):
        item = self.items.get(path)
        return item is not None and item[:2] in (("100644", "blob"), ("100755", "blob"))

    def header(self, path):
        if path not in self.headers:
            self.headers[path] = shebang(self.blob(path).split(b"\n", 1)[0])
        return self.headers[path]

    def script_format(self, path):
        """A tracked script by suffix, or an extensionless file with a supported shebang."""
        suffix = PurePosixPath(path).suffix.lower()
        if suffix:
            return FORMATS.get(suffix)
        return self.header(path)

    def add(self, path, fmt=None, cwd=".", action=None, *, python_roots=None, sourced=False, origin=None,
            bash_syntax=None):
        path = safe_path(path)
        if not self.regular(path):
            raise DeliveryError("missing or unsafe regular script/action: " + clean(path))
        fmt = fmt or FORMATS.get(PurePosixPath(path).suffix.lower()) or self.header(path)
        if fmt not in set(FORMATS.values()):
            raise DeliveryError("unsupported local-script language: " + clean(path))
        if path not in self.files:
            if len(self.files) >= MAX_FILES:
                self.exhausted = True
                raise DeliveryError("module selected-file limit exceeded")
            raw = self.blob(path)
            self.total += len(raw)
            if self.total > MAX_BYTES:
                self.exhausted = True
                raise DeliveryError("module selected-source byte limit exceeded")
            try:
                text = raw.decode("utf-8")
            except UnicodeError:
                raise DeliveryError("source is not UTF-8: " + clean(path)) from None
            if "\0" in text:
                raise DeliveryError("source contains NUL: " + clean(path))
            self.files[path] = {"format": fmt, "text": text}
        elif self.files[path]["format"] != fmt:
            raise DeliveryError("ambiguous script language: " + clean(path))
        # A unittest selection, a static import by a named source, or any other path.
        self.origins.setdefault(path, set()).add(
            origin or (("import", self.importer) if self.importer is not None else ("product",)))
        if fmt == "bash" and bash_syntax is None:
            header = self.files[path]["text"].partition("\n")[0]
            bash_syntax = not header.startswith("#!") or bool(BASH_SHEBANG.match(header))
        key = (path, cwd, action, python_roots, sourced, bash_syntax)
        if key not in self.visited:
            self.visited.add(key)
            if len(self.visited) > 4 * MAX_FILES:
                self.exhausted = True
                raise DeliveryError("script traversal limit exceeded")
            self.queue.append(key)

    def expand(self, value, path, action):
        """Replace workspace, action and script-root anchors; report anchoring."""
        value = value.replace("\\", "/")
        parent = str(PurePosixPath(path).parent)
        markers = [("${{ github.workspace }}", "."), ("${GITHUB_WORKSPACE}", "."), ("$GITHUB_WORKSPACE", "."),
                   ("$env:GITHUB_WORKSPACE", "."), ("${env:GITHUB_WORKSPACE}", "."),
                   ("$PSScriptRoot", parent), ("${PSScriptRoot}", parent)]
        if action:
            markers += [(marker, action) for marker in (
                "${{ github.action_path }}", "${GITHUB_ACTION_PATH}", "$GITHUB_ACTION_PATH",
                "$env:GITHUB_ACTION_PATH", "${env:GITHUB_ACTION_PATH}")]
        anchored = False
        for marker, replacement in sorted(markers, key=lambda pair: len(pair[0]), reverse=True):
            # $GITHUB_WORKSPACE_TOOLS is another variable, not an anchor.
            pattern = re.escape(marker) + ("(?![A-Za-z0-9_])" if marker[-1].isalnum() else "")
            anchored |= re.match(pattern, value) is not None
            value = re.sub(pattern, lambda _: replacement, value)
        return value, anchored

    def resolve(self, value, *, path, cwd, action, allow_root=False, record_pin_error=True,
                allow_builds_tools=False, allow_builds_catalog=False):
        if not isinstance(value, str):
            raise DeliveryError("unresolved local-script target")
        value, anchored = self.expand(value, path, action)
        if any(c in value for c in ("$", "`", "*", "?", "{", "}", "~")):
            raise DeliveryError("unresolved local-script target: " + clean(value))
        joined = posixpath.join("." if anchored else cwd, value)
        components, traversed = joined.split("/"), []
        for index, component in enumerate(components):
            if component in {"", "."}:
                continue
            if component == "..":
                if (not traversed or "/".join(traversed) in self.pins
                        or (self.builds_pin is not None and "/".join(traversed) == BUILDS_ROOT)):
                    raise DeliveryError("source path escapes module")
                traversed.pop()
            else:
                traversed.append(component)
                prefix = "/".join(traversed)
                if allow_builds_catalog and prefix == BUILDS_ROOT:
                    suffix = components[index + 1:]
                    if suffix in ([], ["Props"], BUILDS_CATALOG.split("/")):
                        self.acquire_builds(catalog=bool(suffix))
                        continue
                item = self.items.get(prefix)
                if item is None:
                    continue
                remaining = components[index + 1:]
                if (item[:2] == ("160000", "commit") and self.pinned_source is not None and (remaining or allow_root)
                        and prefix.startswith("references/") and prefix.count("/") == 1):
                    if any(item in {"", ".", "..", ".git"} for item in remaining):
                        message = "unsafe source path within pinned source: " + clean(value)
                        if allow_builds_catalog and prefix == BUILDS_ROOT:
                            self.pin_probe_errors.setdefault(prefix, message)
                        raise DeliveryError(message)
                    if allow_builds_tools and prefix == BUILDS_ROOT and remaining and remaining[0] == "Tools":
                        self.acquire_builds(tools=True)
                    else:
                        self.acquire(prefix, record_error=record_pin_error)
                elif remaining:
                    raise DeliveryError("unsafe non-directory source path component: " + clean(prefix))
        value = posixpath.normpath(joined)
        if allow_root and value == ".":
            return value
        return safe_path(value)

    def candidates(self, value, bases):
        """Tracked regular blobs that an expanded relative literal names from each base."""
        matches = []
        for base in bases:
            joined = posixpath.normpath(posixpath.join(base, value))
            if (joined not in matches and not joined.startswith(("../", "/")) and joined != ".."
                    and ".git" not in joined.split("/") and self.regular(joined)):
                matches.append(joined)
        return matches

    def targets(self, value, *, path, cwd, action, bases):
        """Resolve an execution-position literal; fail only when no base names it."""
        precise = self.resolve(value, path=path, cwd=cwd, action=action)
        if precise in self.items:
            return [precise]
        expanded, anchored = self.expand(value, path, action)
        matches = [] if anchored or self.source_root(precise) else self.candidates(expanded, bases)
        if not matches:
            raise DeliveryError("missing or unsafe regular script/action: " + clean(precise))
        return matches

    def locate(self, value, path, action, bases):
        """Rule 1: the tracked scripts that a data literal names, never failing."""
        if not isinstance(value, str) or "\n" in value or "\0" in value:
            return []
        expanded, anchored = self.expand(value, path, action)
        if not expanded or expanded.startswith("/") or any(c in expanded for c in "$`*?{}~"):
            return []
        result = []
        for match in self.candidates(expanded, ["."] if anchored else bases):
            try:
                fmt = self.files[match]["format"] if match in self.files else self.script_format(match)
            except (ValueError, UnicodeError):
                # add() reports the same bounded-read failure at the literal.
                result.append((match, None))
                continue
            if fmt in SCRIPTS:
                result.append((match, fmt))
        return result

    def bases(self, path, action, cwds):
        root = self.source_root(path)
        return list(dict.fromkeys([".", str(PurePosixPath(path).parent), *([root] if root else []),
                                   *([action] if action else []), *cwds]))

    def include(self, literals, path, cwd, action, bases):
        """Traverse literal references in every supplied invocation context."""
        for number, value in literals:
            for candidate in sorted(tokens(value)):
                for match, fmt in self.locate(candidate, path, action, bases):
                    try:
                        self.add(match, fmt, cwd=cwd, action=action)
                    except (ValueError, UnicodeError) as error:
                        self.error(path, number, "local-script discovery: " + clean(error))

    def references(self, words, path, number, *, boundary=False):
        """Every literal-sequence entry point preserves coverage-limit errors.

        An unreadable Python sequence is an execution literal, a test boundary site.
        """
        try:
            return module_references(words)
        except (ValueError, RecursionError) as error:
            self.error(path, number, "local-script discovery: " + clean(error), boundary=boundary)
            return set()

    def include_modules(self, modules, path, cwd, action, bases):
        """Rule 1 for module names: include every local module a -m/-c literal names.

        A module resolves from every base as an import root; its file, package
        initializer and __main__.py, and every enclosing __init__.py, are
        included and traversed under each invocation context.
        """
        for number, module in sorted(set(modules)):
            for root in bases:
                stem = posixpath.normpath(posixpath.join(root, module.replace(".", "/")))
                if stem == ".." or stem.startswith("../") or ".git" in stem.split("/"):
                    continue
                try:
                    self.import_path(stem)
                    files = [candidate for candidate in (stem + ".py", stem + "/__init__.py", stem + "/__main__.py")
                             if candidate in self.items]
                    if not files and stem not in self.directories:
                        continue
                    # Namespace packages also execute every regular ancestor
                    # initializer, and unsafe initializers must fail visibly.
                    for target in files or [stem + "/__init__.py"]:
                        self.add_module(target, cwd, action, (root,))
                except (ValueError, UnicodeError) as error:
                    self.error(path, number, "local-script discovery: " + clean(error))

    def language(self, path, fmt):
        """An execution-position target in another script language fails coverage."""
        if not self.regular(path):
            return
        suffix = PurePosixPath(path).suffix.lower()
        own = FORMATS.get(suffix) if suffix else self.header(path)
        if fmt is None:
            # Direct execution follows the shebang, which must agree with the suffix.
            if own in SCRIPTS and self.header(path) not in {None, own}:
                raise DeliveryError("ambiguous script language: " + clean(path))
        elif own is not None and own != fmt:
            raise DeliveryError("unsupported cross-language script invocation: " + clean(path))

    def tests(self):
        """Whether tracked Python files match conventional test discovery."""
        return any(self.regular(item) and re.fullmatch(r"conftest\.py|test.*\.py|.*_test\.py", PurePosixPath(item).name)
                   for item in self.items)

    def task_runner(self, name, args, bases):
        """Fail a recognized runner that executes tracked module recipes or tests."""
        if name in RECIPES and any(argument.split("=", 1)[0] in RECIPE_LOCATIONS or (
                argument[:1] == "-" and argument[1:2] != "-" and argument[:2] in RECIPE_LOCATIONS)
                for argument in args):
            raise DeliveryError("unsupported task runner recipe location: " + clean(name))
        if name in TEST_RUNNERS and self.tests():
            raise DeliveryError("unsupported test runner with tracked module tests: " + clean(TEST_RUNNERS[name]))
        if name in RECIPES and self.recipe(RECIPES[name], bases):
            raise DeliveryError("unsupported task runner with tracked module recipes: " + clean(name))

    def unittest_discovery(self, args, path, cwd, action, *, proved=False):
        """Follow unittest discover with an explicit directory and a literal filename pattern.

        proved: the invocation starts without the workflow command file variables.
        """
        options, index = {}, 1
        while index < len(args):
            argument = args[index]
            index += 1
            if argument in {"-v", "--verbose", "-q", "--quiet"}:
                continue
            key = {"-s": "start", "--start-directory": "start", "-p": "pattern", "--pattern": "pattern"}.get(argument)
            if key is None or key in options or index >= len(args) or args[index].startswith("-"):
                raise DeliveryError("unsupported unittest discovery options")
            options[key] = args[index]
            index += 1
        if "start" not in options:
            raise DeliveryError("unsupported test runner with tracked module tests: unittest")
        pattern = options.get("pattern", "test*.py")
        if not re.fullmatch(r"[A-Za-z0-9_*?]+\.py", pattern):
            raise DeliveryError("unresolved unittest discovery filename pattern")
        start = self.resolve(options["start"], path=path, cwd=cwd, action=action, allow_root=True)
        if start != "." and start not in self.directories:
            raise DeliveryError("missing committed unittest discovery directory: " + clean(start))
        prefix = start + "/" if start != "." else ""
        for item in sorted(self.items):
            if item.startswith(prefix):
                if not self.regular(item) or PurePosixPath(item).suffix.lower() in {".pyc", ".pyo", ".pyd", ".so"}:
                    raise DeliveryError("unsafe unittest discovery source: " + clean(item))
                name = posixpath.basename(item).lower()
                # Include initializers for load_tests and every filename
                # matching the pattern on either Windows or POSIX. The matching
                # modules are test sources; initializers remain package code.
                if name == "__init__.py":
                    self.add_module(item, cwd, action, (start,))
                elif fnmatchcase(name, pattern.lower()):
                    self.add_module(item, cwd, action, (start,), test=True, proved=proved)

    def unittest_invocation(self, args, path, cwd, action, *, proved=False):
        """Follow unittest with literal test module or file names; False for other forms.

        The loader imports a dotted name's longest importable prefix, so the
        longest local prefix must be a module file: a package runs its own
        load_tests. A file operand under the working directory names its module.
        """
        names = [argument for argument in args if argument not in UNITTEST_FLAGS]
        if not names or names[0] == "discover":
            return False
        roots = tuple(dict.fromkeys((cwd, str(PurePosixPath(path).parent), ".")))
        selected = []
        for name in names:
            if name.lower().endswith(".py"):
                target = self.resolve(name, path=path, cwd=cwd, action=action)
                relative = posixpath.relpath(target, cwd)
                if (not self.regular(target) or relative == ".." or relative.startswith("../")
                        or not all(re.fullmatch(r"[A-Za-z_]\w*", part) for part in relative[:-3].split("/"))):
                    return False
                selected.append(target)
                continue
            if not DOTTED_NAME.fullmatch(name):
                return False
            parts = name.split(".")
            for size in range(len(parts), 0, -1):
                stems = [stem for stem in dict.fromkeys(posixpath.normpath(posixpath.join(root, *parts[:size]))
                                                        for root in roots)
                         if stem != ".." and not stem.startswith("../") and ".git" not in stem.split("/")]
                for stem in stems:
                    self.import_path(stem)
                if any(stem + "/__init__.py" in self.items or stem in self.directories for stem in stems):
                    return False
                modules = [stem + ".py" for stem in stems if stem + ".py" in self.items]
                if modules:
                    selected.extend(modules)
                    break
            else:
                # A name without any local prefix is an installed test module,
                # unless another import root could supply a tracked module or
                # package that carries its first component.
                if parts[0].casefold() in self.tracked_module_names():
                    raise DeliveryError("unsupported test runner with tracked module tests: unittest")
        for target in selected:
            self.add_module(target, cwd, action, (cwd,), test=True, proved=proved)
        return True

    def tracked_module_names(self):
        """Case-folded names that tracked Python modules and directories (packages) can be imported by."""
        names = {posixpath.basename(directory).casefold() for directory in self.directories}
        for item in self.items:
            base = posixpath.basename(item).casefold()
            if base.endswith((".py", ".pyw", ".pyc", ".pyd", ".so")):
                names.add(base.split(".", 1)[0])
        return names

    def recipe(self, names, bases):
        for base in bases:
            for name in names:
                candidate = posixpath.normpath(posixpath.join(base, name))
                if candidate in self.items:
                    return candidate
        return None

    def recipe_names(self, bases):
        """Script names that Python project runners resolve from tracked recipe files."""
        names = set()
        for base in bases:
            for name in ("pyproject.toml", "Pipfile", "hatch.toml"):
                candidate = posixpath.normpath(posixpath.join(base, name))
                if candidate not in self.items:
                    continue
                if candidate not in self.recipes:
                    try:
                        data = tomllib.loads(self.blob(candidate).decode("utf-8"))
                    except (ValueError, UnicodeError):
                        raise DeliveryError("unreadable task runner recipe: " + clean(candidate)) from None
                    found = set()
                    def table(value, *keys):
                        for key in keys:
                            value = value.get(key) if isinstance(value, dict) else None
                        if isinstance(value, dict):
                            found.update(map(str, value))
                    table(data, "project", "scripts")
                    table(data, "project", "gui-scripts")
                    table(data, "tool", "poetry", "scripts")
                    table(data, "tool", "pdm", "scripts")
                    table(data, "tool", "poe", "tasks")
                    table(data, "scripts")
                    hatch = data.get("tool", {}).get("hatch") if isinstance(data.get("tool"), dict) else None
                    for environments in (hatch.get("envs") if isinstance(hatch, dict) else None, data.get("envs")):
                        if isinstance(environments, dict):
                            for environment in environments.values():
                                table(environment, "scripts")
                    self.recipes[candidate] = found
                names |= self.recipes[candidate]
        return names

    def project_preparation(self, name, words, bases):
        """Project synchronization may execute a tracked backend before a child."""
        if name == "uv":
            remaining, flags = list(words), set()
            # Global and run options end at the visible child, whose arguments
            # cannot disable preparation already performed by uv.
            for _ in range(2):
                while remaining and remaining[0].startswith("-"):
                    key, equals, value = remaining.pop(0).partition("=")
                    if key == "--":
                        break
                    flags.add(key)
                    if key in UV_VALUES and not equals and remaining:
                        value = remaining.pop(0)
                    if key in {"--with", "-w", "--with-editable", "--with-requirements"}:
                        local = (key in {"--with-editable", "--with-requirements"}
                                 or re.search(r"[$`]|(?:^|[ @])(?:[./~]|file:)", value)
                                 or any(posixpath.normpath(posixpath.join(base, value)) in self.items
                                        or posixpath.normpath(posixpath.join(base, value)) in self.directories
                                        for base in bases))
                        if local:
                            raise DeliveryError("unsupported local dependency preparation: " + name)
                    if key in {"-m", "--module"}:
                        break
                if remaining[:1] != ["run"]:
                    break
                remaining.pop(0)
            if flags & {"--no-project", "--no-sync"}:
                return
        for base in bases:
            candidate = posixpath.normpath(posixpath.join(base, "pyproject.toml"))
            if candidate not in self.items:
                continue
            try:
                project = tomllib.loads(self.blob(candidate).decode("utf-8"))
            except (ValueError, UnicodeError):
                raise DeliveryError("unreadable task runner recipe: " + clean(candidate)) from None
            if "build-system" in project or self.recipe(("setup.py", "setup.cfg"), bases):
                raise DeliveryError("unsupported local project preparation with tracked build backend: " + name)

    def discover_works_platform(self, path, action):
        """Traverse the known checkout/export from its committed Platform tree.

        The action initializes the recorded direct gitlink and supplies no
        Works/SDK root overrides. The preparation clone detaches at that
        checkout's HEAD, then calls the two fixed preparation scripts. The
        coordinator loads the snapshot module from the initialized checkout,
        copies ordinary source bytes from that checkout into the detached
        clone, and uses the pinned snapshot implementation to export them.
        Its shell verifier runs from those exported source bytes. Any
        committed gitlink commit is acceptable when its tree holds the
        reviewed export implementation. Resolve each executable within the
        committed source; the Python callsites enter ordinary discovery so
        unresolved descendants still fail.
        """
        for source, digest in WORKS_PLATFORM_INPUTS.items():
            if not self.regular(source) or works_fingerprint(source, self.blob(source)) != digest:
                raise DeliveryError("unproved computed Platform source: " + clean(source))
        import_roots = {"", *(posixpath.dirname(source) for source in WORKS_PLATFORM_INPUTS
                              if source.endswith(".py"))}
        protected_imports = sys.stdlib_module_names | {"sitecustomize", "usercustomize"}
        for candidate in sorted(self.items.keys() | self.directories):
            parent, name = posixpath.split(candidate)
            if parent in import_roots and name.split(".", 1)[0] in protected_imports and (
                    "." not in name or name.endswith((".py", ".pyc", ".so", ".pyd"))):
                raise DeliveryError("unproved computed Platform import shadow: " + clean(candidate))
        if self.items.get(WORKS_PLATFORM_ROOT, (None, None))[:2] != ("160000", "commit"):
            raise DeliveryError("unproved Platform gitlink for computed checkout/export: " + WORKS_PLATFORM_ROOT)
        self.acquire(WORKS_PLATFORM_ROOT)
        for source, digest in WORKS_PLATFORM_EXPORT.items():
            source = WORKS_PLATFORM_ROOT + "/" + source
            if not self.regular(source) or hashlib.sha256(self.blob(source)).hexdigest() != digest:
                raise DeliveryError("unproved computed Platform source: " + clean(source))
            # The loader may run committed bytecode for this module instead of
            # the reviewed source, including through a non-directory cache.
            directory, name = posixpath.split(source)
            cache, stem = directory + "/__pycache__", posixpath.splitext(name)[0] + "."
            for item in sorted(self.items):
                if item == cache or (item.startswith(cache + "/")
                                     and item[len(cache) + 1:].split("/", 1)[0].startswith(stem)):
                    raise DeliveryError("unproved computed Platform source: " + clean(item))
        targets = {}
        for callsite, (entry, language) in WORKS_PLATFORM_ENTRIES.items():
            target = self.resolve("$GITHUB_WORKSPACE/" + WORKS_PLATFORM_ROOT + "/" + entry,
                                  path=path, cwd=".", action=action)
            if not self.regular(target):
                raise DeliveryError("missing or unsafe regular script/action: " + clean(target))
            self.language(target, language)
            targets[callsite] = (target, language)
        self.works_platform_targets = targets

    def works_platform_context(self, path, cwd, action, offset):
        # Both locked steps run from the default workspace without path overrides.
        return (self.works_platform_targets is not None and path in WORKS_PLATFORM_INPUTS and cwd == "." and offset == 0
                and action == posixpath.dirname(WORKS_PLATFORM_ACTION))

    def works_platform_export_context(self, path, cwd, action, offset):
        # Reviewed export implementation verified by exact SHA-256 and absence of bytecode cache.
        return (self.works_platform_targets is not None and cwd == "." and offset == 0
                and action == posixpath.dirname(WORKS_PLATFORM_ACTION)
                and path.startswith(WORKS_PLATFORM_ROOT + "/")
                and path[len(WORKS_PLATFORM_ROOT) + 1:] in WORKS_PLATFORM_EXPORT)

    @cached_property
    def mcpcli_prepared_callers(self):
        """Bound and cache the caller inventory, including an inconclusive result."""
        workflows, callers = {}, {role: [] for role in MCPCLI_ACTION_DIGESTS}
        role_dirs = {f".github/actions/{role}": role for role in callers}
        own_repo = "hexalith/hexalith.mcpcli/"

        def is_workflow(path):
            parent, name = posixpath.split(path)
            return parent == ".github/workflows" and name.endswith((".yml", ".yaml"))

        pending = deque(path for path in sorted(self.items) if is_workflow(path)
                        or (path.startswith(".github/actions/") and posixpath.basename(path) in ACTION_METADATA))
        queued = set(pending)
        paths = {}
        for path in self.items.keys() | self.directories:
            paths.setdefault(path.casefold(), []).append(path)

        def local_action(target):
            parts = []
            # Walk before normalizing so a symlink/gitlink followed by ".."
            # does not disappear. Calls from platform jobs may ignore case.
            for part in target.split("/"):
                if part in ("", "."):
                    continue
                if part == ".." and parts:
                    parts.pop()
                else:
                    candidate = "/".join([*parts, safe_path(part)])
                    selected = paths.get(candidate.casefold(), [])
                    if len(selected) != 1 or selected[0] not in self.directories or selected[0] in self.items:
                        raise DeliveryError("unsafe or ambiguous local action: " + clean(target))
                    parts.append(posixpath.basename(selected[0]))
            directory = "/".join(parts)
            metadata = [path for name in ACTION_METADATA for path in paths.get(f"{directory}/{name}".casefold(), [])]
            if len(metadata) != 1 or not self.regular(metadata[0]):
                raise DeliveryError("unsafe or ambiguous local action: " + clean(target))
            return directory, metadata[0]

        def check_steps(steps, path, job=None):
            if not isinstance(steps, list):
                raise ValueError
            for index, step in enumerate(steps):
                if not isinstance(step, dict):
                    raise ValueError
                if "uses" not in step:
                    continue
                target = step["uses"]
                if not isinstance(target, str) or "${{" in target:
                    raise ValueError
                target = target.strip().replace("\\", "/")
                if target.startswith("./"):
                    directory, metadata = local_action(target)
                    if metadata not in queued:
                        # Outside the scanner's action roots, only a referenced
                        # manifest is part of the caller proof.
                        if len(queued) >= MAX_FILES:
                            raise DeliveryError("module selected-file limit exceeded")
                        pending.append(metadata)
                        queued.add(metadata)
                    role = role_dirs.get(directory.casefold())
                else:
                    remote, at, _ = target.casefold().partition("@")
                    role = (role_dirs.get(posixpath.normpath(remote[len(own_repo):]))
                            if at and remote.startswith(own_repo) else None)
                if role is not None:
                    callers[role].append((path, job, index))

        total, path = 0, ".github"
        try:
            while pending:
                if len(queued) > MAX_FILES:
                    raise DeliveryError("module selected-file limit exceeded")
                path = pending.popleft()
                if not self.regular(path):
                    raise ValueError
                data = self.blob(path)
                total += len(data)
                if total > MAX_BYTES:
                    raise DeliveryError("module selected-source byte limit exceeded")
                workflow = is_workflow(path)
                value = yaml.load(data, Loader=WorkflowLoader if workflow else ActionLoader)
                if workflow:
                    workflows[path] = value
                    for job, options in value["jobs"].items():
                        if not isinstance(options, dict):
                            raise ValueError
                        if "steps" in options:
                            check_steps(options["steps"], path, job)
                elif value["runs"]["using"] == "composite":
                    check_steps(value["runs"]["steps"], path)
        except (KeyError, AttributeError, TypeError, ValueError, yaml.YAMLError, RecursionError) as error:
            detail = ": " + clean(error) if isinstance(error, DeliveryError) else ""
            return None, None, "unproved McpCli prepared Python callers in " + clean(path) + detail
        return workflows, callers, None

    def mcpcli_prepared_python(self, path, role, config):
        """Prove the managed caller or the exact dormant migration action."""
        workflows, calls, failure = self.mcpcli_prepared_callers
        if failure is not None:
            raise DeliveryError(failure)
        try:
            hooks, jobs = config["hooks"], config["jobs"]
            directory = posixpath.dirname(path)
            if (not isinstance(hooks, list) or not all(isinstance(item, str) for item in hooks)
                    or not isinstance(jobs, dict)
                    or any(f"{directory}/{name}" in self.items for name in ACTION_METADATA
                           if f"{directory}/{name}" != path)):
                raise ValueError
            workflow = workflows[MANAGED_CI_WORKFLOW]
            explicit = calls[role]
            hook = role == "after-unit-tests"
            if hook and role in hooks:
                if explicit or role in jobs:
                    raise ValueError
                return "hook"  # The existing shared CI proof still applies.
            if role in hooks:
                raise ValueError
            if role not in jobs:
                if explicit or hashlib.sha256(self.blob(path)).hexdigest() != MCPCLI_ACTION_DIGESTS[role]:
                    raise DeliveryError("unproved dormant McpCli prepared Python action or competing caller")
                return "dormant"
            if hook:
                raise ValueError

            name = f"custom-{role}"
            release = config["buildsTag"]
            solution = config.get("solution")
            job = workflow["jobs"][name]
            step_env = {
                "HEXALITH_JOB_NAME": role,
                "HEXALITH_JOB_NEEDS": "${{ toJSON(needs) }}",
                "HEXALITH_JOB_PARAMETERS": "{}",
                "HEXALITH_QUALIFICATION_PARAMETERS": "{}",
            }
            setup = jobs[role]["setup"]
            if (not isinstance(release, str) or not NATIVE_PYTHON_RELEASE.fullmatch(release)
                    or not isinstance(solution, str) or not solution.endswith(".slnx")
                    or not self.regular(safe_path(solution))
                    or "env" in workflow or "defaults" in workflow
                    or workflow["jobs"]["ci"]["uses"] != "Hexalith/Hexalith.Builds/.github/workflows/ci.yml@" + release
                    or jobs[role]["runner"] != "ubuntu-latest" or jobs[role].get("trigger", "ci") != "ci"
                    or not isinstance(setup, dict) or set(setup) != {"dapr", "aspire"}
                    or setup["dapr"] is not True or setup["aspire"] is not True
                    or explicit != [(MANAGED_CI_WORKFLOW, name, 1)]
                    or set(job) - {"needs", "runs-on", "permissions", "steps", "timeout-minutes"}
                    or job["runs-on"] != "ubuntu-latest" or job["needs"] != ["ci"]
                    or job["steps"] != [
                        {"uses": "Hexalith/Hexalith.Builds/Github/prepare@" + release, "with": {"job-name": role}},
                        {"uses": f"./{directory}", "env": step_env},
                    ]):
                raise ValueError
        except DeliveryError:
            raise
        except (KeyError, AttributeError, TypeError, ValueError):
            raise DeliveryError("unproved McpCli prepared Python job binding or competing caller") from None
        return "job"

    def native_python_command(self, command, path, cwd, steps, index):
        """Bind prepared Python in the native hook and approved McpCli callsites."""
        match = NATIVE_PYTHON_COMMAND.fullmatch(command)
        role = MCPCLI_ACTION_ROLES.get(path) if self.module == "Hexalith.McpCli" else None
        if cwd == "." and role in MCPCLI_PREPARED_CALLS and match is not None:
            expected = MCPCLI_PREPARED_CALLS[role][:index + 1]
            if len(expected) != index + 1:
                return command
            for step, (seconds, mode) in zip(steps, expected):
                literal = (f"timeout --signal=TERM --kill-after=30s {seconds} "
                           f"{NATIVE_PYTHON_EXPANSION} scripts/product_ci.py {mode}")
                if (not isinstance(step, dict) or set(step) - {"name", "run", "shell"} or step.get("shell") != "bash"
                        or step.get("run") not in (literal, literal + "\n")):
                    return command
            self.mcpcli_prepared_python(path, role, self.json(".github/hexalith-ci.json"))
            return match["timeout"] + "python" + match["arguments"]
        if cwd == "." and role == "linux-live" and command == MCPCLI_VERSION_GUARD:
            if index != 0 or set(steps[index]) - {"name", "run", "shell"}:
                return command
            self.mcpcli_prepared_python(path, role, self.json(".github/hexalith-ci.json"))
            # Keep the original line of the literal -c source and use the normal
            # Python discovery path. The exact whole shell guard runs no script.
            return "\n" * 4 + "python -c " + shlex.quote(MCPCLI_VERSION_SOURCE)
        if match is None or cwd != "." or path not in {
            NATIVE_PYTHON_HOOK + "/action.yml", NATIVE_PYTHON_HOOK + "/action.yaml"
        }:
            return command
        config = self.json(".github/hexalith-ci.json")
        if role == "after-unit-tests" and self.mcpcli_prepared_python(path, role, config) == "dormant":
            return match["timeout"] + "python" + match["arguments"]
        hooks = config.get("hooks")
        if config.get("aspire") is not True or not isinstance(hooks, list) or hooks.count("after-unit-tests") != 1:
            raise DeliveryError("shared prepared Python requires the enabled native CI hook")
        workflow = MANAGED_CI_WORKFLOW
        if not self.regular(workflow):
            raise DeliveryError("shared prepared Python requires the committed managed CI workflow")
        try:
            value = yaml.load(self.blob(workflow), Loader=WorkflowLoader)
            caller = value["jobs"]["ci"]
            release = config.get("buildsTag")
            arguments = caller.get("with", {})
            if (not isinstance(release, str) or not NATIVE_PYTHON_RELEASE.fullmatch(release)
                    or caller["uses"] != "Hexalith/Hexalith.Builds/.github/workflows/ci.yml@" + release
                    or "env" in value or set(caller) - {"uses", "permissions", "secrets", "with"}
                    or not isinstance(arguments, dict)
                    or set(arguments) - {"job-timeout-minutes", "additional-sdk-version"}):
                raise ValueError
        except (KeyError, AttributeError, TypeError, ValueError, yaml.YAMLError, RecursionError):
            raise DeliveryError("shared prepared Python requires the committed managed CI workflow") from None
        return match["timeout"] + "python" + match["arguments"]

    def action(self, path, text):
        try:
            value = yaml.load(text, Loader=ActionLoader)
            if (not isinstance(value, dict) or not isinstance(value.get("runs"), dict)
                    or value["runs"].get("using") != "composite"
                    or not isinstance(value["runs"].get("steps"), list)):
                raise DeliveryError("invalid composite action")
            if len(value["runs"]["steps"]) > 1000:
                raise DeliveryError("action step limit exceeded")
        except (yaml.YAMLError, RecursionError, TypeError, ValueError) as error:
            self.error(path, 1, "invalid action/discovery: " + clean(error))
            return
        parent = str(PurePosixPath(path).parent)
        if self.module == "Hexalith.Works" and path == WORKS_PLATFORM_ACTION:
            try:
                self.discover_works_platform(path, parent)
            except (ValueError, UnicodeError) as error:
                self.error(path, 1, "local-script discovery: " + clean(error))
        literals, cwds = [(1, item) for key, item in value.items() if key != "runs" for item in scalars(item)], ["."]
        # Each step is discovered independently and anchored at its own line.
        steps = value["runs"]["steps"]
        for index, step in enumerate(steps):
            line = getattr(step, "line", 1)
            try:
                if not isinstance(step, dict):
                    raise DeliveryError("invalid action step")
                literals += [(line, item) for item in scalars(step, ("run", "shell"))]
                target = step.get("uses")
                local_uses = isinstance(target, str) and target.startswith("./")
                if "env" in step and ("run" in step or local_uses):
                    if not isinstance(step["env"], dict):
                        raise DeliveryError("unsupported computed step environment affecting script resolution")
                    for key, setting in step["env"].items():
                        if str(key).upper() in RESOLUTION:
                            raise DeliveryError("unsupported step environment affecting script resolution")
                        if str(key).upper() == "PATH":
                            check_path(str(setting),
                                       message="unsupported step PATH environment affecting script resolution")
                if "uses" in step:
                    if not isinstance(target, str):
                        raise DeliveryError("invalid action target")
                    if local_uses:
                        directory = self.resolve(target, path=path, cwd=".", action=parent)
                        candidates = [directory + "/" + name for name in ("action.yml", "action.yaml")
                                      if directory + "/" + name in self.items]
                        if not directory.startswith(".github/actions/") or len(candidates) != 1:
                            raise DeliveryError("missing/ambiguous local action: " + clean(target))
                        self.add(candidates[0], "yaml", action=directory)
                    elif not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-fA-F]{40}", target):
                        raise DeliveryError("unresolved or unpinned action target: " + clean(target))
                elif "run" in step:
                    command, shell = step["run"], step.get("shell")
                    if not isinstance(command, str) or not isinstance(shell, str) or not shell.split():
                        raise DeliveryError("action run requires literal command and shell")
                    cwd = "."
                    if "working-directory" in step:
                        cwd = self.resolve(step["working-directory"], path=path, cwd=".", action=parent, allow_root=True)
                        cwds.append(cwd)
                    run = step.locations.get("run", line)
                    interpreter = shell.split()[0]
                    if interpreter in {"python", "python3"}:
                        self.python(path, command, cwd, parent, roots=(cwd,), offset=run - 1)
                    elif interpreter in {"bash", "sh", "pwsh", "powershell"}:
                        if shell == "bash":
                            command = self.native_python_command(command, path, cwd, steps, index)
                        self.commands(path, command, cwd, parent, offset=run - 1,
                                      powershell=interpreter in {"pwsh", "powershell"}, bash_syntax=interpreter == "bash")
                    else:
                        raise DeliveryError("unsupported action shell: " + clean(shell))
                else:
                    raise DeliveryError("action step has no run/uses")
            except (RecursionError, TypeError, ValueError) as error:
                self.error(path, line, "invalid action/discovery: " + clean(error))
        bases = self.bases(path, parent, cwds)
        for candidate_cwd in dict.fromkeys(cwds):
            self.include(literals, path, candidate_cwd, parent, bases)
            self.include_modules([(number, module) for number, item in literals
                                  for module in self.references([item], path, number)], path, candidate_cwd, parent, bases)

    @staticmethod
    def literal_bash_array(physical, start):
        """Return the end of a plain literal array assignment, if present."""
        opening = BASH_LITERAL_ARRAY_START.match(physical[start])
        if not opening or opening["name"] in {"auto_resume", "histchars"}:
            return None
        size = opening.end()
        for index in range(start, min(start + 128, len(physical))):
            line = physical[index][opening.end():] if index == start else physical[index]
            size += len(line) + 1
            if size > MAX_LITERAL:
                return None
            item = BASH_LITERAL_ARRAY_LINE.fullmatch(line)
            if not item:
                return None
            if item["close"]:
                return index + 1
        return None

    def logical(self, text, offset, powershell, path):
        """Yield logical commands and data, including closed literal forms.

        Lines split only on LF with a trailing CR dropped. The continuation
        character is a backslash in shell and a backtick in PowerShell, and a
        logical line keeps its first physical line number. Heredoc and
        PowerShell here-string bodies are data lines, never commands.
        """
        physical = [line.removesuffix("\r") for line in text.split("\n")]
        continuation = "`" if powershell else "\\"
        bash_literal_arrays = not powershell and "\r" not in text
        index = 0
        while index < len(physical):
            number, line, raw_line, data = index + 1 + offset, physical[index], physical[index], []
            literal_heredoc_closed = False
            if bash_literal_arrays:
                end = self.literal_bash_array(physical, index)
                if end is not None:
                    joined = "\n".join(physical[index:end])
                    yield number, joined, data, False, True, False, joined
                    index = end
                    continue
                assign_m = PYTHON_HEREDOC_ASSIGN.fullmatch(physical[index])
                if assign_m and assign_m["var"].upper() not in RESOLUTION | {"PATH"}:
                    delim, oq = assign_m["delim"], assign_m["oq"]
                    j = index + 1
                    body_rows = []
                    while j < len(physical) and physical[j] != delim:
                        body_rows.append((j + 1 + offset, physical[j], False))
                        j += 1
                    if j + 1 < len(physical) and physical[j + 1].strip() == ")" + oq:
                        yield number, physical[index], body_rows, True, False, True, physical[index]
                        index = j + 2
                        continue
            index += 1
            first_body_index = index
            while (line.endswith(continuation) and (len(line) - len(line.rstrip(continuation))) % 2
                   and index < len(physical)):
                nxt = physical[index]
                line = line[:-1] + " " + nxt
                raw_line = raw_line[:-1] + nxt
                index += 1
            if (bash_literal_arrays and index < len(physical)
                    and re.match(r"^[ \t]*(?:(?:if|elif|then|do|else|while|until|!)[ \t]+)*\[\[[ \t]", raw_line)):
                joined_count = 0
                while (index < len(physical) and joined_count < 16
                       and not re.search(r"[ \t]\]\](?:[ \t;&|]|$)", raw_line)
                       and raw_line.rstrip(" \t").endswith(("&&", "||"))):
                    nxt = physical[index]
                    line = line + " " + nxt
                    raw_line = raw_line + " " + nxt
                    index += 1
                    joined_count += 1
            if powershell:
                opener = re.search(r"@([\"'])\s*$", line)
                if opener:
                    line = line[:opener.start()] + "@HERESTRING"
                    while index < len(physical):
                        body, index = physical[index], index + 1
                        if body.startswith(opener[1] + "@"):
                            line += " " + body[2:]
                            break
                        data.append((index + offset, body, opener[1] == '"'))
            else:
                single_line_opener = index == first_body_index
                cut, structure, _ = lexical(line, powershell)
                for match in re.finditer(r"<<(-?)[ \t]*", line[:cut]):
                    start = match.start()
                    if (structure[start:start + 2] != "<<" or line[start + 2:start + 3] == "<"
                            or line[start - 1:start] == "<"):
                        continue
                    try:
                        delimiter, expands = heredoc_word(line[:cut], match.end())
                    except DeliveryError as error:
                        self.error(path, number, "local-script discovery: " + clean(error))
                        break
                    while index < len(physical):
                        body_number, body, index = index + 1 + offset, physical[index], index + 1
                        # Expanding heredocs remove backslash-newline before
                        # delimiter recognition and substitution expansion.
                        while (expands and body.endswith("\\") and (len(body) - len(body.rstrip("\\"))) % 2
                               and index < len(physical)):
                            body, index = body[:-1] + physical[index], index + 1
                        if (body.lstrip("\t") if match[1] else body) == delimiter:
                            literal_heredoc_closed = single_line_opener and not expands
                            break
                        data.append((body_number, body, expands))
            yield number, line, data, literal_heredoc_closed, False, False, raw_line

    def source_relative_launcher(self, path, text, cwd, action):
        """Follow a standalone Bash launcher that derives its child from BASH_SOURCE."""
        if not text.startswith("#!/usr/bin/env bash\n"):
            return False
        lines = [(number, line.strip(" \t")) for number, line in enumerate(text.split("\n"), 1)
                 if line.strip(" \t") and not line.lstrip(" \t").startswith("#")]
        if not lines or lines[0][1] != "set -euo pipefail":
            return False
        body = "\n".join(line for _, line in lines[1:])
        timed = re.fullmatch(
            r'cd -- "\$\(dirname -- "\$\{BASH_SOURCE\[0\]\}"\)(?P<parents>(?:/\.\.)+)"'
            r'\n(?P<command>exec timeout --signal=TERM --kill-after=30s [0-9]+ python3 '
            r'(?P<child>[A-Za-z0-9_./-]+\.py) [A-Za-z0-9_-]+)', body)
        if timed:
            source = self.source_root(path) or "."
            parent = PurePosixPath(path).parent
            number, target_cwd = lines[-1][0], cwd
            try:
                for _ in range(timed["parents"].count("/")):
                    if str(parent) == source:
                        raise DeliveryError("source-relative launcher escapes its source root")
                    parent = parent.parent
                target_cwd = str(parent)
                target = self.resolve(str(parent / safe_path(timed["child"])), path=path, cwd=".", action=None)
                self.language(target, "python")
                self.add(target, "python", cwd=target_cwd, action=action)
            except DeliveryError as error:
                self.error(path, number, "local-script discovery: " + clean(error))
            self.include([(number, timed["command"])], path, target_cwd, action,
                         self.bases(path, action, [cwd, target_cwd]))
            return True
        root = re.fullmatch(
            r'(?P<anchor>root|ROOT)="\$\(cd "\$\(dirname "\$\{BASH_SOURCE\[0\]\}"\)/\.\." && pwd\)"'
            r'\nexec python3 "\$(?P=anchor)/(?P<child>[A-Za-z0-9_./-]+\.py)"'
            r'(?: --works-root "\$(?P=anchor)")?(?: "\$@")?', body)
        sibling = re.fullmatch(
            r'script="\$\{BASH_SOURCE\[0\]\}"\nif \[\[ "\$script" != \*/\* \]\]; then'
            r'\nscript="\./\$script"\nfi\nexec python3 -- "\$\{script%/\*\}/(?P<child>[A-Za-z0-9_.-]+\.py)"'
            r'(?: --works-root "\$\{script%/\*\}/\.\.")?(?: "\$@")?', body)
        basename = re.fullmatch(
            r'script="\$\{BASH_SOURCE\[0\]\}"\nif \[\[ "\$script" == \*/\* \]\]; then'
            r'\nexec python3 -- "\$\{script%/\*\}/(?P<child>[A-Za-z0-9_.-]+\.py)"\nfi'
            r'\nexec python3 \./(?P=child)', body)
        match = root or sibling or basename
        if match is None:
            return False
        try:
            child = safe_path(match["child"])
            parent = PurePosixPath(path).parent
            if root:
                if str(parent) == "." or str(parent) in self.pins:
                    raise DeliveryError("source-relative launcher escapes its source root")
                parent = parent.parent
            target = self.resolve(str(parent / child), path=path, cwd=".", action=None)
            self.language(target, "python")
            self.add(target, "python", cwd=cwd, action=action)
        except DeliveryError as error:
            self.error(path, lines[-1][0], "local-script discovery: " + clean(error))
        return True

    def validate_bash_substitutions(self, raw_text, path, cwd, action, number, bash_ctx, *, standalone):
        """Validate bounded safe Bash $((...)), $(...) and <(...) spans in a line.

        Returns (cleaned_text, numeric_placeholders) or raises DeliveryError.
        """
        extracted = extract_bash_substitutions(raw_text)
        if extracted is None:
            raise DeliveryError("unsupported shell command substitution")
        cleaned, spans = extracted
        if not spans:
            return cleaned, frozenset()
        if environment_names(raw_text) or path_names(raw_text):
            raise DeliveryError("unsupported shell command substitution")
        # Inspect outer structure with safe array assignments stripped to classify each span's site.
        c_cut, c_struct, c_sub = lexical(cleaned, False)
        if c_sub:
            raise DeliveryError("unsupported shell command substitution")
        c_stripped, c_struct_stripped = strip_safe_bash_array_assigns(cleaned[:c_cut], c_struct)
        numeric_vars = bash_ctx["numeric_vars"] if bash_ctx else frozenset()
        local_data_funcs = bash_ctx["local_data_funcs"] if bash_ctx else frozenset()
        source_dirs = bash_ctx["source_dirs"] if bash_ctx else {}
        static_paths = bash_ctx["static_paths"] if bash_ctx else {}

        # Determine whether the entire line is a pure non-resolution assignment (including export/local/readonly).
        outer_segs_raw = None
        if not ("(" in c_struct_stripped or ")" in c_struct_stripped
                or re.search(r"(?:^|[;&|])\s*\{|(?:^|[;&|])\s*function\b", c_struct_stripped)):
            try:
                outer_segs_raw = list(bash_segments(c_stripped, c_struct_stripped, string_tests=True,
                                                    numeric_vars=numeric_vars,
                                                    numeric_placeholders={p for _, p, *_ in spans}))
            except ValueError:
                outer_segs_raw = None

        # Determine which placeholders sit inside [[ ... ]], command position, or assignment context.
        test_placeholders = set()
        for m in BASH_STRING_TEST.finditer(cleaned[:c_cut]):
            for _, ph, *_ in spans:
                if ph in m[0]:
                    test_placeholders.add(ph)

        assign_placeholders = set()
        if outer_segs_raw is not None:
            for seg in outer_segs_raw:
                seg_words, _ = redirections(seg)
                idx = 0
                while idx < len(seg_words) and seg_words[idx] in KEYWORDS:
                    idx += 1
                rest = seg_words[idx:]
                if not rest:
                    continue
                if rest[0] in {"export", "local", "readonly"}:
                    for w in rest[1:]:
                        if w.startswith("-"):
                            continue
                        vname, eq, _ = w.partition("=")
                        if eq and vname.removesuffix("+").upper() in RESOLUTION | {"PATH"}:
                            for _, ph, *_ in spans:
                                if ph in w:
                                    raise DeliveryError("unsupported environment assignment affecting script resolution")
                        elif eq:
                            for _, ph, *_ in spans:
                                if ph in w:
                                    assign_placeholders.add(ph)
                    continue
                j = 0
                while j < len(rest) and assignment(rest[j]):
                    vname = rest[j].split("=", 1)[0].removesuffix("+")
                    if vname.upper() in RESOLUTION | {"PATH"}:
                        for _, ph, *_ in spans:
                            if ph in rest[j]:
                                raise DeliveryError("unsupported environment assignment affecting script resolution")
                    else:
                        for _, ph, *_ in spans:
                            if ph in rest[j]:
                                assign_placeholders.add(ph)
                    j += 1
                cmd_words = rest[j:]
                if not cmd_words:
                    continue
                cmd_head = cmd_words[0]
                for _, ph, *_ in spans:
                    if ph in cmd_head:
                        raise DeliveryError("unsupported shell command substitution")
                outer_cmd = cmd_head.lower()
                allowed_outer = (outer_cmd in SHELL_SAFE_DATA_UTILITIES or outer_cmd in {"for", "read"}
                                 or cmd_head in local_data_funcs)
                if not allowed_outer:
                    for w in cmd_words[1:]:
                        for kind, ph, *_ in spans:
                            if ph in w:
                                raise DeliveryError(
                                    "unsupported shell compound/subshell execution"
                                    if kind == "procsub" else "unsupported shell command substitution")
        else:
            # Check if any placeholder sits in an array append like arr+=("$(...)").
            for _, ph, *_ in spans:
                if re.search(rf"(?:^|[;&| \t])(?:local[ \t]+)?[A-Za-z_]\w*\+?=\([^()]*{re.escape(ph)}[^()]*\)", cleaned[:c_cut]):
                    assign_placeholders.add(ph)

        numeric_placeholders = set()
        for kind, ph, inner, _, _, _ in spans:
            if kind == "arith":
                if not re.fullmatch(r"[ \tA-Za-z0-9_+\-*/%()]+", inner):
                    raise DeliveryError("unsupported shell command substitution")
                idents = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", inner)
                if not all(ident in numeric_vars for ident in idents):
                    raise DeliveryError("unsupported shell command substitution")
                numeric_placeholders.add(ph)
                continue
            if kind == "procsub":
                if ph in test_placeholders:
                    raise DeliveryError("unsupported shell compound/subshell execution")
                self._validate_bash_pure_pipeline(inner, path, cwd, action, number, bash_ctx,
                                                  allow_local_funcs=True, allow_assignment_only=False,
                                                  standalone=False, procsub=True)
                continue
            # kind == "sub"
            in_assign = ph in assign_placeholders and ph not in test_placeholders
            is_numeric = self._validate_bash_pure_pipeline(
                inner, path, cwd, action, number, bash_ctx,
                allow_local_funcs=False, allow_assignment_only=in_assign,
                standalone=standalone and in_assign, procsub=False)
            if is_numeric:
                numeric_placeholders.add(ph)
        return cleaned, frozenset(numeric_placeholders)

    def _validate_bash_pure_pipeline(self, inner, path, cwd, action, number, bash_ctx, *,
                                     allow_local_funcs, allow_assignment_only, standalone, procsub):
        """Validate the body of a bounded safe $(...) or <(...) substitution.

        Returns True when the pipeline's output is proved strictly numeric.
        """
        err_msg = "unsupported shell compound/subshell execution" if procsub else "unsupported shell command substitution"
        stripped = inner.strip()
        if not stripped:
            raise DeliveryError(err_msg)
        icut, istruct, isub = lexical(stripped, False)
        if isub or "(" in istruct or ")" in istruct or "{" in istruct or "}" in istruct or ";" in istruct:
            raise DeliveryError(err_msg)
        if environment_names(stripped) or path_names(stripped):
            raise DeliveryError(err_msg)
        source_dirs = bash_ctx["source_dirs"] if bash_ctx else {}
        static_paths = bash_ctx["static_paths"] if bash_ctx else {}
        local_data_funcs = bash_ctx["local_data_funcs"] if bash_ctx else frozenset()
        numeric_vars = bash_ctx["numeric_vars"] if bash_ctx else frozenset()

        # Assignment-only canonicalization: `cd "$dir" && pwd` (never BASH_SOURCE, never nested $(...)).
        if allow_assignment_only and "BASH_SOURCE" not in stripped:
            cm = re.fullmatch(r'cd(?:[ \t]+--)?[ \t]+("[^"$`\\]*"|\$[A-Za-z_]\w*|\$\{[A-Za-z_]\w*\}|"[^"`\\]*")[ \t]+&&[ \t]+pwd', stripped)
            if cm and simple_param_only(cm[1].strip('"')):
                return False

        # Split on unquoted pipeline/list operators using istruct so escaped
        # find parens `\(` `\)` stay attached to their command instead of splitting.
        segs = []
        pos = 0
        body_text = stripped[:icut]
        while pos < len(body_text):
            m_test = BASH_STRING_TEST.match(body_text, pos)
            if m_test and BASH_TEST_END.match(body_text, m_test.end()) and bash_test_valid(m_test[0], numeric_vars):
                try:
                    segs.append(shlex.split(m_test[0]))
                except ValueError:
                    raise DeliveryError(err_msg) from None
                pos = m_test.end()
                sep = BASH_LIST_OPERATORS.search(istruct, pos)
                if sep is None:
                    break
                pos = sep.end()
                continue
            sep = BASH_LIST_OPERATORS.search(istruct, pos)
            chunk = body_text[pos:sep.start()] if sep else body_text[pos:]
            if chunk.strip():
                try:
                    segs.append(shlex.split(chunk))
                except ValueError:
                    raise DeliveryError(err_msg) from None
            if sep is None:
                break
            pos = sep.end()
        if not segs:
            raise DeliveryError(err_msg)

        # Standalone `.sh` assignment calling a tracked python3/node script: single command only.
        if standalone and len(segs) == 1:
            words, _ = redirections(segs[0])
            if words and not assignment(words[0]):
                cmd0 = PurePosixPath(words[0]).name.lower().removesuffix(".exe")
                args0 = words[1:]
                if cmd0 in {"node", "nodejs"} and args0 and not args0[0].startswith("-") and all(simple_param_only(a) for a in args0):
                    resolved_arg = resolve_bash_path_vars(args0[0], source_dirs, static_paths)
                    if resolved_arg is not None:
                        target = self.resolve(resolved_arg, path=path, cwd=cwd, action=action)
                        fmt = FORMATS.get(PurePosixPath(target).suffix.lower())
                        if fmt in {"javascript", "typescript"} and self.regular(target):
                            self.add(target, fmt, cwd, action)
                            return False
                if re.fullmatch(r"python(?:3(?:\.\d+)?)?", cmd0) and args0 and not args0[0].startswith("-") and all(simple_param_only(a) for a in args0):
                    resolved_arg = resolve_bash_path_vars(args0[0], source_dirs, static_paths)
                    if resolved_arg is not None:
                        target = self.resolve(resolved_arg, path=path, cwd=cwd, action=action)
                        if self.regular(target):
                            self.language(target, "python")
                            self.add(target, "python", cwd=cwd, action=action)
                            return False

        last_numeric = False
        for seg in segs:
            words, _ = redirections(seg)
            while words and words[0] in KEYWORDS:
                words = words[1:]
            if not words or assignment(words[0]):
                raise DeliveryError(err_msg)
            cmd, args = words[0], words[1:]
            if "$" in cmd or "`" in cmd:
                raise DeliveryError(err_msg)
            lower = cmd.lower()
            last_numeric = False
            if cmd == "[[":
                if not bash_test_valid(" ".join(words), numeric_vars):
                    raise DeliveryError(err_msg)
                continue
            if lower in SHELL_SUBSHELL_PURE_UTILITIES:
                if lower == "printf" and any(a.startswith("-v") for a in args):
                    raise DeliveryError(err_msg)
                if not all(simple_param_only(a) for a in args):
                    raise DeliveryError(err_msg)
                if lower == "nproc" and not args:
                    last_numeric = True
                elif lower == "jq" and (args == ["length"] or (len(args) == 2 and args[0] == "length" and not args[1].startswith("-"))):
                    last_numeric = True
                elif lower == "wc" and args == ["-l"]:
                    last_numeric = True
                continue
            if allow_local_funcs and cmd in local_data_funcs and all(simple_param_only(a) for a in args):
                continue
            if lower == "command" and len(args) == 2 and args[0] in {"-v", "-V"} and simple_param_only(args[1]):
                continue
            if lower == "grep" and safe_bash_grep(args):
                continue
            if lower == "sed" and safe_bash_sed(args):
                continue
            if lower == "awk" and safe_bash_awk(args, stripped):
                continue
            if lower == "find" and safe_bash_find_readonly(args):
                continue
            if lower == "sort" and safe_bash_sort(args):
                continue
            if lower == "ps" and safe_bash_ps(args):
                continue
            if lower == "curl" and safe_bash_curl(args):
                continue
            if lower == "git" and safe_bash_git(args):
                self.git_sites.append((path, number, False))
                err = self.git_error()
                if err:
                    raise DeliveryError(err)
                continue
            if lower == "docker" and safe_bash_docker(args):
                self.docker_sites.append((path, number, False))
                err = self.docker_error()
                if err:
                    raise DeliveryError(err)
                continue
            if lower == "aspire" and safe_bash_aspire(args):
                self.aspire_sites.append((path, number, False))
                err = self.aspire_error()
                if err:
                    raise DeliveryError(err)
                continue
            if lower == "dapr" and args == ["--version"]:
                self.dapr_sites.append((path, number, False))
                err = self.dapr_error()
                if err:
                    raise DeliveryError(err)
                continue
            if lower in {"node", "nodejs"} and args in (["--version"], ["-v"]):
                continue
            if lower == "dotnet":
                if args == ["--version"]:
                    err = self.dotnet_selection_error(directory=False)
                    if err:
                        raise DeliveryError(err)
                    continue
                if allow_assignment_only and args and args[0] in DOTNET_BUILD_OPERATIONS and all(simple_param_only(a) for a in args):
                    self.dotnet_directory_sites.append((path, number, False))
                    err = self.dotnet_selection_error()
                    if err:
                        raise DeliveryError(err)
                    continue
            raise DeliveryError(err_msg)
        return last_numeric

    def commands(self, path, text, cwd, action, *, offset=0, powershell=False, sourced=False, unset=frozenset(),
                 bash_syntax=False, inherited_funcs=frozenset()):
        # Recognized calls carry the literal working directory. Literal words
        # naming tracked scripts are included afterwards from every base.
        # unset applies to the first simple command only: the argv a Python
        # process call starts with a proved environment.
        physical_lines = text.split("\n")
        text = text.removeprefix("\ufeff")
        # Replace spaced Actions expressions before shell tokenization.
        text = re.sub(r"\$\{\{\s*github\.(workspace|action_path)\s*\}\}",
                      lambda m: "$GITHUB_WORKSPACE" if m[1] == "workspace" else "$GITHUB_ACTION_PATH", text)
        if powershell:
            self.powershell(path, text, cwd, action, offset=offset, sourced=sourced)
            return
        string_tests = bash_syntax and "\r" not in text and text.count("\n") + 1 == len(physical_lines)
        prologue, first, guard_lines = None, None, range(0)
        standalone_bash = bash_syntax and not sourced and not offset and "\r" not in text and self.files.get(path, {}).get("text") == text
        bash_info = None
        if not sourced and not offset and self.files.get(path, {}).get("text") == text:
            if self.source_relative_launcher(path, text, cwd, action):
                return
            prologue = SOURCE_RELATIVE_PROLOGUE.match(text)
            if prologue and prologue["root"] != prologue["scratch"]:
                first = text.count("\n", 0, prologue.start("assignment")) + 1
                if prologue["guard"]:
                    guard_start = text.count("\n", 0, prologue.start("guard")) + 1
                    guard_lines = range(guard_start, guard_start + prologue["guard"].count("\n"))
            if standalone_bash:
                bash_info = analyze_bash_script([ln.removesuffix("\r") for ln in physical_lines],
                                                path, self.source_root(path) or ".")
        elif inherited_funcs:
            bash_info = {
                "source_dirs": {}, "source_dir_lines": set(), "static_paths": {}, "digit_vars": {},
                "numeric_vars": set(), "func_headers": set(), "func_footers": set(),
                "func_body_lines": set(), "local_data_funcs": set(inherited_funcs),
                "local_forward_funcs": {}, "brace_open_lines": set(), "brace_close_lines": set(),
                "numeric_funcs": set(),
            }
        # The shell treats CR as part of the delimiter. Do not use the
        # normalized logical lines to prove the boundary in mixed input.
        literal_heredoc = "\r" not in text
        cwds, literals, modules = [cwd], [], []
        source_directory_set = False
        case_depth = 0
        forward_body_lines = {ln for _, ln in bash_info["local_forward_funcs"].values()} if bash_info else set()
        for number, line, data, literal_heredoc_closed, literal_array, heredoc_assign, raw_line in self.logical(text, offset, powershell, path):
            for body_number, body, expands in data:
                words = shell_words(body, powershell)
                literals.extend((body_number, word) for word in words)
                modules.extend((body_number, module) for module in self.references(words, path, body_number))
                if expands and re.search(r"\$\(|`", body):
                    self.error(path, body_number, "local-script discovery: unsupported expanding heredoc execution")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            cut, structure, substitution = lexical(line, powershell)
            words = shell_words(line[:cut], powershell)
            literals.extend((number, word) for word in words)
            modules.extend((number, module) for module in self.references(words, path, number))
            try:
                if literal_array or number in guard_lines:
                    continue
                if first == number and line == prologue["assignment"]:
                    # The contiguous prologue assigns the fixed source-relative
                    # directory before a prior cd can change what a relative
                    # BASH_SOURCE means. It allocates scratch and installs cleanup.
                    source_directory_set = True
                    continue
                if source_directory_set and number in (first + 1, first + 2):
                    continue
                if (source_directory_set and number == first + 3
                        and line == prologue[0].rsplit("\n", 1)[1]):
                    parent = PurePosixPath(path).parent
                    source = self.source_root(path) or "."
                    for _ in range(prologue["parents"].count("/")):
                        if str(parent) == source:
                            raise DeliveryError("source-relative launcher escapes its source root")
                        parent = parent.parent
                    cwd = self.segment(["cd", "$GITHUB_WORKSPACE/" + str(parent)],
                                       path, cwd, action, cwds, number, False, False)
                    continue
                if heredoc_assign and literal_heredoc and literal_heredoc_closed:
                    body = "\n".join(word for _, word, _ in data)
                    if len(body) > MAX_LITERAL:
                        raise DeliveryError("execution literal coverage limit exceeded")
                    body_offset = data[0][0] - 1 if data else number
                    for candidate in dict.fromkeys(cwds):
                        self.python(path, body, candidate, action, roots=(candidate,), offset=body_offset)
                    continue
                if literal_heredoc and literal_heredoc_closed and PYTHON_HEREDOC.fullmatch(line[:cut]):
                    # Every candidate cwd can also be a Python import root.
                    body = "\n".join(word for _, word, _ in data)
                    if len(body) > MAX_LITERAL:
                        raise DeliveryError("execution literal coverage limit exceeded")
                    body_offset = data[0][0] - 1 if data else number
                    for candidate in dict.fromkeys(cwds):
                        self.python(path, body, candidate, action, roots=(candidate,), offset=body_offset)
                    continue
                if bash_info is not None:
                    if (number in bash_info["source_dir_lines"] or number in bash_info["func_headers"]
                            or number in bash_info["func_footers"] or number in bash_info["brace_close_lines"]):
                        continue
                    if number in forward_body_lines:
                        # Structurally verify the timeout forwarding wrapper line (`timeout ... "$@"`)
                        active_digits = {v for v, ln in bash_info["digit_vars"].items() if ln < number}
                        raw_cut, raw_struct, raw_sub = lexical(raw_line, False)
                        if not raw_sub and "(" not in raw_struct and ")" not in raw_struct:
                            f_segs = list(bash_segments(raw_line[:raw_cut], raw_struct, string_tests=False))
                            if f_segs:
                                f_words, _ = redirections(f_segs[0])
                                while f_words and f_words[0] in KEYWORDS:
                                    f_words = f_words[1:]
                                if (f_words and f_words[0] == "timeout"
                                        and self.timeout_command(f_words[1:], digit_vars=active_digits) == ["$@"]):
                                    continue

                # Continuation joining uses line for normal tokenization, while
                # BASH_STRING_TEST requires exact Bash continuation removal (raw_line)
                # so `!\\\n[[` does not gain a synthetic word boundary.
                work_line = raw_line if (bash_syntax and re.match(r"^[ \t]*(?:(?:if|elif|then|do|else|while|until|!)[ \t]+)*\[\[[ \t]", raw_line)) else line
                w_cut, w_struct, w_sub = lexical(work_line, powershell)
                work_text = work_line[:w_cut]

                # Handle bounded safe Bash `case <simple> in` / `literal_pat) ... ;;` / `esac`.
                if bash_syntax:
                    if re.fullmatch(r"[ \t]*case[ \t]+(?:\"[^\"]*\"|[^\s;&|()$<>`]+)[ \t]+in[ \t]*", work_text):
                        cm = re.fullmatch(r"[ \t]*case[ \t]+(.+?)[ \t]+in[ \t]*", work_text)
                        if cm and simple_param_only(cm[1].strip('"')):
                            case_depth += 1
                            continue
                    if case_depth > 0:
                        if re.fullmatch(r"[ \t]*esac[ \t]*", work_text):
                            case_depth -= 1
                            continue
                        if re.fullmatch(r"[ \t]*;;[ \t]*", work_text):
                            continue
                        arm_m = re.match(r"^[ \t]*[A-Za-z0-9_.*|?/-]+\)[ \t]*", work_text)
                        if arm_m:
                            work_text = work_text[arm_m.end():]
                        work_text = re.sub(r"[ \t]*;;[ \t]*$", "", work_text)
                        if not work_text.strip():
                            continue
                        w_cut, w_struct, w_sub = lexical(work_text, False)
                        work_text = work_text[:w_cut]

                # Handle proved multi-line `... || {` opener and inline `|| { echo/printf ...; exit N; }`.
                if bash_info is not None and number in bash_info["brace_open_lines"]:
                    work_text = re.sub(r"[ \t]*\|\|[ \t]*\{[ \t]*$", "", work_text)
                    w_cut, w_struct, w_sub = lexical(work_text, False)
                    work_text = work_text[:w_cut]
                if bash_syntax:
                    work_text, w_struct = strip_safe_error_brace(work_text, w_struct)
                    _, w_struct, w_sub = lexical(work_text, False)

                # Validate bounded safe Bash substitutions $((...)), $(...), <(...) before structural rejection.
                numeric_placeholders = frozenset()
                has_procsub = bash_syntax and ("<(" in w_struct or ">(" in w_struct)
                if bash_syntax and (w_sub or has_procsub):
                    work_text, numeric_placeholders = self.validate_bash_substitutions(
                        work_text, path, cwd, action, number, bash_info, standalone=standalone_bash)
                    _, w_struct, w_sub = lexical(work_text, False)

                # Strip proved safe Bash array assignments (`arr=()`, `arr+=(val)`).
                if bash_syntax:
                    work_text, w_struct = strip_safe_bash_array_assigns(work_text, w_struct)

                # Blank regex capture-group parens inside proved [[ ... ]] tests
                # before the compound/subshell structural check runs.
                active_numeric_vars = bash_info["numeric_vars"] if bash_info else frozenset()
                raw_no_synthetic_space = (raw_line == line or raw_line.lstrip(" \t").startswith(("[[", "if [[", "elif [[", "while [[", "until [[")))
                string_test = string_tests and "\r" not in work_text and raw_no_synthetic_space
                if string_test and ("(" in w_struct or ")" in w_struct):
                    struct_chars = list(w_struct)
                    pos_t = 0
                    while pos_t < len(work_text):
                        tm = BASH_STRING_TEST.match(work_text, pos_t, min(len(work_text), pos_t + MAX_LITERAL))
                        if (tm and BASH_TEST_END.match(work_text, tm.end())
                                and bash_test_valid(tm[0], active_numeric_vars, numeric_placeholders)):
                            for k in range(tm.start(), tm.end()):
                                if struct_chars[k] in "()":
                                    struct_chars[k] = " "
                            pos_t = tm.end()
                        sep_t = BASH_LIST_OPERATORS.search(w_struct, pos_t)
                        if sep_t is None:
                            break
                        pos_t = sep_t.end()
                    w_struct = "".join(struct_chars)

                # Reject execution syntax outside literal quotes before shlex
                # can discard its structure and certify the wrong scope.
                if w_sub:
                    raise DeliveryError("unsupported shell command substitution")
                if ("(" in w_struct or ")" in w_struct
                        or re.search(r"(?:^|[;&|])\s*\{|(?:^|[;&|])\s*function\b", w_struct)):
                    raise DeliveryError("unsupported shell compound/subshell execution")

                # Continuation joining can create a word boundary Bash never saw.
                segments = list(bash_segments(work_text, w_struct, string_tests=string_test,
                                              numeric_vars=active_numeric_vars,
                                              numeric_placeholders=numeric_placeholders))
                self.environment(segments, work_text, powershell)
                bash_ctx = None
                if bash_info is not None:
                    bash_ctx = {
                        "source_dirs": bash_info["source_dirs"],
                        "static_paths": bash_info["static_paths"],
                        "active_digit_vars": {v for v, ln in bash_info["digit_vars"].items() if ln < number},
                        "numeric_vars": bash_info["numeric_vars"],
                        "numeric_placeholders": numeric_placeholders,
                        "local_data_funcs": bash_info["local_data_funcs"],
                        "local_forward_funcs": bash_info["local_forward_funcs"],
                        "in_function": number in bash_info["func_body_lines"],
                        "raw_line": work_text,
                    }
                elif bash_syntax:
                    bash_ctx = {
                        "source_dirs": {}, "static_paths": {}, "active_digit_vars": set(),
                        "numeric_vars": frozenset(), "numeric_placeholders": numeric_placeholders,
                        "local_data_funcs": frozenset(), "local_forward_funcs": {},
                        "in_function": False, "raw_line": work_text,
                    }
                for words in segments:
                    # Resolve `cd "$var"` against proved BASH_SOURCE directory bindings.
                    if (bash_ctx and bash_ctx["source_dirs"] and not sourced and not bash_ctx["in_function"]
                            and len(words) in (2, 3) and words[0] == "cd"
                            and (len(words) == 2 or words[1] == "--")):
                        cd_arg = words[-1]
                        vm = re.fullmatch(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?", cd_arg)
                        if vm and vm[1] in bash_ctx["source_dirs"]:
                            resolved_dir = bash_ctx["source_dirs"][vm[1]]
                            if resolved_dir is None:
                                raise DeliveryError("source-relative launcher escapes its source root")
                            cwd = self.segment(["cd", "$GITHUB_WORKSPACE/" + resolved_dir],
                                               path, cwd, action, cwds, number, False, False)
                            unset = frozenset()
                            continue
                    cwd = self.segment(words, path, cwd, action, cwds, number, powershell, sourced, unset,
                                       bash_syntax=bash_syntax, bash_ctx=bash_ctx)
                    unset = frozenset()
            except (ValueError, RecursionError) as error:
                self.error(path, number, "local-script discovery: " + clean(error))
        for candidate_cwd in dict.fromkeys(cwds):
            self.include(literals, path, candidate_cwd, action, self.bases(path, action, cwds))
            self.include_modules(modules, path, candidate_cwd, action, self.bases(path, action, cwds))

    def powershell(self, path, text, cwd, action, *, offset, sourced):
        """Traverse AST commands inside all branches, functions and expressions.

        Declarations, assignments and data expressions are not command words.
        Literal fallback remains independent of invocation recognition.
        """
        try:
            events = powershell_ast(text)
        except DeliveryError as error:
            self.error(path, offset + 1, "local-script discovery: " + clean(error))
            return
        local_functions = {
            event["text"].lower() for event in events
            if event["kind"] == "function" and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", event["text"])
            and event["text"].lower() not in (set(SHELLS) | set(WRAPPERS) | set(PYTHON_RUNNERS) | PS_UNSHADOWABLE_COMMANDS)
        }
        cwds, literals, modules = [cwd], [], []
        for event in events:
            number, kind = event["line"] + offset, event["kind"]
            if kind == "function":
                continue
            if kind == "literal":
                words = [event["text"], *shell_words(event["text"], True)]
                literals.extend((number, word) for word in words)
                modules.extend((number, module) for module in self.references(words, path, number))
                continue
            try:
                if kind == "error":
                    raise DeliveryError("invalid PowerShell syntax: " + event["text"])
                if kind == "unsupported":
                    raise DeliveryError(event["text"])
                if kind == "here-expansion":
                    raise DeliveryError("unsupported expanding heredoc execution")
                if kind == "member":
                    if not safe_powershell_member(event):
                        raise DeliveryError("unsupported PowerShell method invocation: " + event["text"])
                    continue
                if kind == "assignment":
                    for variable in event["variables"]:
                        if variable.lower().startswith("env:"):
                            name = variable[4:].upper()
                            if (name in RESOLUTION or (name == "PATH" and (
                                    not event["simple"] or event["operator"] not in {"Equals", "PlusEquals"}))
                                    or re.search(r"[$`*?]", name)):
                                raise DeliveryError("unsupported environment assignment affecting script resolution")
                        if (variable.lower().startswith(("function:", "alias:"))
                                or variable.split(":")[-1].upper() in {
                                    "PSDEFAULTPARAMETERVALUES", "PSMODULEAUTOLOADINGPREFERENCE", "EXECUTIONCONTEXT"}):
                            raise DeliveryError("unsupported PowerShell assignment affecting command resolution")
                    if event["targetKind"] not in {"variable", "variable-member"}:
                        raise DeliveryError("unsupported PowerShell assignment target")
                    self.environment([], event["text"], True)
                elif kind == "sequence":
                    modules.extend((number, module) for module in self.references(event["values"], path, number))
                elif kind == "module":
                    self.segment(["using", "module", event["text"]], path, cwd, action, cwds, number, True, sourced)
                elif kind == "command":
                    words = [word["value"] for word in event["words"]]
                    modules.extend((number, module) for module in self.references(words, path, number))
                    # A computed command and a script-block invocation must not
                    # become a harmless bare command after token removal.
                    first = event["words"][0]
                    if first["type"] == "ScriptBlockExpressionAst":
                        raise DeliveryError("unsupported shell compound/subshell execution")
                    if first["type"] not in {"StringConstantExpressionAst", "ExpandableStringExpressionAst"}:
                        raise DeliveryError("unresolved computed command: " + words[0])
                    if any(word["splatted"] for word in event["words"]):
                        raise DeliveryError("unresolved PowerShell argument splatting")
                    name = PurePosixPath(words[0]).name.lower().removesuffix(".exe")
                    if name in {"set-alias", "sal", "new-alias", "nal", "import-alias", "ipal", "remove-alias",
                                "new-psdrive", "ndr", "remove-psdrive", "rdr"}:
                        raise DeliveryError("unsupported PowerShell alias mutation affecting command resolution")
                    mutates_provider = (name.partition("-")[0] in {"set", "new", "remove", "clear", "copy",
                                                                  "move", "rename", "add"}
                                        or name in {"si", "ni", "sc", "ri", "cli", "clc", "ac", "cpi", "cp", "copy",
                                                    "mi", "mv", "move", "rni", "ren", "sp", "cpp", "mp", "rnp",
                                                    "rp", "clp", "sv", "rv", "clv"})
                    if (mutates_provider
                            and any(re.match(r"(?i)(?:-\w+:)?(?:alias|function):", word) for word in words[1:])):
                        raise DeliveryError("unsupported PowerShell provider mutation affecting command resolution")
                    if (mutates_provider and name not in {"set-item", "si"}
                            and any(re.match(r"(?i)(?:-\w+:)?env:", word) for word in words[1:])):
                        raise DeliveryError("unsupported environment assignment affecting script resolution")
                    if name in {"foreach-object", "%"} and not safe_powershell_foreach(event["words"]):
                        raise DeliveryError("unsupported PowerShell ForEach-Object invocation")
                    is_safe_ps = (name not in PS_UNSHADOWABLE_COMMANDS
                                  and (name in PS_SAFE_DATA_CMDLETS or name in local_functions)
                                  or name in {"foreach-object", "%"})
                    if (not is_safe_ps
                            and any(word["computed"] for word in event["words"][1:])):
                        raise DeliveryError("unresolved computed PowerShell command operand: " + name)
                    code_words = []
                    if name in {"invoke-expression", "iex", "eval"}:
                        code_words = event["words"][1:]
                    elif name in SHELLS:
                        mode, remaining = self.shell_options(words[1:], SHELLS[name] == "powershell")
                        if mode == "inline" and remaining:
                            code_words = event["words"][-len(remaining):]
                    if any(word["computed"] or word["type"] not in {"StringConstantExpressionAst", "CommandParameterAst"}
                           for word in code_words):
                        raise DeliveryError("unresolved computed command: execution text")
                    redirects = [word for value in event["redirects"] for word in shell_words(value, True)]
                    self.environment([words + redirects], event["text"], True)
                    if event["invocation"] == "Dot":
                        words = [".", *words]
                    cwd = self.segment(words + redirects, path, cwd, action, cwds, number, True, sourced,
                                       safe_ps=is_safe_ps)
            except (ValueError, RecursionError) as error:
                self.error(path, number, "local-script discovery: " + clean(error))
        for candidate_cwd in dict.fromkeys(cwds):
            self.include(literals, path, candidate_cwd, action, self.bases(path, action, cwds))
            self.include_modules(modules, path, candidate_cwd, action, self.bases(path, action, cwds))

    @staticmethod
    def environment_output(words, *, marker="GITHUB_ENV", powershell=False):
        """Understand a small literal producer, or fail the complete write.

        Only a redirection's exact target is a destination. Marker substrings
        inside emitted arguments are ordinary output, including computed data.
        No shell, printf implementation or module code is run to derive bytes.
        """
        destination = re.compile(r"\$(?:" + marker + r"|\{" + marker + r"\}|env:" + marker +
                                 r"|\{env:" + marker + r"\})\Z", re.I)
        label = "$" + marker
        output, remaining, found, index = [], [], False, 0
        while index < len(words):
            word = words[index]
            match = REDIRECTION.fullmatch(word)
            if match and match[2] in {">", ">>", ">|"}:
                target = match[3]
                if not target and index + 1 < len(words):
                    index += 1
                    target = words[index]
                if destination.fullmatch(target):
                    found = True
                elif (environment_names if marker == "GITHUB_ENV" else path_names)(target):
                    raise DeliveryError(f"unresolved {label} write: computed destination")
            else:
                remaining.append(word)
            index += 1
        if not found:
            raise DeliveryError(f"unresolved {label} write: unsupported destination or producer")
        while remaining and assignment(remaining[0]):
            remaining = remaining[1:]
        remaining, stdin = redirections(remaining)
        if not remaining or stdin:
            raise DeliveryError(f"unsupported {label} write output producer")
        name, args = tool(remaining[0]).lower(), remaining[1:]
        for word in args:
            if marker == "GITHUB_ENV" and word.startswith("PATH="):
                check_path(word[5:], message="unsupported $GITHUB_ENV PATH write affecting script resolution")
            candidate = re.sub(r"\$\{?(?:PATH|HOME)\}?", "", word) if word.startswith("PATH=") else word
            if marker == "GITHUB_PATH":
                candidate = re.sub(r"\$(?:HOME(?![A-Za-z0-9_])|\{HOME\})", "", word)
            if "$" in candidate or "`" in candidate:
                raise DeliveryError(f"unresolved {label} write: computed environment name or output")
        if name in {"echo", "write-output", "write-host"}:
            if any(word.startswith("-") or "\\" in word for word in args):
                raise DeliveryError(f"unsupported {label} formatted output")
            separator = "\n" if powershell and name in {"echo", "write-output"} else " "
            result = separator.join(args) + "\n"
            if len(result) > MAX_LITERAL:
                raise DeliveryError("environment output coverage limit exceeded")
            return result
        if name != "printf" or not args:
            raise DeliveryError(f"unsupported {label} write output producer")
        format_string, values = args[0], args[1:]
        # Reject expansion modes, octal/hex escapes, widths and other formatting
        # instead of certifying environment keys by their source spelling.
        if re.search(r"\\(?![ntr\\])|%(?![%s])", format_string):
            raise DeliveryError(f"unsupported {label} formatted output")
        format_string = re.sub(r"\\([ntr\\])", lambda match: {"n": "\n", "t": "\t", "r": "\r", "\\": "\\"}[match[1]],
                               format_string)
        substitutions = list(re.finditer(r"%[%s]", format_string))
        count = sum(match[0] == "%s" for match in substitutions)
        if values and not count:
            raise DeliveryError(f"unsupported {label} formatted output")
        while True:
            cursor = 0
            for match in substitutions:
                output.append(format_string[cursor:match.start()])
                output.append("%" if match[0] == "%%" else (values.pop(0) if values else ""))
                cursor = match.end()
            output.append(format_string[cursor:])
            if sum(map(len, output)) > MAX_LITERAL:
                raise DeliveryError("environment output coverage limit exceeded")
            if not values:
                return "".join(output)

    @staticmethod
    def environment(segments, text, powershell):
        """Unmodeled environment writes that change script or import resolution fail."""
        def named(words, test):
            # A leading env's unset options name a workflow command file
            # variable only to remove it; every other word still counts.
            start = 0
            while start < len(words) and (words[start] in KEYWORDS or re.match(r"[A-Za-z_]\w*\+?=", words[start])):
                start += 1
            prefix = None if powershell else env_unsets(words[start:])
            options = range(start + 1, start + prefix[1]) if prefix is not None else range(0)
            return any(test(word) for index, word in enumerate(words) if index not in options)
        if any(named(words, environment_names) for words in segments):
            outputs = [Discovery.environment_output(words, powershell=powershell) for words in segments
                       if named(words, environment_names)]
            keys = []
            for output in outputs:
                for part in output.split("\n"):
                    if not part:
                        continue
                    match = re.match(r"([A-Za-z_][A-Za-z0-9_]*)(\+?=|<<)(.*)", part, re.S)
                    if match:
                        keys.append((match[1], match[3]))
                    else:
                        raise DeliveryError("unresolved $GITHUB_ENV write: computed environment name or output")
            if not keys:
                raise DeliveryError("unresolved $GITHUB_ENV write: computed environment name")
            for name, value in keys:
                if name.upper() in RESOLUTION:
                    raise DeliveryError("unsupported $GITHUB_ENV write affecting script resolution")
                if name.upper() == "PATH":
                    check_path(value, message="unsupported $GITHUB_ENV PATH write affecting script resolution")
        if any(named(words, path_names) for words in segments):
            try:
                outputs = [Discovery.environment_output(words, marker="GITHUB_PATH", powershell=powershell)
                           for words in segments if named(words, path_names)]
                # AddPathFileCommand uses File.ReadAllLines, whose records
                # split on CRLF, lone CR and LF. GITHUB_ENV and source offsets
                # retain their separate LF-based parsing contracts.
                values = [value for output in outputs for value in re.split(r"\r\n|\r|\n", output) if value]
                if not values or not all(path_component(value.rstrip("/\\") or value) for value in values):
                    raise DeliveryError("unmodeled emitted path output")
            except DeliveryError as error:
                raise DeliveryError("unsupported $GITHUB_PATH change affecting script resolution: " + clean(error)) from None
        if powershell:
            for match in re.finditer(r"(?i)\$\{?env:([A-Za-z_]\w*)\}?\s*(\+?)=(?!=)(.*)", text):
                if match[1].upper() in RESOLUTION:
                    raise DeliveryError("unsupported environment assignment affecting script resolution")
                if match[1].upper() == "PATH":
                    check_path(match[3], append=bool(match[2]))
            for words in segments:
                if words and words[0].lower() in {"set-item", "si", "new-item", "ni", "set-content", "sc",
                                                  "add-content", "ac"}:
                    for word in words[1:]:
                        match = re.fullmatch(r"(?i)(?:-\w+:)?env:([A-Za-z_]\w*)", word)
                        if match and match[1].upper() in RESOLUTION | {"PATH"}:
                            raise DeliveryError("unsupported environment assignment affecting script resolution")

    @staticmethod
    def timeout_command(words, *, digit_vars=frozenset()):
        """Take a literal or digit-validated GNU timeout duration and its following command."""
        index = 0
        for word in words:
            if word == "--":
                index += 1
                break
            if not word.startswith("-"):
                break
            if not (word in {"--foreground", "--preserve-status", "--verbose"}
                    or re.fullmatch(r"--signal=[A-Z0-9]+", word)
                    or re.fullmatch(r"--kill-after=" + TIMEOUT_DURATION, word)):
                raise DeliveryError("unsupported timeout options")
            index += 1
        if index >= len(words):
            raise DeliveryError("unresolved timeout duration")
        duration = words[index]
        if not re.fullmatch(TIMEOUT_DURATION, duration):
            vm = re.fullmatch(r"\$(?:\{([A-Za-z_]\w*)\}|([A-Za-z_]\w*))[smhd]?", duration)
            if not (vm and (vm[1] or vm[2]) in digit_vars):
                raise DeliveryError("unresolved timeout duration")
        return words[index + 1:]

    def segment(self, words, path, cwd, action, cwds, number, powershell, sourced, unset=frozenset(), *, safe_ps=False,
                bash_syntax=False, bash_ctx=None):
        """Discover one simple command; return the working directory after it.

        unset holds the workflow command file variables that the caller proved
        absent from this command's starting environment.
        """
        # Outside a leading env's unset options, a word that names a workflow
        # command file, such as a redirection target, hands the file to the child.
        mentions = sum(1 for word in words if WORKFLOW_FILE_NAME.search(word))
        words, stdin = redirections(words)
        # The workflow command file variables this command's child provably starts without.
        removed = set(unset)
        prefix_assigns = []
        while words and (words[0] in KEYWORDS or assignment(words[0])):
            if words[0] not in KEYWORDS:
                # An assignment can give the command any variable again.
                removed = set()
                prefix_assigns.append(words[0])
            words = words[1:]
        if not words:
            return cwd
        bases, runner, first = self.bases(path, action, [*cwds, cwd]), None, True
        while words and (tool(words[0]) in WRAPPERS or tool(words[0]) in PYTHON_RUNNERS):
            name = tool(words[0])
            # Only a leading env's own unset options are read; any later
            # wrapper or runner can change the child's environment.
            prefix = env_unsets(words) if first and name == "env" and not powershell else None
            first = False
            words = words[1:]
            if prefix is not None:
                # A tracked env file could run in place of the standard tool.
                removed = removed | prefix[0] if self.standard_env() else set()
                mentions -= sum(1 for word in words[:prefix[1] - 1] if WORKFLOW_FILE_NAME.search(word))
                words = words[prefix[1] - 1:]
                if words and assignment(words[0]):
                    removed = set()
            else:
                removed = set()
            if name in PYTHON_RUNNERS:
                runner = name
                if words[:1] and words[0] in {"--version", "-V", "--help", "-h", "help", "version"}:
                    return cwd
                project_words = self.uv_options(words) if name == "uv" else words
                if name != "uv":
                    self.runner_location(words)
                if (project_words[:1] != ["run"] and project_words
                        and project_words[0] not in {"--version", "-V", "--help", "-h", "help", "version"}
                        and self.recipe(("pyproject.toml", "Pipfile", "hatch.toml"), bases)):
                    raise DeliveryError("unsupported project runner with tracked module build/recipes: " + name)
                if project_words[:1] == ["run"]:
                    self.project_preparation(name, words, bases)
                words = self.uv(words) if name == "uv" else self.runner(words)
                if words is None:
                    return cwd
                continue
            if name == "command" and words[:1] in (["-v"], ["-V"]):
                # A non-executing lookup probe.
                return cwd
            if name == "timeout":
                active_digits = bash_ctx["active_digit_vars"] if bash_ctx else frozenset()
                words = self.timeout_command(words, digit_vars=active_digits)
                continue
            if words and words[0].startswith("-"):
                raise DeliveryError("unsupported shell wrapper options")
            words = words[WRAPPERS[name]:]
            while words and assignment(words[0]):
                prefix_assigns.append(words[0])
                words = words[1:]
        if not words:
            raise DeliveryError("unresolved wrapped script invocation")
        cmd, args = words[0], words[1:]
        builtin = cmd.lower()
        base = PurePosixPath(cmd).name.lower().removesuffix(".exe")
        if runner and cmd.split(":")[-1] in self.recipe_names(bases):
            raise DeliveryError("unsupported task runner with tracked module recipes: " + clean(runner))
        if (builtin in {"pushd", "popd", "push-location", "pop-location", "set-location", "sl", "chdir"}
                or (powershell and builtin == "cd")):
            raise DeliveryError("unsupported shell working-directory command")
        if builtin == "start-process":
            raise DeliveryError("unsupported PowerShell process invocation")
        if builtin in {"invoke-command", "icm"}:
            raise DeliveryError("unsupported PowerShell Invoke-Command execution")
        if builtin == "read" and not powershell:
            operands, remaining = [], list(args)
            while remaining:
                value = remaining.pop(0)
                if value == "--":
                    operands += remaining
                    break
                if value.startswith("-"):
                    if re.search(r"[$`]", value):
                        raise DeliveryError("unsupported read environment mutation affecting script resolution")
                    for index, option in enumerate(value[1:], 1):
                        if option not in "adinNptu":
                            continue
                        argument = value[index + 1:] or (remaining.pop(0) if remaining else "")
                        if option == "a":
                            operands.append(argument)
                        break
                    continue
                operands.append(value)
            if any(re.search(r"[$`]", value) or value.split("[", 1)[0].upper() in RESOLUTION | {"PATH"}
                   for value in operands):
                raise DeliveryError("unsupported read environment mutation affecting script resolution")
            return cwd
        if builtin == "printf" and not powershell and args and args[0].startswith("-v"):
            destination = args[0][2:] or (args[1] if len(args) > 1 else "")
            if (not re.fullmatch(r"[A-Za-z_]\w*(?:\[-?\d+\])?", destination)
                    or destination.split("[", 1)[0].upper() in RESOLUTION | {"PATH"}):
                raise DeliveryError("unsupported printf variable write affecting script resolution")
        if builtin in {"export", "declare", "typeset", "readonly", "local"}:
            for argument in args:
                if argument == "--":
                    break
                if builtin in {"declare", "typeset", "local"} and argument.startswith("-") and "n" in argument[1:]:
                    raise DeliveryError("unsupported shell nameref declaration affecting script resolution")
            for argument in args:
                if argument.startswith(("-", "+")):
                    continue
                name, equals, value = argument.partition("=")
                if any(c in name for c in "$`"):
                    raise DeliveryError("unresolved computed environment name")
                if name.removesuffix("+").upper() in RESOLUTION:
                    raise DeliveryError("unsupported environment assignment affecting script resolution")
                if name.removesuffix("+") == "PATH" and equals:
                    check_path(value, append=name.endswith("+"))
            return cwd
        if builtin in {"eval", "invoke-expression", "iex"}:
            if args[:1] and args[0].lower() == "-command":
                args = args[1:]
            if powershell and not args:
                raise DeliveryError("unresolved computed command: missing execution text or pipeline-fed evaluation")
            # Evaluated text runs in this shell, so a directory change inside
            # it fails rather than leaving a stale caller cwd.
            self.commands(path, " ".join(args), cwd, action, offset=number - 1, powershell=powershell, sourced=True,
                          bash_syntax=bash_syntax)
            return cwd
        if builtin == "trap" and not powershell:
            if args[:1] == ["--"]:
                args = args[1:]
            if args and args[0] != "-" and not args[0].startswith("-"):
                self.commands(path, args[0], cwd, action, offset=number - 1, sourced=True, bash_syntax=bash_syntax,
                              inherited_funcs=bash_ctx["local_data_funcs"] if bash_ctx else frozenset())
            return cwd
        if builtin == "for" and not powershell:
            if (len(args) >= 2 and re.fullmatch(r"[A-Za-z_]\w*", args[0]) and args[1] == "in"
                    and args[0].upper() not in RESOLUTION | {"PATH"}
                    and all(simple_param_only(w) for w in args[2:])):
                return cwd
            raise DeliveryError("unsupported shell for-loop header")
        if builtin == "find":
            for index, argument in enumerate(args):
                if argument in {"-execdir", "-okdir"}:
                    raise DeliveryError("unsupported find -execdir working directory")
                if argument in {"-exec", "-ok"}:
                    inner = []
                    for word in args[index + 1:]:
                        if word in {"-exec", "-ok", "-execdir", "-okdir"}:
                            break
                        inner.append(word)
                    if not inner or inner[0] == "{}":
                        raise DeliveryError("unresolved computed find -exec command")
                    self.commands(path, shlex.join(inner), cwd, action, offset=number - 1)
            return cwd
        if base in RECIPES or base in TEST_RUNNERS:
            self.task_runner(base, args, bases)
            return cwd
        if base in NODE_RUNNERS:
            if base == "npm":
                self.npm(args, path, number, cwd, action)
                return cwd
            if base == "bun":
                self.other_language(args, path, cwd, action)
            if any(argument.split("=", 1)[0] in RECIPE_LOCATIONS | {"--workspace", "--workspaces", "-w"} or (
                    argument[:1] == "-" and argument[1:2] != "-" and argument[:2] in RECIPE_LOCATIONS)
                   for argument in args):
                raise DeliveryError("unsupported task runner recipe location: " + clean(base))
            remaining = list(args)
            while remaining and remaining[0].startswith("-"):
                option = remaining.pop(0)
                if option == "--":
                    break
                if option in NODE_SAFE:
                    return cwd
                if option not in NODE_FLAGS:
                    raise DeliveryError("unsupported task runner leading option: " + clean(base))
            subcommand = remaining[0] if remaining else None
            if subcommand == "audit":
                if any(not argument.startswith("-") and argument != "signatures" for argument in remaining[1:]):
                    raise DeliveryError("unsupported mutating npm audit operation")
                return cwd
            if subcommand in NODE_SAFE or (
                    subcommand is None and set(args) & NODE_SAFE):
                return cwd
            if "--ignore-scripts" in args and subcommand in {"install", "ci", "add", "remove", "uninstall"}:
                return cwd
            if self.recipe(("package.json",), bases):
                raise DeliveryError("unsupported task runner with tracked module recipes: " + clean(base))
            raise DeliveryError("unsupported JavaScript task runner execution: " + clean(base))
        if base == "cross-env":
            index = 0
            while index < len(args) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", args[index], re.S):
                key, _, value = args[index].partition("=")
                upper = key.upper()
                if ("$" in value or "`" in value or upper in RESOLUTION or upper == "PATH"
                        or upper.startswith(("NODE", "NPM_CONFIG_", "GITHUB_", "DOTNET_", "MSBUILD", "NUGET_", "PYTHON", "PS", "POWERSHELL"))):
                    raise DeliveryError("unsupported cross-env environment override: " + clean(key))
                index += 1
            if index >= len(args):
                raise DeliveryError("unresolved cross-env child command")
            return self.segment(args[index:], path, cwd, action, cwds, number, powershell, sourced, unset,
                                bash_syntax=bash_syntax)
        if base in {"node", "nodejs", "tsx", "ts-node"}:
            if args in (["--version"], ["-v"], ["--help"]):
                return cwd
            if base in {"node", "nodejs"} and (
                    args[:2] == ["--experimental-strip-types", "--test"] or args[:1] == ["--test"]):
                # Only test mode with explicit files. Positional flags, implicit
                # discovery and eval are not part of this form.
                operands = args[2:] if args[:2] == ["--experimental-strip-types", "--test"] else args[1:]
                if not operands or any(target.startswith("-") or re.search(r"[?*\[\]{}]", target) for target in operands):
                    raise DeliveryError("unsupported JavaScript interpreter options")
                for operand in operands:
                    target = self.resolve(operand, path=path, cwd=cwd, action=action)
                    fmt = FORMATS.get(PurePosixPath(target).suffix.lower())
                    if fmt not in {"javascript", "typescript"} or not self.regular(target):
                        raise DeliveryError("unsupported JavaScript interpreter target")
                    self.add(target, fmt, cwd, action)
                return cwd
            if not args or args[0].startswith("-"):
                raise DeliveryError("unsupported JavaScript interpreter options")
            node_arg = args[0]
            if not powershell and bash_ctx and "$" in node_arg:
                resolved_arg = resolve_bash_path_vars(node_arg, bash_ctx["source_dirs"], bash_ctx["static_paths"])
                if resolved_arg is not None:
                    node_arg = resolved_arg
            target = self.resolve(node_arg, path=path, cwd=cwd, action=action)
            for suffix in ("node_modules/@playwright/test/cli.js", "node_modules/playwright/cli.js"):
                if target == suffix or target.endswith("/" + suffix):
                    directory = target[:-len(suffix)].rstrip("/") or "."
                    self.npm_workspace(directory, path, number, action)
                    self.playwright(args[1:], path, number, directory, action)
                    return cwd
            fmt = FORMATS.get(PurePosixPath(target).suffix.lower())
            if fmt not in {"javascript", "typescript"}:
                raise DeliveryError("unsupported JavaScript interpreter target")
            self.add(target, fmt, cwd, action)
            return cwd
        if base == "playwright":
            self.npm_workspace(cwd, path, number, action)
            self.playwright(args, path, number, cwd, action)
            return cwd
        if cmd == "cd":
            if sourced or (bash_ctx and bash_ctx.get("in_function")):
                raise DeliveryError("sourced script changes caller working directory; coverage unsupported")
            if len(args) != 1 or args[0] == "-":
                raise DeliveryError("unresolved local working directory")
            # A preceding conditional cd may or may not have run. Extend
            # every prior candidate, and keep the before/after contexts.
            established = [self.resolve(args[0], path=path, cwd=base, action=action, allow_root=True)
                           for base in dict.fromkeys([*cwds, cwd])]
            for directory in established:
                if directory not in cwds:
                    if len(cwds) >= 4 * MAX_FILES:
                        raise DeliveryError("working-directory coverage limit exceeded")
                    cwds.append(directory)
            cwd = established[-1]
            return cwd
        fmt, target = None, None
        if re.fullmatch(r"(?:python|pypy)(?:\d+(?:\.\d+)*)?|py", base):
            fmt = "python"
            mode, value, remaining = self.python_options(args)
            if isinstance(value, str) and len(value) > MAX_LITERAL:
                raise DeliveryError("execution literal coverage limit exceeded")
            if mode == "m":
                if not self.import_module(value, path, cwd, action, roots=(cwd,), required=True, execute=True):
                    # An installed runner can still execute tracked recipes or tests.
                    name = value.split(".", 1)[0].replace("_", "-")
                    if name in PYTHON_RUNNERS:
                        self.segment([name, *remaining], path, cwd, action, cwds, number, powershell, sourced)
                    elif (value == "unittest" and remaining[:1] == ["discover"]
                          and {"-s", "--start-directory"}.intersection(remaining[1:])):
                        self.unittest_discovery(remaining, path, cwd, action,
                                                proved=removed >= WORKFLOW_FILES and not mentions)
                    elif not (value == "unittest" and self.unittest_invocation(
                            remaining, path, cwd, action, proved=removed >= WORKFLOW_FILES and not mentions)):
                        self.task_runner(name, remaining, bases)
                return cwd
            if mode == "c":
                self.python(path, value, cwd, action, roots=(cwd,), offset=number - 1)
                return cwd
            target = remaining[0] if remaining else None
            if target in {None, "-"}:
                raise DeliveryError("unsupported " + (stdin or "stdin") + "-fed interpreter; coverage unsupported")
            if not powershell and bash_ctx and isinstance(target, str) and "$" in target:
                resolved_arg = resolve_bash_path_vars(target, bash_ctx["source_dirs"], bash_ctx["static_paths"])
                if resolved_arg is not None:
                    target = resolved_arg
        elif base in SHELLS:
            fmt = SHELLS[base]
            mode, remaining = self.shell_options(args, fmt == "powershell")
            if mode == "noexec":
                if any(a.split("=", 1)[0].removesuffix("+").upper() in {"BASH_ENV", "ENV"} for a in prefix_assigns):
                    raise DeliveryError("unsupported environment assignment affecting script resolution")
                return cwd
            if mode == "inline":
                inline = " ".join(remaining) if fmt == "powershell" else (remaining[0] if remaining else None)
                if not inline:
                    raise DeliveryError("unresolved shell command")
                if inline.strip() == "-":
                    raise DeliveryError("unsupported stdin-fed interpreter; coverage unsupported")
                if len(inline) > MAX_LITERAL:
                    raise DeliveryError("execution literal coverage limit exceeded")
                self.commands(path, inline, cwd, action, offset=number - 1, powershell=fmt == "powershell",
                              bash_syntax=base == "bash")
                return cwd
            target = remaining[0] if remaining and mode != "stdin" else None
            if target in {None, "-"}:
                raise DeliveryError("unsupported " + (stdin or "stdin") + "-fed interpreter; coverage unsupported")
        elif base in {"node", "nodejs", "deno", "ruby", "perl", "php"}:
            self.other_language(args, path, cwd, action)
        elif powershell and builtin == "using":
            if len(args) >= 2 and args[0].lower() == "module" and (
                    args[1].lower().endswith(".psm1") or any(c in args[1] for c in "/\\$")):
                target, fmt = args[1], "powershell"
        elif cmd in {".", "source"}:
            # Sourcing runs the target in the current shell's language.
            target, fmt = (args[0] if args else None), ("powershell" if powershell else "bash")
        elif cmd.lower() == "import-module":
            if args and args[0].lower() == "-name":
                args = args[1:]
            if not args or args[0].startswith("-"):
                raise DeliveryError("unresolved PowerShell module parameter form")
            if args[0].lower().endswith(".psm1") or any(c in args[0] for c in "/\\$"):
                target, fmt = args[0], "powershell"
        elif FORMATS.get(PurePosixPath(cmd).suffix.lower()) in SCRIPTS:
            target = cmd
        elif cmd.startswith(("./", "../", ".\\", "..\\")) or ("/" in cmd and not cmd.startswith("/")):
            target = cmd
        elif "$" in cmd or "`" in cmd:
            raise DeliveryError("unresolved computed command: " + clean(cmd))
        elif not powershell and cmd == "dotnet":
            # Reject dangerous host/hook prefix env assignments before any dotnet call.
            for assign in prefix_assigns:
                akey = assign.split("=", 1)[0].removesuffix("+").upper()
                if (akey in RESOLUTION or akey == "PATH"
                        or akey.startswith(("COREHOST_", "CORECLR_", "COMPLUS_", "LD_", "DYLD_"))
                        or (akey.startswith("DOTNET_") and akey not in {
                            "DOTNET_LAUNCH_PROFILE", "DOTNET_ENVIRONMENT", "DOTNET_CLI_DO_NOT_USE_MSBUILD_SERVER",
                            "DOTNET_CLI_USE_MSBUILD_SERVER", "DOTNET_CLI_UI_LANGUAGE", "DOTNET_NOLOGO",
                            "DOTNET_CLI_TELEMETRY_OPTOUT"})):
                    raise DeliveryError("unsupported .NET prefix environment assignment: " + clean(akey))
            if args == ["--version"]:
                err = self.dotnet_selection_error(directory=False)
                if err:
                    raise DeliveryError(err)
            elif args and args[0] in DOTNET_BUILD_OPERATIONS:
                for word in args:
                    if not simple_param_only(word):
                        raise DeliveryError("unsupported .NET shell substitution or computed operand")
            elif (len(args) >= 6 and args[0] == "run" and args[1] == "--project"
                  and args[3:6] == ["--configuration", "Release", "--no-build"]
                  and (len(args) == 6 or args[6] == "--")
                  and all(simple_param_only(w) for w in args[7:])
                  and bash_ctx is not None):
                proj_word = resolve_bash_path_vars(args[2], bash_ctx["source_dirs"], bash_ctx["static_paths"])
                if proj_word is None:
                    raise DeliveryError("unresolved .NET run project operand")
                proj_path = self.resolve(proj_word, path=path, cwd=cwd, action=action)
                if not proj_path.endswith(".csproj") or not self.regular(proj_path):
                    raise DeliveryError("missing or unsafe .NET run project: " + clean(proj_path))
                self.dotnet_directory_sites.append((path, number, False))
                err = self.dotnet_selection_error()
                if err:
                    raise DeliveryError(err)
            elif (len(args) >= 1 and bash_ctx is not None and not args[0].startswith("-")
                  and all(simple_param_only(w) for w in args[1:])):
                dll_word = resolve_bash_path_vars(args[0], bash_ctx["source_dirs"], bash_ctx["static_paths"])
                if dll_word is not None and dll_word.endswith(".dll") and ".." not in dll_word.split("/"):
                    self.dotnet_assembly_sites.append((path, number, False))
                    err = self.dotnet_command_error(cwd=cwd)
                    if err:
                        raise DeliveryError(err)
                else:
                    for word in args:
                        expanded, _ = self.expand(word, path, action)
                        if "$" in expanded or "`" in expanded:
                            raise DeliveryError("unresolved computed operand of unknown command: " + clean(cmd))
            else:
                for word in args:
                    expanded, _ = self.expand(word, path, action)
                    if "$" in expanded or "`" in expanded:
                        raise DeliveryError("unresolved computed operand of unknown command: " + clean(cmd))
        elif not powershell and cmd == "dapr" and args == ["--version"]:
            self.dapr_sites.append((path, number, False))
            err = self.dapr_error()
            if err:
                raise DeliveryError(err)
        elif not powershell and cmd == "sed" and safe_bash_sed(args):
            pass
        elif not powershell and cmd == "awk" and safe_bash_awk(args, bash_ctx["raw_line"] if bash_ctx else ""):
            pass
        elif not powershell and cmd == "sort" and safe_bash_sort(args):
            pass
        elif not powershell and cmd == "ps" and safe_bash_ps(args):
            pass
        elif not powershell and cmd == "curl" and safe_bash_curl(args):
            pass
        elif not powershell and cmd == "git" and safe_bash_git(args):
            self.git_sites.append((path, number, False))
            err = self.git_error()
            if err:
                raise DeliveryError(err)
        elif not powershell and cmd == "docker" and safe_bash_docker(args):
            self.docker_sites.append((path, number, False))
            err = self.docker_error()
            if err:
                raise DeliveryError(err)
        elif not powershell and cmd == "aspire" and safe_bash_aspire(args):
            self.aspire_sites.append((path, number, False))
            err = self.aspire_error()
            if err:
                raise DeliveryError(err)
        elif not powershell and bash_ctx and cmd in bash_ctx["local_forward_funcs"]:
            shift_n = bash_ctx["local_forward_funcs"][cmd][0]
            forwarded = args[shift_n:]
            if not forwarded:
                raise DeliveryError("unresolved forwarded shell wrapper call: " + clean(cmd))
            return self.segment(forwarded, path, cwd, action, cwds, number, powershell, sourced,
                                bash_syntax=bash_syntax, bash_ctx=bash_ctx)
        elif not powershell and bash_ctx and cmd in bash_ctx["local_data_funcs"]:
            if not all(simple_param_only(w) for w in args):
                raise DeliveryError("unresolved computed operand of local function: " + clean(cmd))
        elif not powershell and cmd in {"mkdir", "grep"}:
            # These fixed utilities consume file/regex data. Simple parameter
            # expansion cannot make an operand a program or a shell command.
            for word in args:
                if cmd == "mkdir" and word.startswith("-") and word not in {"-p", "--parents", "-v", "--verbose", "--"}:
                    raise DeliveryError("unsupported mkdir option")
                expanded, _ = self.expand(word, path, action)
                remaining = re.sub(SIMPLE_SHELL_PARAMETER_READ, "", expanded)
                if cmd == "grep" and remaining.endswith("$") and not remaining.endswith("$$"):
                    remaining = remaining[:-1]
                if any(value in remaining for value in ("$", "`", "<(", ">(")):
                    raise DeliveryError(f"unsupported {cmd} shell substitution or computed operand")
        elif not powershell and cmd == "[[":
            # Numeric comparisons inside Bash [[ ... ]] evaluate operands in arithmetic context;
            # reject unproved numeric operands to prevent shell arithmetic injection.
            num_ops = {"-eq", "-ne", "-lt", "-le", "-gt", "-ge"}
            nvars = bash_ctx["numeric_vars"] if bash_ctx else frozenset()
            nphs = bash_ctx["numeric_placeholders"] if bash_ctx else frozenset()
            has_regex = "=~" in args
            for i, word in enumerate(args):
                if word in num_ops:
                    sides = [args[i - 1] if i > 0 else "", args[i + 1] if i + 1 < len(args) else ""]
                    for side in sides:
                        if re.fullmatch(r"-?[0-9]+", side) or side in nphs:
                            continue
                        if has_regex and re.fullmatch(r"\$\{BASH_REMATCH\[[0-9]+\]\}", side):
                            continue
                        vm = re.fullmatch(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?", side)
                        if vm and vm[1] in nvars:
                            continue
                        raise DeliveryError("unsupported Bash numeric test on unvalidated operand")
        elif not ((powershell and safe_ps) or (not powershell and builtin in SHELL_SAFE_DATA_UTILITIES)):
            # An unknown consumer cannot certify an unresolved operand as
            # nonexecuting data. Follow a visible execution tool through the
            # precise layer; otherwise fail computed operands conservatively.
            for index, word in enumerate(args):
                name = PurePosixPath(word).name.lower().removesuffix(".exe")
                if (name in SHELLS or name in WRAPPERS or name in PYTHON_RUNNERS or name in {"source", "."}
                        or re.fullmatch(r"(?:python|pypy)(?:\d+(?:\.\d+)*)?|py", name)):
                    self.segment(args[index:], path, cwd, action, cwds, number, powershell, sourced,
                                 bash_syntax=bash_syntax)
                    return cwd
            for word in args:
                expanded, _ = self.expand(word, path, action)
                if "$" in expanded or "`" in expanded:
                    raise DeliveryError("unresolved computed operand of unknown command: " + clean(cmd))
        if target is not None:
            for resolved in self.targets(target, path=path, cwd=cwd, action=action, bases=bases):
                self.language(resolved, fmt)
                is_source = cmd in {".", "source"}
                child_bash = None
                if fmt == "bash":
                    child_bash = bash_syntax if is_source else base == "bash"
                elif fmt is None and self.script_format(resolved) == "bash" and self.header(resolved) is None:
                    child_bash = bash_syntax
                self.add(resolved, fmt, cwd=cwd, action=action, sourced=is_source, bash_syntax=child_bash)
        elif cmd in {".", "source"}:
            raise DeliveryError("unresolved sourced script")
        return cwd

    def other_language(self, args, path, cwd, action):
        for argument in args:
            if PurePosixPath(argument).suffix.lower() in OTHER_LANGUAGES:
                try:
                    resolved = self.resolve(argument, path=path, cwd=cwd, action=action)
                except DeliveryError:
                    continue
                if resolved in self.items:
                    raise DeliveryError("unsupported local-script language: " + clean(resolved))

    def json(self, path):
        """Read regular committed JSON with duplicate keys rejected."""
        path = safe_path(posixpath.normpath(path))
        if not self.regular(path):
            raise DeliveryError("missing or unsafe npm/config input: " + clean(path))
        def pairs(items):
            result = {}
            for key, value in items:
                if key in result:
                    raise DeliveryError("duplicate npm/config JSON key: " + clean(path))
                result[key] = value
            return result
        return json.loads(self.blob(path), object_pairs_hook=pairs,
                          parse_constant=lambda _: (_ for _ in ()).throw(DeliveryError("non-JSON constant")))

    def npm_workspace(self, directory, path, number, action):
        """Include every tracked JS/TS source in the selected literal workspace."""
        manifest = posixpath.join(directory, "package.json")
        for parent in (PurePosixPath(directory), *PurePosixPath(directory).parents):
            config = posixpath.normpath(posixpath.join(str(parent), ".npmrc"))
            # This exact setting enforces the declared engines. It cannot change
            # the selected workspace, commands, executable, or lifecycle hooks.
            if config in self.items and (not self.regular(config) or self.blob(config) not in {
                    b"engine-strict=true", b"engine-strict=true\n", b"engine-strict=true\r\n"}):
                raise DeliveryError("unsupported tracked npm configuration affecting execution")
        package = self.json(manifest)
        lock = self.json(posixpath.join(directory, "package-lock.json"))
        if (not isinstance(package, dict) or not isinstance(lock, dict)
                or lock.get("lockfileVersion") not in (2, 3) or not isinstance(lock.get("packages"), dict)):
            raise DeliveryError("npm workspace requires a manifest and committed lock")
        self.npm_roots.add(directory)
        prefix = "" if directory == "." else directory + "/"
        for source in sorted(self.items):
            if source.startswith(prefix) and FORMATS.get(PurePosixPath(source).suffix.lower()) in {"javascript", "typescript"}:
                self.add(source, cwd=directory, action=action)
        return package

    def playwright(self, args, path, number, directory, action):
        """Validate fixed installed invocation and follow explicit config overrides."""
        if not args or args[0] not in {"test", "install", "show-report"}:
            raise DeliveryError("unsupported Playwright invocation")
        args = list(args[1:])
        index = 0
        while index < len(args):
            argument = args[index]
            key, equal, operand = argument.partition("=")
            if key in {"--grep", "-g", "--grep-invert"}:
                pattern = operand if equal else (args[index + 1] if index + 1 < len(args) else "")
                if pattern.endswith("$") and not pattern.endswith("$$"):
                    pattern = pattern[:-1]
                if any(character in pattern for character in "$`"):
                    raise DeliveryError("unresolved computed Playwright invocation")
                index += 1 if equal else 2
                continue
            if any(character in argument for character in "$`"):
                raise DeliveryError("unresolved computed Playwright invocation")
            index += 1
        while args:
            option = args.pop(0)
            key, equal, operand = option.partition("=")
            if key in {"--config", "-c", "--tsconfig", "--reporter"}:
                if not equal:
                    if not args:
                        raise DeliveryError("missing Playwright configuration operand")
                    operand = args.pop(0)
                if key == "--reporter" and not operand.startswith(".") and "/" not in operand:
                    continue
                target = self.resolve(operand, path=path, cwd=directory, action=action)
                if key == "--tsconfig":
                    self.json(target)
                else:
                    self.add(target, cwd=directory, action=action)

    def npm(self, args, path, number, cwd, action):
        """Follow literal npm --prefix/workspace run recipes without executing them."""
        ignore_scripts = "--ignore-scripts" in args
        args, directory, workspace = list(args), cwd, None
        remaining = []
        while args:
            value = args.pop(0)
            if value == "--":
                remaining.extend([value, *args])
                break
            key, equal, operand = value.partition("=")
            if key == "--ignore-scripts" and equal and operand != "true":
                raise DeliveryError("unsupported npm lifecycle-enabling option: " + key)
            if key in {"--prefix", "--workspace", "-w"}:
                if not equal:
                    if not args:
                        raise DeliveryError("unresolved npm workspace directory")
                    operand = args.pop(0)
                if key == "--prefix":
                    directory = self.resolve(operand, path=path, cwd=cwd, action=action, allow_root=True)
                else:
                    workspace = operand
            elif key in {"--workspaces", "--if-present", "--script-shell", "--ignore-scripts=false"}:
                raise DeliveryError("unsupported npm execution option: " + key)
            else:
                remaining.append(value)
        if workspace is not None:
            root = self.json(posixpath.join(directory, "package.json"))
            declared = root.get("workspaces") if isinstance(root, dict) else None
            if not isinstance(declared, list) or any(not isinstance(item, str) or any(c in item for c in "*?{}") for item in declared):
                raise DeliveryError("npm workspace selection requires literal workspace paths")
            if workspace not in declared:
                raise DeliveryError("npm workspace must name a declared literal path")
            directory = self.resolve(workspace, path=path, cwd=directory, action=action)
        while remaining and remaining[0].startswith("-"):
            option = remaining.pop(0)
            if option in NODE_SAFE:
                return
            if option not in NODE_FLAGS:
                raise DeliveryError("unsupported task runner leading option: npm")
        subcommand = remaining.pop(0) if remaining else None
        if subcommand == "audit":
            if any(not argument.startswith("-") and argument != "signatures" for argument in remaining):
                raise DeliveryError("unsupported mutating npm audit operation")
            return
        if subcommand in NODE_SAFE:
            if subcommand == "config" and (not remaining or remaining[0] not in {"get", "list", "ls"}):
                raise DeliveryError("unsupported mutating npm configuration")
            return
        if subcommand in {"install", "ci", "add", "remove", "uninstall"} and ignore_scripts:
            return
        if subcommand not in {"run", "run-script", "test", "start", "stop", "restart"}:
            if self.recipe(("package.json",), [directory]):
                raise DeliveryError("unsupported task runner with tracked module recipes: npm")
            raise DeliveryError("unsupported npm execution without a literal recipe")
        recipe = remaining.pop(0) if subcommand in {"run", "run-script"} and remaining else subcommand
        if not recipe or recipe.startswith("-"):
            raise DeliveryError("unresolved npm recipe")
        package = self.npm_workspace(directory, path, number, action)
        scripts = package.get("scripts", {})
        if not isinstance(scripts, dict) or not isinstance(scripts.get(recipe), str):
            raise DeliveryError("missing or computed npm recipe: " + clean(str(recipe)))
        for selected in ("pre" + recipe, recipe, "post" + recipe):
            if selected not in scripts:
                continue
            if not isinstance(scripts[selected], str):
                raise DeliveryError("unresolved npm lifecycle recipe")
            if selected == recipe:
                operands = tuple(remaining[1:] if remaining and remaining[0] == "--" else remaining)
                key = (directory, selected, operands)
            else:
                key = (directory, selected)
            if key in self.npm_seen:
                continue
            if (selected == recipe
                    and sum(1 for item in self.npm_seen if len(item) == 3 and item[0] == directory
                            and item[1] == selected) >= MAX_NPM_OPERAND_SETS):
                raise DeliveryError("npm recipe operand limit exceeded: " + clean(str(recipe)))
            self.npm_seen.add(key)
            command = scripts[selected]
            if selected == recipe and remaining:
                command += " " + shlex.join(remaining[1:] if remaining[0] == "--" else remaining)
            self.commands(posixpath.join(directory, "package.json"), command, directory, action)

    def javascript(self, path, text, cwd, action):
        """Resolve parser-proven imports and execution literals; indirection fails."""
        if self.javascript_parser is None:
            raise DeliveryError("trusted TypeScript 6.0.3 parser is unavailable")
        parsed = self.javascript_parser(path, text)
        for number, message in parsed["errors"]:
            self.error(path, number, message)
        bases = self.bases(path, action, [cwd])
        self.include(parsed["literals"], path, cwd, action, bases)
        parent = str(PurePosixPath(path).parent)
        roots = sorted((root for root in self.npm_roots if root == "." or path.startswith(root + "/")), key=len, reverse=True)
        root = roots[0] if roots else parent
        config = posixpath.join(root, "tsconfig.json")
        aliases, base = {}, root
        if config in self.items:
            document = self.json(config)
            if not isinstance(document, dict) or "extends" in document or "references" in document:
                raise DeliveryError("unsupported indirect TypeScript configuration")
            options = document.get("compilerOptions", {})
            if not isinstance(options, dict):
                raise DeliveryError("unsupported TypeScript compilerOptions")
            if "baseUrl" in options:
                base = self.resolve(options["baseUrl"], path=path, cwd=root, action=action, allow_root=True)
            aliases = options.get("paths", {})
            if not isinstance(aliases, dict):
                raise DeliveryError("unsupported TypeScript path aliases")
        for entry in parsed["imports"]:
            number, imported = entry[0], entry[1]
            anchor_manifest = entry[2] if len(entry) > 2 else None
            try:
                import_base = parent
                lock_root = root
                if anchor_manifest is not None:
                    manifest_path = self.resolve(anchor_manifest, path=path, cwd=parent, action=action)
                    if manifest_path != "package.json" and not manifest_path.endswith("/package.json"):
                        raise DeliveryError("unsupported createRequire manifest target")
                    lock_root = str(PurePosixPath(manifest_path).parent)
                    import_base = lock_root
                    for ancestor in (PurePosixPath(lock_root), *PurePosixPath(lock_root).parents):
                        cfg = posixpath.normpath(posixpath.join(str(ancestor), ".npmrc"))
                        if cfg in self.items and (not self.regular(cfg) or self.blob(cfg) not in {
                                b"engine-strict=true", b"engine-strict=true\n", b"engine-strict=true\r\n"}):
                            raise DeliveryError("unsupported tracked npm configuration affecting execution")
                    pkg = self.json(manifest_path)
                    lock_doc = self.json(posixpath.join(lock_root, "package-lock.json"))
                    if (not isinstance(pkg, dict) or not isinstance(lock_doc, dict)
                            or lock_doc.get("lockfileVersion") not in (2, 3)
                            or not isinstance(lock_doc.get("packages"), dict)):
                        raise DeliveryError("npm workspace requires a manifest and committed lock")
                targets = []
                if imported.startswith("."):
                    targets = [self.resolve(imported, path=path, cwd=import_base, action=action, allow_builds_tools=True)]
                elif imported.startswith(("/", "\\")) or re.match(r"[A-Za-z]:", imported):
                    raise DeliveryError("unsafe JavaScript import path")
                else:
                    if anchor_manifest is None:
                        for pattern, replacements in aliases.items():
                            if not isinstance(pattern, str) or pattern.count("*") > 1 or not isinstance(replacements, list):
                                raise DeliveryError("unsupported TypeScript alias")
                            match = re.fullmatch(re.escape(pattern).replace(r"\*", "(.*)"), imported)
                            if match:
                                for replacement in replacements:
                                    if not isinstance(replacement, str) or replacement.count("*") > 1:
                                        raise DeliveryError("unsupported TypeScript alias target")
                                    targets.append(self.resolve(replacement.replace("*", match[1] if match.lastindex else ""),
                                                                path=path, cwd=base, action=action))
                    if not targets:
                        # Bare imports must come from the locked workspace or Node's builtins.
                        if imported.startswith("node:") or imported in {"fs", "path", "url", "os", "util", "crypto", "assert", "child_process", "process"}:
                            continue
                        package = "/".join(imported.split("/")[:2]) if imported.startswith("@") else imported.split("/")[0]
                        lock = self.json(posixpath.join(lock_root, "package-lock.json"))
                        if "node_modules/" + package not in lock.get("packages", {}):
                            raise DeliveryError("unresolved unlocked JavaScript import: " + clean(imported))
                        continue
                found = False
                for target in targets:
                    stem, suffix = posixpath.splitext(target)
                    candidates = [target, *([stem + extension for extension in (".ts", ".mts", ".cts")] if suffix in {".js", ".mjs", ".cjs"} else []),
                                  *(target + extension for extension in (".ts", ".js", ".mts", ".mjs", ".cts", ".cjs")),
                                  posixpath.join(target, "index.ts"), posixpath.join(target, "index.js")]
                    for candidate in candidates:
                        if candidate in self.items:
                            fmt = FORMATS.get(PurePosixPath(candidate).suffix.lower())
                            if fmt not in {"javascript", "typescript"}:
                                if PurePosixPath(candidate).suffix == ".json":
                                    self.json(candidate)
                                    found = True
                                    continue
                                raise DeliveryError("unsupported local JavaScript import language")
                            self.add(candidate, fmt, cwd, action)
                            found = True
                if not found:
                    raise DeliveryError("missing JavaScript import: " + clean(imported))
            except (ValueError, UnicodeError) as error:
                self.error(path, number, str(error))
        for command in parsed["commands"]:
            try:
                cwd_base = parent if command.get("cwdBase") == "file" else cwd
                directory = (self.resolve(command["cwd"], path=path, cwd=cwd_base, action=action, allow_root=True)
                             if "cwd" in command else cwd)
                if "command" in command:
                    cmd_text = command["command"]
                else:
                    argv = list(command.get("argv", []))
                    if (command.get("base") == "file" and len(argv) >= 2 and argv[0] == "node"
                            and isinstance(argv[1], str) and argv[1].startswith(".")):
                        resolved_target = self.resolve(argv[1], path=path, cwd=parent, action=action)
                        argv[1] = "$GITHUB_WORKSPACE/" + resolved_target
                    cmd_text = shlex.join(argv)
                self.commands(path, cmd_text, directory, action, offset=command["line"] - 1)
            except (ValueError, UnicodeError) as error:
                self.error(path, command["line"], str(error))

    @staticmethod
    def uv_options(words, run=False):
        """Consume uv options so that an option value never becomes the command.

        For uv run, --script and --gui-script make the target a Python script.
        """
        words, script = list(words), False
        while words and words[0].startswith("-"):
            option = words.pop(0)
            if option == "--":
                break
            key, equals, value = option.partition("=")
            if key in {"--directory", "-C"}:
                raise DeliveryError("unsupported uv working-directory option")
            if key == "--project":
                raise DeliveryError("unsupported uv project recipe-root option")
            if key == "--env-file":
                raise DeliveryError("unsupported uv env file affecting script resolution")
            if key in {"-m", "--module"}:
                module = value if equals else (words.pop(0) if words else None)
                if not module:
                    raise DeliveryError("unresolved python -m target")
                return ["python", "-m", module, *words]
            if key in UV_VALUES:
                if not equals:
                    if not words:
                        raise DeliveryError("unresolved uv option value")
                    words.pop(0)
            elif key not in UV_FLAGS:
                raise DeliveryError("unsupported uv option: " + clean(option))
            script |= run and key in {"--script", "-s", "--gui-script"}
        return ["python", *words] if script else words

    @classmethod
    def uv(cls, words):
        """The command uv run executes, after the caller guards project operations."""
        words = cls.uv_options(words)
        if words[:1] != ["run"]:
            return None
        return cls.uv_options(words[1:], run=True)

    @staticmethod
    def runner_location(words):
        """Check runner selectors before their operands can become subcommands."""
        for word in words:
            if word == "run":
                break
            if (word.split("=", 1)[0] in RECIPE_LOCATIONS or (
                    word[:1] == "-" and word[1:2] != "-" and word[:2] in RECIPE_LOCATIONS)):
                raise DeliveryError("unsupported task runner recipe location")
        if words and words[0].startswith("-") and words[0] not in {"--version", "-V", "--help", "-h"}:
            raise DeliveryError("unsupported task runner option: " + clean(words[0]))

    @staticmethod
    def runner(words):
        """The child command of poetry/pipenv/pdm/hatch run."""
        if words[:1] != ["run"]:
            return None
        words = words[1:]
        if words[:1] == ["--"]:
            words = words[1:]
        if words and words[0].startswith("-"):
            raise DeliveryError("unsupported task runner option: " + clean(words[0]))
        return words

    @staticmethod
    def python_options(args):
        """Parse interpreter options before the script; later words are its arguments."""
        remaining = list(args)
        while remaining and remaining[0].startswith("-") and remaining[0] != "-":
            option = remaining.pop(0)
            if option == "--":
                break
            if option.startswith("--") or re.fullmatch(r"-\d+(?:\.\d+)*(?:-\d+)?", option):
                if option == "--check-hash-based-pycs" and remaining:
                    remaining.pop(0)
                continue
            if option[1] in "WX":
                if len(option) == 2 and remaining:
                    remaining.pop(0)
                continue
            short = re.fullmatch(r"-[bBdEhiIOPqRsSuvVx]*([cm]?)(.*)", option, re.S)
            if not short or (short[2] and not short[1]):
                raise DeliveryError("unsupported Python interpreter option")
            if short[1]:
                value = short[2] or (remaining.pop(0) if remaining else None)
                if value is None:
                    raise DeliveryError("unresolved python -m target" if short[1] == "m" else "unresolved inline Python")
                return short[1], value, remaining
        return None, None, remaining

    @staticmethod
    def shell_options(args, powershell):
        """Parse shell options before the operand; return (None|inline|stdin|noexec, remaining)."""
        remaining = list(args)
        noexec, bad_noexec = False, False
        while remaining and remaining[0][:1] in {"-", "+"} and remaining[0] not in {"-", "+"}:
            option = remaining.pop(0)
            lower = option.lower()
            if not powershell:
                if option == "--":
                    break
                if option.split("=", 1)[0] in {"--rcfile", "--init-file"}:
                    raise DeliveryError("unsupported shell startup source option")
                elif option == "--noexec":
                    noexec = True
                    continue
                elif option in {"--login", "--interactive"}:
                    bad_noexec = True
                    continue
                elif option.startswith("--"):
                    continue
                elif "c" in option[1:] and option[0] == "-":
                    return "inline", remaining
                elif "s" in option[1:] and option[0] == "-":
                    return "stdin", remaining
                elif option[0] == "-":
                    if "n" in option[1:]:
                        noexec = True
                    if any(ch in option[1:] for ch in "il"):
                        bad_noexec = True
                    if option[-1] in "oO":
                        remaining = remaining[1:]
                elif option[-1] in "oO":
                    remaining = remaining[1:]
                continue
            # PowerShell parameters are case-insensitive unambiguous prefixes.
            if lower == "-c" or (len(lower) > 4 and "-command".startswith(lower)):
                return "inline", remaining
            if lower in {"-e", "-ec", "-cwa", "-commandwithargs"} or (len(lower) > 2 and "-encodedcommand".startswith(lower)):
                raise DeliveryError("unsupported PowerShell encoded or argument command")
            if lower == "-wd" or (len(lower) > 2 and "-workingdirectory".startswith(lower)):
                raise DeliveryError("unsupported PowerShell working-directory option")
            if lower == "-f" or (len(lower) > 2 and "-file".startswith(lower)):
                break
            if (lower in {"-ep", "-if", "-inputformat", "-of", "-o", "-outputformat", "-v", "-version", "-config",
                          "-configurationname", "-settingsfile", "-w", "-windowstyle"}
                    or (len(lower) > 2 and "-executionpolicy".startswith(lower))):
                remaining = remaining[1:]
        if not powershell and noexec and not bad_noexec and not remaining:
            return "noexec", []
        return None, remaining

    def import_name(self, path, module, bound=None):
        """Index an import of a dotted name by Python code in path, whatever search path resolves it.

        A runtime search-path change made by any other code can resolve the
        name, so it counts for every selected module with that name. The
        parent packages run, and the importer reaches the bound module (by
        default the imported one) and every submodule below it.
        """
        parts = tuple(module.casefold().split("."))
        reach = parts if bound is None else tuple(bound.casefold().split("."))
        patterns = self.import_names.setdefault(path, set())
        patterns.update((parts[:index], False) for index in range(1, len(parts)))
        patterns.add((reach, True))

    def unresolved_import(self, path, line):
        """Python code in path can import a module that discovery cannot name."""
        self.unresolved_imports.setdefault(path, line)

    def import_edge(self, target, path):
        """An exactly resolved import of a tracked source."""
        self.imported_sources.add(target)
        self.importers.setdefault(target, set()).add(path)

    def from_import_names(self, node, path, offset, uses):
        """Index the modules a from-import can bind: the module itself and each name as its submodule."""
        module = node.module or ""
        refers = tuple(module.casefold().split(".")) if module else ()
        package = None
        if node.level:
            # A relative import names the package directory and below it only
            # submodule names; the package's own dotted name depends on the root.
            package = str(PurePosixPath(path).parent)
            for _ in range(node.level - 1):
                package = None if package in {".", None} else str(PurePosixPath(package).parent)
            initializer = None if package is None else posixpath.normpath(posixpath.join(package, "__init__.py"))
            if initializer in self.items:
                self.import_edge(initializer, path)
        for item in node.names:
            if item.name != "*":
                self.import_name(path, module + "." + item.name if module else item.name)
                self.import_record(path, node, "from", refers, uses, item=item.name.casefold(),
                                   bound=item.asname or item.name, package=package if node.level else None)
            elif module:
                self.import_name(path, module)
                self.import_record(path, node, "star", refers, uses)
            elif package not in {None, "."}:
                self.import_name(path, PurePosixPath(package).name)
                self.import_record(path, node, "star", (PurePosixPath(package).name.casefold(),), uses)
            else:
                # A star import from a package whose own name is unknown.
                self.unresolved_import(path, node.lineno + offset)

    def call_import_names(self, call, calls, path, offset, uses):
        """Index import_module and __import__ calls by their literal module name; others are unresolved."""
        if any(name in IMPORT_FINDERS or name.startswith(IMPORT_FINDER_PREFIXES) or name in GLOBALS_CALLS
               for name in calls) or calls & {"getattr", "operator.attrgetter"} and any(
                isinstance(argument, ast.Constant) and argument.value in GLOBALS_ATTRIBUTES for argument in call.args):
            # A literal read of a function's or frame's globals, like the attribute itself.
            self.unresolved_import(path, call.lineno + offset)
        if not calls & {"importlib.import_module", "__import__", "builtins.__import__"}:
            return
        name = (call.args[0].value if call.args and isinstance(call.args[0], ast.Constant)
                and isinstance(call.args[0].value, str) else None)
        if name is None or not MODULE.fullmatch(name):
            self.unresolved_import(path, call.lineno + offset)
            return
        parts = tuple(name.casefold().split("."))
        if "importlib.import_module" in calls:
            self.import_name(path, name)
            self.import_record(path, call, "module", parts, uses, root=call)
        if calls & {"__import__", "builtins.__import__"}:
            # __import__ returns the top-level package unless given a fromlist.
            self.import_name(path, name, name.split(".", 1)[0])
            if len(call.args) > 1 or call.keywords:
                self.import_record(path, call, "opaque", parts[:1], uses)
            else:
                self.import_record(path, call, "module", parts[:1], uses, root=call, full=parts)

    def module_table_import(self, node, parents, nodes, path, offset, uses, names=None):
        """sys.modules: a literal lookup imports that name; any other use can reach any module."""
        parent = parents.get(node)
        key = lookup = None
        if isinstance(parent, ast.Subscript) and parent.value is node and isinstance(parent.ctx, ast.Store):
            # Allow `sys.modules[SPEC.name] = MOD` immediately binding a proved
            # importlib.util.spec_from_file_location spec and its module_from_spec result.
            assign = parents.get(parent)
            if (names is not None and isinstance(assign, ast.Assign) and len(assign.targets) == 1
                    and assign.targets[0] is parent and isinstance(assign.value, ast.Name)
                    and isinstance(parent.slice, ast.Attribute) and parent.slice.attr == "name"
                    and isinstance(parent.slice.value, ast.Name)):
                spec_name, mod_name = parent.slice.value.id, assign.value.id
                scope, walk, s_binds = self.owning_scope(spec_name, parent.slice.value, parents, nodes)
                m_scope, _, m_binds = self.owning_scope(mod_name, assign.value, parents, nodes)
                if (scope is not None and m_scope is scope and len(s_binds) == 1 and len(m_binds) == 1
                        and isinstance(s_binds[0], ast.Name) and isinstance(m_binds[0], ast.Name)):
                    s_def, m_def = parents.get(s_binds[0]), parents.get(m_binds[0])
                    if (isinstance(s_def, ast.Assign) and len(s_def.targets) == 1 and isinstance(s_def.value, ast.Call)
                            and "importlib.util.spec_from_file_location" in names(ast.unparse(s_def.value.func))
                            and len(s_def.value.args) == 2 and not s_def.value.keywords
                            and isinstance(s_def.value.args[0], ast.Constant)
                            and isinstance(s_def.value.args[0].value, str)
                            and MODULE.fullmatch(s_def.value.args[0].value)
                            and isinstance(m_def, ast.Assign) and len(m_def.targets) == 1
                            and isinstance(m_def.value, ast.Call)
                            and "importlib.util.module_from_spec" in names(ast.unparse(m_def.value.func))
                            and len(m_def.value.args) == 1 and not m_def.value.keywords
                            and isinstance(m_def.value.args[0], ast.Name) and m_def.value.args[0].id == spec_name):
                        return
        if isinstance(parent, ast.Subscript) and parent.value is node and isinstance(parent.ctx, ast.Load):
            key, lookup = parent.slice, parent
        elif (isinstance(parent, ast.Attribute) and parent.value is node and parent.attr == "get"
              and isinstance(parents.get(parent), ast.Call) and parents[parent].func is parent
              and parents[parent].args):
            key, lookup = parents[parent].args[0], parents[parent]
        elif isinstance(parent, ast.Compare) and any(item is node for item in parent.comparators) and all(
                isinstance(operator, (ast.In, ast.NotIn)) for operator in parent.ops):
            # A membership test reads no module.
            return
        if isinstance(key, ast.Constant) and isinstance(key.value, str) and MODULE.fullmatch(key.value):
            self.import_name(path, key.value)
            self.import_record(path, lookup, "module", tuple(key.value.casefold().split(".")), uses, root=lookup)
        elif isinstance(key, ast.Name) and key.id == "__name__" and self.unshadowed("__name__", nodes):
            # The module itself, reached other than through its own names.
            self.import_edge(path, path)
            self.opaque_record(path, target=path)
        else:
            self.unresolved_import(path, getattr(node, "lineno", 1) + offset)

    def import_uses(self, path, nodes, parents, offset):
        """The per-source facts that import records read: name loads, global declarations, namespace reflection."""
        loads, declared = {}, set()
        for node in nodes:
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                loads.setdefault(node.id, []).append(node)
            elif isinstance(node, ast.Global):
                declared.update(node.names)
        # globals(), locals() and vars() hand the source's own bindings to other code.
        reflection = any(isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                         and (node.func.id in {"globals", "locals"} or node.func.id == "vars" and not node.args)
                         and self.unshadowed(node.func.id, nodes) for node in nodes)
        if reflection:
            self.namespace_reflection.add(path)
        return nodes, parents, loads, declared, reflection, offset

    def import_record(self, path, anchor, kind, refers, uses, *, item=None, bound=None, root=None, package=None,
                      full=None):
        """Record how one import binds a module and how the source uses that binding.

        A Name binding counts every load of that name in the source. A literal
        dynamic import counts its own expression, or the single name it is
        assigned to. A binding in the module namespace re-exports the module.
        """
        nodes, parents, loads, declared, reflection, offset = uses
        key = (path, offset, getattr(anchor, "lineno", 0), getattr(anchor, "col_offset", 0), kind, refers, item, bound)
        if key in self.import_record_keys:
            return
        self.import_record_keys.add(key)
        escape, exposed, roots = reflection, None, ()
        if root is not None:
            consumer = parents.get(root)
            targets = (consumer.targets if isinstance(consumer, ast.Assign) else
                       [consumer.target] if isinstance(consumer, ast.AnnAssign) else [])
            if getattr(consumer, "value", None) is root and len(targets) == 1 and isinstance(targets[0], ast.Name):
                bound, anchor = targets[0].id, consumer
            else:
                roots = (root,)
        if bound is not None:
            roots = loads.get(bound, ())
            scope = self.scope_of(anchor, parents)
            if isinstance(scope, ast.ClassDef):
                # A class attribute holds the module.
                escape = True
            elif isinstance(scope, ast.Module) or bound in declared:
                exposed = bound.casefold()
        refers = tuple(refers)
        if kind == "from":
            full = (*refers, item)
        self.import_records.setdefault(path, []).append({
            "kind": kind, "refers": refers, "full": tuple(full or refers), "item": item, "package": package,
            "target": None, "escape": escape, "exposed": exposed, "uses": self.chain_uses(roots, parents, nodes)})

    def file_module_record(self, path, anchor, target, mod_name, scope, walk, parents, nodes, reflection,
                           *, ignore_reads=()):
        """Record a structured importlib.util.spec_from_file_location binding for name_reachers."""
        key = (path, "file_module", target, getattr(anchor, "lineno", 0), mod_name)
        if key in self.import_record_keys:
            return
        self.import_record_keys.add(key)
        ignored = set(ignore_reads)
        reads = [entry for entry in self.scope_reads(mod_name, scope, walk, parents, nodes)
                 if isinstance(entry.ctx, ast.Load) and id(entry) not in ignored]
        exposed = mod_name.casefold() if isinstance(scope, ast.Module) else None
        self.import_records.setdefault(path, []).append({
            "kind": "file_module", "refers": (), "full": (), "item": None, "package": None,
            "target": target, "escape": reflection or isinstance(scope, ast.ClassDef),
            "exposed": exposed, "uses": self.chain_uses(reads, parents, nodes),
        })

    def opaque_record(self, path, *, refers=None, target=None):
        """An import whose result discovery does not follow: a namespace dict, a loader or the source itself."""
        key = (path, "opaque", refers, target)
        if key not in self.import_record_keys:
            self.import_record_keys.add(key)
            self.import_records.setdefault(path, []).append({
                "kind": "opaque", "refers": tuple(refers or ()), "full": tuple(refers or ()), "item": None,
                "package": None, "target": target, "escape": True, "exposed": None, "uses": ()})

    def chain_uses(self, roots, parents, nodes):
        """Each use of a module object: its attribute chain, whether it stores, and how the value is consumed."""
        result = []
        for root in roots:
            attributes, current = [], root
            while isinstance(parents.get(current), ast.Attribute) and parents[current].value is current:
                current = parents[current]
                attributes.append(current.attr.casefold())
            consumer = parents.get(current)
            store = (isinstance(getattr(current, "ctx", None), (ast.Store, ast.Del))
                     or isinstance(consumer, ast.Subscript) and consumer.value is current
                     and isinstance(consumer.ctx, (ast.Store, ast.Del)))
            if store:
                # An assignment or deletion target: the store itself decides.
                kind = "store"
            elif isinstance(consumer, ast.Call) and consumer.func is current:
                kind = "call"
            elif (isinstance(consumer, (ast.Expr, ast.Compare))
                  or isinstance(consumer, ast.UnaryOp) and isinstance(consumer.op, ast.Not)
                  or isinstance(consumer, (ast.If, ast.While, ast.Assert, ast.IfExp)) and consumer.test is current
                  or isinstance(consumer, ast.Call) and isinstance(consumer.func, ast.Name)
                  and consumer.func.id in INSPECTING_BUILTINS and any(item is current for item in consumer.args)
                  and self.unshadowed(consumer.func.id, nodes)):
                kind = "read"
            else:
                # Assigned, passed, returned, iterated or otherwise handed on.
                kind = "escape"
            result.append((tuple(attributes), store, kind))
        return tuple(result)

    @staticmethod
    def module_components(path):
        """The trailing name components of a source under its innermost import root, or None if unnamable."""
        parts = path.casefold().split("/")
        if parts[-1] == "__init__.py":
            return tuple(parts[:-1])
        if parts[-1].endswith(".py") and "." not in parts[-1][:-3]:
            return (*parts[:-1], parts[-1][:-3])
        return None

    def record_paths(self, record, module):
        """How an import record can hold a module.

        ("bind", path): the binding reaches it through that attribute path;
        ("attr", name): the binding is that attribute of it; ("none",): only a
        parent package runs; ("opaque",): discovery cannot tell.
        """
        if record["target"] is not None:
            if record["kind"] == "file_module":
                return [("bind", ())] if record["target"] == module else []
            return [("opaque",)] if record["target"] == module else []
        components = self.module_components(module)
        if components is None:
            return []
        refers, kind = record["refers"], record["kind"]

        def below(parts):
            return [components[index + len(parts):] for index in range(len(components) - len(parts) + 1)
                    if parts and components[index:index + len(parts)] == parts]
        if kind == "from":
            package = record["package"]
            exact = (components[-len(refers):] == refers if refers else package is not None
                     and module == posixpath.normpath(posixpath.join(package, "__init__.py")))
            entries = [("attr", record["item"])] if exact else []
            entries += [("bind", rest) for rest in below(record["full"])]
        elif kind == "module":
            entries = [("bind", rest) for rest in below(refers)]
        else:
            entries = [("opaque",) for _ in below(refers)]
        full = record["full"]
        if not entries and any(components[-index:] == full[:index] for index in range(1, len(full))):
            entries.append(("none",))
        return entries

    @staticmethod
    def chains_reach(uses, path, name):
        """Whether a use reaches name in the module that path leads to, or hands on that module or a package of it."""
        for attributes, store, kind in uses:
            common, limit = 0, min(len(attributes), len(path))
            while common < limit and attributes[common] == path[common]:
                common += 1
            if common < limit:
                # Another attribute; only a namespace dunder can still lead back.
                if unsafe_dunder(attributes[common]):
                    return True
                continue
            if len(attributes) <= len(path):
                # The module itself, or a package holding it, handed on. Replacing
                # the package attribute that holds it reaches none of its names.
                if kind == "escape":
                    return True
                continue
            beyond = attributes[len(path):]
            if beyond[0] == name or store or any(unsafe_dunder(attribute) for attribute in beyond):
                return True
        return False

    def name_reachers(self, target, name, importers):
        """Importers that can reach a module-level name of target, directly or through re-exported modules.

        An importer whose import of the module (or of a package holding it)
        binds or uses that name, stores into the module, hands the module on,
        reflects on it, star-imports it or cannot be matched to a record counts.
        A module-level binding of the module re-exports it, so the importers of
        that source are examined too, within a fixed size budget.
        """
        name = name.casefold()
        # A path longer than every recorded attribute chain decides nothing more,
        # so re-exports through import cycles end at this horizon.
        horizon = 2 + max((len(attributes) for records in self.import_records.values() for record in records
                           for attributes, _, _ in record["uses"]), default=0)
        # The source's own namespace reflection reaches the name without an import.
        reachers = {target} if target in self.namespace_reflection else set()
        queue, seen = deque([(target, ())]), {(target, ())}
        while queue:
            module, suffix = queue.popleft()
            for importer in sorted(importers.get(module, ())):
                matched = False
                for record in self.import_records.get(importer, ()):
                    for entry in self.record_paths(record, module):
                        matched = True
                        if entry[0] == "none":
                            continue
                        if entry[0] == "opaque":
                            reachers.add(importer)
                            continue
                        if entry[0] == "attr":
                            item = entry[1]
                            if unsafe_dunder(item) or not suffix and item == name:
                                reachers.add(importer)
                                continue
                            if not suffix or item != suffix[0]:
                                continue
                            path = suffix[1:]
                        else:
                            path = entry[1] + suffix
                        if record["escape"] or self.chains_reach(record["uses"], path, name):
                            reachers.add(importer)
                        elif record["exposed"] is not None:
                            exposure = (importer, (record["exposed"], *path)[:horizon])
                            if exposure in seen:
                                continue
                            if len(seen) >= MAX_PYTHON_PROOF_NODES:
                                reachers.add(EXPOSURE_LIMIT)
                                continue
                            seen.add(exposure)
                            queue.append(exposure)
                if not matched:
                    # An exact edge without a record that discovery can follow.
                    reachers.add(importer)
        return reachers

    def import_index(self):
        """Every selected Python source each source's imports can name, under any search path.

        A module's name under some import root is any trailing run of its path
        components: directories, then the file stem or a package directory.
        An exact pattern matches such a name; a reach pattern also matches
        every submodule below it. Exactly resolved imports stay edges too.
        """
        reach, exact = {}, {}
        for path, item in self.files.items():
            components = self.module_components(path) if item["format"] == "python" else None
            if components is None:
                # The import system cannot name this file.
                continue
            for start in range(len(components)):
                exact.setdefault(components[start:], set()).add(path)
                for end in range(start + 1, len(components) + 1):
                    reach.setdefault(components[start:end], set()).add(path)
        importers = {target: set(paths) for target, paths in self.importers.items()}
        for importer, patterns in self.import_names.items():
            for pattern, below in patterns:
                for target in (reach if below else exact).get(pattern, ()):
                    importers.setdefault(target, set()).add(importer)
        return importers

    def import_path(self, path):
        """A known import component must be a directory, never a git blob/link."""
        parts = path.split("/")
        for index in range(1, len(parts) + 1):
            prefix = "/".join(parts[:index])
            if prefix in self.items and prefix not in self.pins:
                raise DeliveryError("unsafe non-directory Python import path component: " + clean(prefix))

    def add_module(self, target, cwd, action, roots, *, test=False, proved=False):
        """Importing a module executes every enclosing package initializer.

        A test selection is proved when its unittest invocation starts without
        the workflow command file variables.
        """
        self.import_path(str(PurePosixPath(target).parent))
        if target in self.items:
            # Only a selected test*.py module keeps the test boundary; other
            # files a broader discovery pattern selects keep full rules.
            test = test and fnmatchcase(PurePosixPath(target).name, TEST_SOURCE)
            origin = (TEST_ORIGIN if proved else INHERITING_TEST_ORIGIN) if test else None
            self.add(target, "python", cwd=cwd, action=action, python_roots=roots, origin=origin)
        for parent in PurePosixPath(target).parents:
            init = str(parent / "__init__.py")
            if init != target and init in self.items:
                self.add(init, "python", cwd=cwd, action=action, python_roots=roots)

    def import_module(self, module, path, cwd, action, *, roots=None, required=False, relative=0, execute=False):
        if not isinstance(module, str) or not MODULE.fullmatch(module):
            raise DeliveryError("unresolved local Python module")
        parent = str(PurePosixPath(path).parent)
        import_roots = roots if roots is not None else (parent,)
        if relative:
            for _ in range(relative - 1):
                parent = str(PurePosixPath(parent).parent)
            search_roots = (parent,)
        else:
            # Every candidate root: invocation roots, the importer's directory,
            # the working directory and the workspace root. All matches count.
            search_roots = tuple(dict.fromkeys((*import_roots, parent, cwd, ".")))
        selected, executable = [], False
        for root in search_roots:
            stem = posixpath.normpath(posixpath.join(root, module.replace(".", "/")))
            if stem == ".." or stem.startswith("../"):
                continue
            self.import_path(stem)
            candidates = [p for p in (stem + ".py", stem + "/__init__.py") if p in self.items]
            namespace = not candidates and stem not in self.items and stem in self.directories
            if not candidates and not namespace:
                continue
            selected.append(stem)
            for target in candidates:
                if not execute:
                    self.import_edge(target, path)
                self.add_module(target, cwd, action, import_roots)
            if namespace:
                self.add_module(stem + "/__init__.py", cwd, action, import_roots)
            if execute:
                if stem + ".py" in candidates:
                    executable = True
                elif self.regular(stem + "/__main__.py"):
                    self.add(stem + "/__main__.py", "python", cwd=cwd, action=action, python_roots=import_roots)
                    executable = True
        if selected:
            if execute and not executable:
                raise DeliveryError("missing or unsafe regular script/action: " + clean(selected[0] + "/__main__.py"))
            return selected
        if relative:
            raise DeliveryError("missing local Python module: " + clean(module))
        if required:
            # A missing child of a local package is a missing local call; a
            # name without a local top-level package is an installed tool.
            top = module.split(".", 1)[0]
            for root in search_roots:
                stem = posixpath.normpath(posixpath.join(root, top))
                if stem + ".py" in self.items or stem in self.directories:
                    raise DeliveryError("missing local Python module: " + clean(module))
        return None

    def python(self, path, text, cwd, action, *, roots=None, offset=0):
        roots = roots if roots is not None else (str(PurePosixPath(path).parent),)
        if offset == 0:
            existing_cwd, existing_roots = self.python_context.get(path, (cwd, ()))
            self.python_context[path] = (existing_cwd, tuple(dict.fromkeys((*existing_roots, *roots))))
        try:
            tree = ast.parse(text.removeprefix("\ufeff"))
        except (SyntaxError, ValueError, RecursionError) as error:
            self.error(path, getattr(error, "lineno", 1) + offset, "invalid Python source")
            # Its imports are unknown, so it may import any module.
            self.unresolved_import(path, getattr(error, "lineno", 1) + offset)
            return
        nodes, parents = [], {}
        for index, node in enumerate(ast.walk(tree)):
            if index > 100000:
                self.error(path, 1, "Python discovery node limit exceeded")
                self.unresolved_import(path, 1 + offset)
                return
            nodes.append(node)
            for child in ast.iter_child_nodes(node):
                parents[child] = node
        # Literal text that names a workflow command file or form, including
        # every command line and inline program the source spells, keeps its
        # test boundary sites errors.
        if any(isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)) and any(
                marker in (node.value.decode("latin-1") if isinstance(node.value, bytes) else node.value).casefold()
                for marker in WORKFLOW_COMMANDS) for node in nodes):
            self.workflow_text.add(path)
        # Imports can occur in functions, classes, conditionals and exception
        # handlers. Retain every static binding rather than letting another
        # scope's reused alias erase an invocation edge. Ambiguous bindings are
        # deliberately conservative: all recognized possibilities are examined.
        aliases = {}
        for node in nodes:
            if isinstance(node, ast.Import):
                for item in node.names:
                    aliases.setdefault(item.asname or item.name, set()).add(item.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                for item in node.names:
                    aliases.setdefault(item.asname or item.name, set()).add(node.module + "." + item.name)

        def names(expression):
            head, dot, tail = expression.partition(".")
            # Subscript writes such as sys.path[:] and an alias[:] have no dot
            # after an aliased list name, so preserve that suffix separately.
            if "[" in head:
                head, bracket, subscript = head.partition("[")
                suffix = bracket + subscript + (dot + tail if dot else "")
            else:
                suffix = dot + tail if dot else ""
            resolved = {target + suffix for target in aliases.get(head, {head})}
            # A literal sys.modules lookup names the same known namespace.
            # Normalize after aliases, preserving precise literal subprocess
            # calls and their computed-target failures.
            for target in tuple(resolved):
                match = re.match(r"sys\.modules\[(['\"])([^'\"]+)\1\](.*)\Z", target)
                if match and match[2] in PROCESS_MODULES:
                    resolved.add(match[2] + match[3])
                match = re.match(r"sys\.modules\.get\((['\"])([^'\"]+)\1\)(.*)\Z", target)
                if match and match[2] in PROCESS_MODULES:
                    resolved.add(match[2] + match[3])
                match = re.match(r"(?:(?:builtins\.)?__import__|importlib\.import_module)"
                                 r"\((['\"])([^'\"]+)\1\)(.*)\Z", target)
                if match and match[2] in PROCESS_MODULES:
                    resolved.add(match[2] + match[3])
            # Keep the namespace identity for reflection checks; also expose
            # direct builtin calls under their ordinary supported spelling.
            return resolved | {target.removeprefix("builtins.") for target in resolved}

        assignments = [node for node in nodes if isinstance(node, (ast.Assign, ast.AnnAssign))]
        for _ in range(8):
            changed = False
            for node in assignments:
                if node.value is None or not isinstance(node.value, (ast.Name, ast.Attribute)):
                    continue
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                resolved = {candidate for candidate in names(ast.unparse(node.value))
                            if candidate.split(".", 1)[0] in {"subprocess", "importlib", "runpy", "sys", "site", "os",
                                                              "asyncio", "pty", "contextlib", "functools",
                                                              "builtins", "__builtins__"}}
                if not resolved:
                    continue
                for target in targets:
                    if isinstance(target, ast.Name):
                        binding = aliases.setdefault(target.id, set())
                        previous = len(binding)
                        binding.update(resolved)
                        changed |= len(binding) != previous
                        if len(binding) > 100:
                            self.error(path, node.lineno + offset, "Python alias-resolution limit exceeded")
                            self.unresolved_import(path, node.lineno + offset)
                            return
            if not changed:
                break
        else:
            self.error(path, 1, "Python alias-resolution depth limit exceeded")
            self.unresolved_import(path, 1 + offset)
            return

        def search_path(expression):
            return any(expression == root or expression.startswith(root + "[")
                       for root in ("sys.path", "sys.meta_path", "sys.path_hooks"))

        # Establish finite source-relative additions before visiting any import.
        # All imports are traversed in all proven roots, including imports that
        # precede the insertion or live in a different branch. This deliberately
        # overapproximates order rather than allowing a path change to hide code.
        def path_value(expression, visible=nodes, *, probe=False):
            return self.python_source_path(
                expression, path, cwd, action, visible, parents, roots=roots, record_pin_error=not probe,
                allow_builds_catalog=probe)

        proven_paths = set()

        def path_preamble(call):
            """Bound an early top-level insertion to statements already executed."""
            statement = parents.get(call)
            if not isinstance(statement, ast.Expr) or parents.get(statement) is not tree:
                return nodes
            prefix = [tree]
            for entry in tree.body:
                for node in ast.walk(entry):
                    if len(prefix) >= MAX_PYTHON_PROOF_NODES:
                        return nodes
                    prefix.append(node)
                if entry is statement:
                    return prefix
                if isinstance(entry, (ast.Import, ast.ImportFrom)):
                    continue
                if isinstance(entry, ast.Expr) and (entry.value in proven_paths
                        or isinstance(entry.value, ast.Constant) and isinstance(entry.value.value, str)):
                    continue
                if (isinstance(entry, ast.Assign) and len(entry.targets) == 1
                        and isinstance(entry.targets[0], ast.Name)):
                    try:
                        path_value(entry.value, prefix, probe=True)
                    except (ValueError, TypeError):
                        return nodes
                    continue
                return nodes
            return nodes

        for node in nodes:
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and names(ast.unparse(node.func.value)) == {"sys.path"}
                    and node.func.attr in {"insert", "append"} and not node.keywords):
                arguments = node.args
                if node.func.attr == "insert":
                    if len(arguments) != 2 or not isinstance(arguments[0], ast.Constant) or type(arguments[0].value) is not int:
                        continue
                    arguments = arguments[1:]
                if len(arguments) != 1:
                    continue
                try:
                    visible = path_preamble(node)
                    directory = path_value(arguments[0], visible)
                    self.import_path(directory)
                    if directory != "." and directory not in self.directories:
                        continue
                    if not isinstance(node.func.value, ast.Attribute):
                        continue
                    root = node.func.value.value
                    if not isinstance(root, ast.Name) or not self.proof_import(root.id, "sys", visible, parents):
                        continue
                except (ValueError, TypeError):
                    continue
                proven_paths.add(node)
                roots = tuple(dict.fromkeys((*roots, directory)))
                if offset == 0 and path in self.python_context:
                    existing_cwd, existing_roots = self.python_context[path]
                    self.python_context[path] = (existing_cwd, tuple(dict.fromkeys((*existing_roots, directory))))

        # A finite composed source path is also useful when it is data to an
        # unknown consumer. Include it without using that consumer to limit
        # reachability, just as we do for ordinary script string literals.
        for node in nodes:
            if not (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div)
                    or isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "with_name"):
                continue
            try:
                value = path_value(node, probe=True)
            except (ValueError, TypeError):
                continue
            self.include([(node.lineno + offset, "$GITHUB_WORKSPACE/" + value)], path, cwd, action,
                         self.bases(path, action, [cwd, *roots]))

        literals, modules, bases, cwds = [], [], [cwd, *roots], [cwd]
        uses = self.import_uses(path, nodes, parents, offset)
        # unittest discover argvs that a wrapper receives, selected after the
        # walk unless a proved forwarded wrapper already ran them.
        received = []
        for node in nodes:
            for sequence in sequences(node):
                modules.extend((getattr(node, "lineno", 1) + offset, module)
                               for module in self.references(sequence, path, getattr(node, "lineno", 1) + offset,
                                                             boundary=True))
            launch = False
            try:
                start = (self.argv_interpreter(node.elts, names)
                         if isinstance(node, (ast.List, ast.Tuple)) and len(node.elts) >= 4 else None)
                if start is not None and len(node.elts) >= start + 4:
                    command, = sequences(node)
                    if command[start + 1:start + 4] == ["-m", "unittest", "discover"]:
                        consumer = parents.get(node)
                        direct = (isinstance(consumer, ast.Call) and consumer.args and consumer.args[0] is node
                                  and names(ast.unparse(consumer.func)) & COMMAND_APIS)
                        if not direct:
                            # Keep test coverage even when a wrapper receives the argv.
                            if any(word is None for word in command[start + 4:]):
                                raise DeliveryError("unresolved unittest discovery arguments")
                            # Only the leading env unset prefix of an argv passed
                            # straight to a call proves the child's environment here.
                            unset = env_unsets(command[:start])[0] if start else frozenset()
                            passed = isinstance(consumer, ast.Call) and consumer.args and consumer.args[0] is node
                            received.append((node, command[start + 3:],
                                             bool(passed) and unset >= WORKFLOW_FILES and self.standard_env()))
                if isinstance(node, ast.Constant) and isinstance(node.value, str):
                    literals.append((getattr(node, "lineno", 1) + offset, node.value))
                    # The pinned writer exports one fixed variable and rejects
                    # CR/LF before writing its verified tool-directory value.
                    platform_export = (node.value == "GITHUB_ENV" and path == WORKS_PLATFORM_PREPARE
                                       and node.lineno == 65 and self.works_platform_context(path, cwd, action, offset))
                    if (node.value in {"GITHUB_ENV", "GITHUB_PATH"} and not platform_export
                            and not self.unset_operand(node, parents)
                            and not self.environment_removal_key(node, parents, nodes, names)
                            and not (node.value == "GITHUB_ENV"
                                     and self.private_github_env_override(node, parents, nodes, names))):
                        raise DeliveryError("unsupported Python access to " + node.value + "; coverage unsupported")
                elif isinstance(node, (ast.Name, ast.Attribute)) and isinstance(node.ctx, ast.Load):
                    if proven_paths and any(search_path(candidate) for candidate in names(ast.unparse(node))):
                        consumer = parents.get(node)
                        if not (isinstance(consumer, ast.Attribute) and consumer.value is node
                                and parents.get(consumer) in proven_paths):
                            raise DeliveryError("unsupported Python search-path mutation or escape")
                    candidates = names(ast.unparse(node))
                    if "sys.modules" in candidates:
                        self.module_table_import(node, parents, nodes, path, offset, uses, names=names)
                    elif any(re.search(r"(?:\.sys|(?:import_module|__import__)\((['\"])sys\1\))\.modules\Z", candidate)
                             for candidate in candidates):
                        # The module table reached through another module or a dynamic import of sys.
                        self.unresolved_import(path, getattr(node, "lineno", 1) + offset)
                    if isinstance(node, ast.Attribute) and node.attr in GLOBALS_ATTRIBUTES:
                        # A function's or frame's globals reach a module's names without an import.
                        self.unresolved_import(path, node.lineno + offset)
                    try:
                        self.reflective(node, parents, names)
                    except DeliveryError:
                        # An import API handed to other code can import any module.
                        if any(import_api(candidate) for candidate in candidates):
                            self.unresolved_import(path, getattr(node, "lineno", 1) + offset)
                        raise
                elif isinstance(node, ast.Import):
                    for item in node.names:
                        # An unaliased import binds its top-level package and so reaches every submodule.
                        self.import_name(path, item.name, None if item.asname else item.name.split(".", 1)[0])
                        parts = tuple(item.name.casefold().split("."))
                        self.import_record(path, node, "module", parts if item.asname else parts[:1], uses,
                                           bound=item.asname or item.name.split(".", 1)[0], full=parts)
                    importer, self.importer = self.importer, path
                    try:
                        for item in node.names:
                            self.import_module(item.name, path, cwd, action, roots=roots)
                    finally:
                        self.importer = importer
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ""
                    self.from_import_names(node, path, offset, uses)
                    if not node.level and module in PROCESS_MODULES and any(item.name == "*" for item in node.names):
                        raise DeliveryError("unsupported star import of a process/import API")
                    importer, self.importer = self.importer, path
                    try:
                        resolved = None
                        if module:
                            resolved = self.import_module(module, path, cwd, action, roots=roots, relative=node.level)
                        for item in node.names:
                            if item.name != "*":
                                if resolved:
                                    # A from-import can name a package's attribute;
                                    # add its submodule only when that file exists.
                                    for location in resolved:
                                        stem = location + "/" + item.name
                                        self.import_path(stem)
                                        for candidate in (stem + ".py", stem + "/__init__.py"):
                                            if candidate in self.items:
                                                self.import_edge(candidate, path)
                                                self.add_module(candidate, cwd, action, roots)
                                elif not module:
                                    # Only "from . import name" imports a module by that
                                    # name; names from a non-local module are its own.
                                    self.import_module(item.name, path, cwd, action, roots=roots, relative=node.level)
                    finally:
                        self.importer = importer
                elif (isinstance(node, (ast.Attribute, ast.Subscript))
                      and isinstance(node.ctx, (ast.Store, ast.Del))
                      and any(search_path(candidate) for candidate in names(ast.unparse(node)))):
                    raise DeliveryError("unsupported Python search-path mutation")
                elif (isinstance(node, ast.Subscript) and isinstance(node.ctx, (ast.Store, ast.Del))
                      and names(ast.unparse(node.value)) & ENVIRON and not literal_key(node.slice)):
                    raise DeliveryError("unsupported Python environment mutation affecting resolution")
                elif (isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)) and any(
                        names(ast.unparse(target)) & ENVIRON
                        for target in (node.targets if isinstance(node, ast.Assign) else [node.target])
                        # Rebinding a plain alias name leaves the process environment unchanged.
                        if isinstance(node, ast.AugAssign) or not isinstance(target, ast.Name))):
                    # Replacing or merging into the mapping can set any variable.
                    raise DeliveryError("unsupported Python environment mutation affecting resolution")
                elif isinstance(node, ast.Call):
                    calls = names(ast.unparse(node.func))
                    self.call_import_names(node, calls, path, offset, uses)
                    receiver = parents.get(node)
                    direct_namespace_call = (isinstance(receiver, ast.Attribute)
                                             and isinstance(parents.get(receiver), ast.Call)
                                             and parents[receiver].func is receiver
                                             and any(reflective_api(name) for name in names(ast.unparse(receiver))))
                    if (calls & {"__import__", "builtins.__import__", "importlib.import_module", "sys.modules.get"}
                            and node.args and isinstance(node.args[0], ast.Constant)
                            and node.args[0].value in PROCESS_MODULES
                            and not isinstance(receiver, ast.Expr) and not direct_namespace_call):
                        raise DeliveryError("unsupported reflective use of an imported process/import namespace")
                    for keyword in node.keywords:
                        # A literal subprocess cwd establishes a working directory.
                        if keyword.arg == "cwd" and isinstance(keyword.value, ast.Constant) and isinstance(keyword.value.value, str):
                            try:
                                directory = self.resolve(keyword.value.value, path=path, cwd=cwd, action=action,
                                                         allow_root=True, record_pin_error=False)
                                bases.append(directory)
                                cwds.append(directory)
                            except DeliveryError:
                                pass
                    mutators = {"append", "insert", "extend", "remove", "pop", "clear", "reverse", "sort",
                                "__setitem__", "__delitem__", "__iadd__", "__imul__"}
                    if (any(candidate.rsplit(".", 1)[-1] in mutators and search_path(candidate.rsplit(".", 1)[0])
                            for candidate in calls) and node not in proven_paths or "site.addsitedir" in calls):
                        raise DeliveryError("unsupported Python search-path mutation")
                    if calls & {"os.chdir", "os.fchdir", "contextlib.chdir"}:
                        raise DeliveryError("unsupported Python working-directory mutation")
                    if calls & {"dotenv.load_dotenv", "dotenv.main.load_dotenv"}:
                        raise DeliveryError("unsupported Python env file affecting script resolution")
                    environment = {call for call in calls if call == "os.putenv" or (
                        call.rsplit(".", 1)[0] in ENVIRON and call.rsplit(".", 1)[-1] in ENVIRON_WRITES)}
                    if environment:
                        if any(call.endswith((".update", ".__ior__")) for call in environment):
                            source = node.args[0] if node.args else ast.Dict(keys=[], values=[])
                            keys = [*source.keys] if isinstance(source, ast.Dict) else [None]
                            keys += [ast.Constant(keyword.arg) if keyword.arg else None for keyword in node.keywords]
                        else:
                            keys = node.args[:1] or [None]
                        if not all(literal_key(key) for key in keys):
                            raise DeliveryError("unsupported Python environment mutation affecting resolution")
                    if "functools.partial" in calls and node.args and any(
                            executes(candidate) for candidate in names(ast.unparse(node.args[0]))):
                        raise DeliveryError("unsupported partial application of a process/import API")
                    for call in sorted(calls):
                        # Everything a process, execution or import API call
                        # reports in this source is a test boundary site.
                        launch, window = executes(call), self.window
                        if launch:
                            self.window = path
                        try:
                            self.python_call(call, node, path, cwd, action, roots, offset, names, parents, nodes)
                        finally:
                            self.window = window
                        launch = False
            except (ValueError, RecursionError) as error:
                for message in getattr(error, "messages", [error]):
                    self.error(path, getattr(node, "lineno", 1) + offset, "local-script discovery: " + clean(message),
                               boundary=launch)
        for node, arguments, proved in received:
            # A proved forwarded wrapper selected these tests with the proof of
            # the call it ran; otherwise keep the coverage without knowing it.
            if self.forwarded_argvs.get(id(node)) is node:
                continue
            try:
                self.unittest_discovery(arguments, path, cwd, action, proved=proved)
            except (ValueError, RecursionError) as error:
                self.error(path, node.lineno + offset, "local-script discovery: " + clean(error))
        for candidate_cwd in dict.fromkeys(cwds):
            self.include(literals, path, candidate_cwd, action, self.bases(path, action, bases))
            self.include_modules(modules, path, candidate_cwd, action, self.bases(path, action, bases))

    @staticmethod
    def annotation(node, parents):
        """Whether a reference is (inside) a type annotation."""
        child, parent = node, parents.get(node)
        while isinstance(parent, (ast.Subscript, ast.Tuple, ast.BinOp, ast.Attribute)):
            child, parent = parent, parents.get(parent)
        return ((isinstance(parent, ast.arg) and parent.annotation is child)
                or (isinstance(parent, (ast.FunctionDef, ast.AsyncFunctionDef)) and parent.returns is child)
                or (isinstance(parent, ast.AnnAssign) and parent.annotation is child))

    def python_source_path(self, expression, path, cwd, action, nodes, parents, *, roots=None, record_pin_error=True,
                           allow_builds_catalog=False):
        """Resolve immutable pathlib paths anchored to this committed source.

        No cwd(), ambient environment, arbitrary factory, function return or
        mutable/ambiguous binding is a source anchor. The proof examines every
        scope for shadowing and reflection and never imports the module's code.
        """
        if not self.proof_namespace_safe(nodes):
            raise ValueError("unsupported source-path namespace or proof limit")
        if any(isinstance(entry, ast.Attribute) and entry.attr in {"__class__", "__mro__", "__subclasses__"}
               or isinstance(entry, ast.Call) and isinstance(entry.func, ast.Name) and entry.func.id == "type"
               and not self.type_name(entry, parents, nodes)
               for entry in nodes):
            raise ValueError("unsupported source-path class reflection")
        if self.script_format(path) != "python" or self.proof_bindings("__file__", nodes):
            raise ValueError("untrusted Python source anchor")

        def is_argparse_type_kw(entry, consumer):
            """Allow `type=Path` on a proved stdlib argparse.ArgumentParser.add_argument() call."""
            if not (isinstance(consumer, ast.keyword) and consumer.arg == "type" and consumer.value is entry):
                return False
            call = parents.get(consumer)
            if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                    and call.func.attr == "add_argument" and isinstance(call.func.value, ast.Name)):
                return False
            if self.import_module("argparse", path, cwd, action, roots=roots):
                return False
            pname = call.func.value.id
            scope, walk, p_binds = self.owning_scope(pname, call.func.value, parents, nodes)
            if scope is None or len(p_binds) != 1 or not isinstance(p_binds[0], ast.Name):
                return False
            p_def = parents.get(p_binds[0])
            if not (isinstance(p_def, ast.Assign) and len(p_def.targets) == 1 and isinstance(p_def.value, ast.Call)):
                return False
            fn = p_def.value.func
            if isinstance(fn, ast.Attribute) and fn.attr == "ArgumentParser" and isinstance(fn.value, ast.Name):
                return self.proof_module(fn.value.id, "argparse", fn.value, nodes, parents)
            if isinstance(fn, ast.Name):
                fb = self.proof_bindings(fn.id, nodes)
                decl = parents.get(fb[0]) if len(fb) == 1 else None
                return (isinstance(decl, ast.ImportFrom) and decl.module == "argparse" and not decl.level
                        and isinstance(fb[0], ast.alias) and fb[0].name == "ArgumentParser"
                        and isinstance(parents.get(decl), ast.Module))
            return False

        def is_path_isinstance(entry, consumer):
            return (isinstance(consumer, ast.Call) and isinstance(consumer.func, ast.Name)
                    and consumer.func.id in {"isinstance", "issubclass"} and len(consumer.args) == 2
                    and consumer.args[1] is entry and not consumer.keywords
                    and self.unshadowed(consumer.func.id, nodes))

        def is_safe_path_open_use(entry, consumer):
            if (isinstance(consumer, ast.Attribute) and consumer.value is entry and consumer.attr == "open"
                    and isinstance(consumer.ctx, ast.Load)):
                return True
            if (isinstance(consumer, ast.Call) and isinstance(consumer.func, ast.Attribute)
                    and consumer.func.attr == "object" and len(consumer.args) >= 2
                    and consumer.args[0] is entry and isinstance(consumer.args[1], ast.Constant)
                    and consumer.args[1].value == "open"):
                return True
            return False

        def safe_path_class_use(entry):
            consumer = parents.get(entry)
            return (isinstance(consumer, ast.Call) and consumer.func is entry
                    or self.annotation(entry, parents)
                    or is_argparse_type_kw(entry, consumer)
                    or is_path_isinstance(entry, consumer)
                    or is_safe_path_open_use(entry, consumer))

        def factory(node):
            if isinstance(node, ast.Name):
                bindings = self.proof_bindings(node.id, nodes)
                if len(bindings) != 1 or not isinstance(bindings[0], ast.alias):
                    return False
                declaration = parents.get(bindings[0])
                if (not isinstance(declaration, ast.ImportFrom) or declaration.module != "pathlib"
                        or declaration.level or bindings[0].name != "Path"
                        or not isinstance(parents.get(declaration), ast.Module)):
                    return False
                # A class object that escapes can have its methods replaced.
                for entry in nodes:
                    if isinstance(entry, ast.Name) and isinstance(entry.ctx, ast.Load) and entry.id == node.id:
                        if not safe_path_class_use(entry):
                            return False
                return not self.import_module("pathlib", path, cwd, action, roots=roots)
            if (isinstance(node, ast.Attribute) and node.attr == "Path" and isinstance(node.value, ast.Name)
                    and self.proof_import(node.value.id, "pathlib", nodes, parents)):
                # Reject aliases or escapes of the class, including method writes.
                for entry in nodes:
                    if (isinstance(entry, ast.Attribute) and entry.attr == "Path"
                            and isinstance(entry.value, ast.Name) and entry.value.id == node.value.id):
                        if not safe_path_class_use(entry):
                            return False
                return not self.import_module("pathlib", path, cwd, action, roots=roots)
            return False

        def native_str(node):
            return isinstance(node, ast.Name) and node.id == "str" and not self.proof_bindings("str", nodes)

        def literal_path(value, base):
            # pathlib does not expand shell or Actions anchors, nor does POSIX
            # pathlib interpret backslashes as separators. Do not reuse those
            # conveniences from shell resolution for Python path components.
            if "\\" in value or any(character in value for character in "$`*?{}~"):
                raise ValueError("unsupported source-path component")
            return self.resolve(value, path=path, cwd=base, action=None, allow_root=True, record_pin_error=record_pin_error,
                                allow_builds_catalog=allow_builds_catalog)

        def source_parent(value):
            if value == BUILDS_ROOT and self.builds_pin is not None:
                message = "source path escapes its committed root"
                self.pin_probe_errors.setdefault(value, message)
                raise ValueError(message)
            if value == "." or value in self.pins:
                raise ValueError("source path escapes its committed root")
            return str(PurePosixPath(value).parent)

        def resolve(node, stack=()):
            if len(stack) > 8:
                raise ValueError("source-path expansion limit exceeded")
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and len(node.value) <= MAX_LITERAL:
                return literal_path(node.value, cwd), False
            if isinstance(node, ast.Name):
                if node.id == "__file__":
                    return path, True
                if node.id in stack:
                    raise ValueError("recursive source-path binding")
                bindings = self.proof_bindings(node.id, nodes)
                if len(bindings) != 1 or not isinstance(bindings[0], ast.Name):
                    raise ValueError("ambiguous source-path binding")
                definition = parents.get(bindings[0])
                if (not isinstance(definition, (ast.Assign, ast.AnnAssign)) or definition.value is None
                        or not isinstance(parents.get(definition), ast.Module)
                        or isinstance(definition, ast.Assign) and len(definition.targets) != 1
                        or definition.lineno >= getattr(expression, "lineno", 0)):
                    raise ValueError("unsupported source-path binding")
                # The immutable path may be consumed, but not rebound via an
                # attribute/subscript write through the selected name.
                for entry in nodes:
                    if isinstance(entry, (ast.Attribute, ast.Subscript)) and isinstance(entry.ctx, (ast.Store, ast.Del)):
                        base = entry.value
                        while isinstance(base, (ast.Attribute, ast.Subscript)):
                            base = base.value
                        if isinstance(base, ast.Name) and base.id == node.id:
                            raise ValueError("mutated source-path binding")
                return resolve(definition.value, (*stack, node.id))
            if isinstance(node, ast.Call) and not node.keywords:
                if len(node.args) == 1 and (factory(node.func) or native_str(node.func)):
                    return resolve(node.args[0], stack)
                if (isinstance(node.func, ast.Attribute) and node.func.attr == "with_name"
                        and len(node.args) == 1 and isinstance(node.args[0], ast.Constant)
                        and isinstance(node.args[0].value, str)):
                    name = node.args[0].value
                    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", name) or len(name) > MAX_LITERAL:
                        raise ValueError("unsupported source-relative sibling name")
                    value, anchored = resolve(node.func.value, stack)
                    if anchored:
                        return literal_path(name, source_parent(value)), True
                if (not node.args and isinstance(node.func, ast.Attribute) and node.func.attr == "resolve"):
                    value, anchored = resolve(node.func.value, stack)
                    if anchored:
                        builds_root = allow_builds_catalog and value == BUILDS_ROOT and self.builds_pin is not None
                        if value in self.items and value not in self.pins and not builds_root and not self.regular(value):
                            raise ValueError("unsafe resolved source-path component")
                        return value, True
            if isinstance(node, ast.Attribute) and node.attr == "parent":
                value, anchored = resolve(node.value, stack)
                if anchored and value != ".":
                    return source_parent(value), True
            if (isinstance(node, ast.Subscript) and isinstance(node.value, ast.Attribute) and node.value.attr == "parents"
                    and isinstance(node.slice, ast.Constant) and type(node.slice.value) is int and 0 <= node.slice.value <= 8):
                value, anchored = resolve(node.value.value, stack)
                if anchored:
                    for _ in range(node.slice.value + 1):
                        value = source_parent(value)
                    return value, True
            if (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div)
                    and isinstance(node.right, ast.Constant) and isinstance(node.right.value, str)
                    and len(node.right.value) <= MAX_LITERAL):
                value, anchored = resolve(node.left, stack)
                if anchored:
                    return literal_path(node.right.value, value), True
            raise ValueError("unresolved source-relative Python path")

        value, anchored = resolve(expression)
        if not anchored:
            raise ValueError("Python path lacks a committed source anchor")
        # Callers distinguish scripts from working/import directories and check
        # the final component; literal_path already checked traversed prefixes.
        return value

    def type_name(self, call, parents, nodes):
        """A builtin type(VALUE).__name__ read: a string, which cannot change a class or a binding."""
        access = parents.get(call)
        return (len(call.args) == 1 and not call.keywords and not isinstance(call.args[0], ast.Starred)
                and isinstance(access, ast.Attribute) and access.value is call and access.attr == "__name__"
                and isinstance(access.ctx, ast.Load) and self.unshadowed("type", nodes))

    def reflective(self, node, parents, names):
        """A process/import API reached other than by a direct call is unmodeled."""
        parent = parents.get(node)
        candidates = names(ast.unparse(node))
        if (isinstance(parent, ast.Call) and parent.func is node
                and candidates & {"__import__", "builtins.__import__"}):
            return
        if any(".__" in candidate and (candidate.split(".__", 1)[0] in PROCESS_MODULES
                                       or reflective_api(candidate.split(".__", 1)[0]))
               for candidate in candidates):
            raise DeliveryError("unsupported reflective use of a process/import API")
        if isinstance(parent, ast.Attribute) and parent.value is node:
            return
        if not any(reflective_api(c) or c in PROCESS_MODULES for c in candidates):
            return
        if isinstance(parent, ast.Call) and parent.func is node:
            return
        if isinstance(parent, (ast.Expr, ast.Compare)) or self.annotation(node, parents):
            return
        if isinstance(parent, (ast.Assign, ast.AnnAssign)) and parent.value is node:
            # A plain name alias is resolved statically; an attribute,
            # class-body, tuple or other store is not.
            targets = parent.targets if isinstance(parent, ast.Assign) else [parent.target]
            if all(isinstance(target, ast.Name) for target in targets) and not isinstance(
                    parents.get(parent), ast.ClassDef):
                return
        if isinstance(parent, ast.Call) and node in parent.args:
            callee = names(ast.unparse(parent.func))
            if callee & BENIGN:
                return
            if "getattr" in callee and parent.args[0] is node:
                attribute = parent.args[1] if len(parent.args) > 1 else None
                if (isinstance(attribute, ast.Constant) and isinstance(attribute.value, str)
                        and not attribute.value.startswith("__")
                        and not any(reflective_api(c + "." + attribute.value) or c + "." + attribute.value
                                    in PROCESS_MODULES for c in candidates)):
                    return
                raise DeliveryError("unsupported reflective getattr of a process/import API")
        raise DeliveryError("unsupported reflective use of a process/import API: " + clean(sorted(candidates)[0]))

    def proof_memo(self, nodes, key, compute):
        """Memoize a linear whole-source proof for one parsed module."""
        entry = self.proof_cache.get((id(nodes), key))
        if entry is not None and entry[0] is nodes:
            return entry[1]
        if len(self.proof_cache) > 256:
            self.proof_cache.clear()
        value = compute()
        self.proof_cache[(id(nodes), key)] = (nodes, value)
        return value

    def unshadowed(self, name, nodes):
        """A builtin name that the module never binds, imports or declares."""
        return self.proof_memo(nodes, ("builtin", name), lambda: not self.proof_bindings(name, nodes))

    @staticmethod
    def scope_of(node, parents):
        """The nearest enclosing scope (function, lambda, class, comprehension or module)."""
        current = parents.get(node)
        while current is not None and not isinstance(current, SCOPES):
            current = parents.get(current)
        return current

    def resolving_scope(self, name, anchor, parents, nodes):
        """The function, comprehension or module scope that a read of the name at anchor resolves to.

        Class bodies are skipped as Python does for code nested in them; a read
        directly in a class body, or a global or nonlocal declaration of the
        name anywhere in the source, refuses the proof.
        """
        if self.proof_memo(nodes, ("declared", name), lambda: any(
                isinstance(entry, (ast.Global, ast.Nonlocal)) and name in entry.names for entry in nodes)):
            return None
        owners = self.proof_memo(nodes, ("owners", name), lambda: {
            id(self.scope_of(entry, parents)) for entry in self.proof_bindings(name, nodes)})
        scope = self.scope_of(anchor, parents)
        if isinstance(scope, ast.ClassDef):
            return None
        while scope is not None:
            if not isinstance(scope, ast.ClassDef) and id(scope) in owners:
                return scope
            scope = self.scope_of(scope, parents)
        return None

    def owning_scope(self, name, anchor, parents, nodes):
        """(scope, its nodes, its own bindings of the name) for the read at anchor."""
        scope = self.resolving_scope(name, anchor, parents, nodes)
        if scope is None:
            return None, [], []
        walk = nodes if isinstance(scope, ast.Module) else list(ast.walk(scope))
        return scope, walk, [entry for entry in self.proof_bindings(name, walk) if self.scope_of(entry, parents) is scope]

    def scope_reads(self, name, scope, walk, parents, nodes):
        """Every Name node in walk that resolves to the scope's own binding of name."""
        return [entry for entry in walk if isinstance(entry, ast.Name) and entry.id == name
                and self.resolving_scope(name, entry, parents, nodes) is scope]

    def proof_module(self, name, module, anchor, nodes, parents):
        """A standard module bound once by a plain import, at module level or in the reading scope.

        The module object is shared, so no binding of the name anywhere in the
        source may write through it or pass it on.
        """
        if self.proof_import(name, module, nodes, parents):
            return True
        scope, _, bindings = self.owning_scope(name, anchor, parents, nodes)
        if (scope is None or len(bindings) != 1 or not isinstance(bindings[0], ast.alias)
                or bindings[0].name != module or (bindings[0].asname or bindings[0].name) != name
                or not isinstance(parents.get(bindings[0]), ast.Import)):
            return False

        def base(entry):
            while isinstance(entry, (ast.Attribute, ast.Subscript)):
                entry = entry.value
            return entry.id if isinstance(entry, ast.Name) else None
        return not any(
            isinstance(entry, (ast.Attribute, ast.Subscript)) and isinstance(entry.ctx, (ast.Store, ast.Del)) and base(entry) == name
            or isinstance(entry, ast.Name) and isinstance(entry.ctx, ast.Load) and entry.id == name
            and (not isinstance(parents.get(entry), ast.Attribute) or parents[entry].value is not entry)
            for entry in nodes)

    @staticmethod
    def environment_key(key, protected_process_prefixes, *, literal_value):
        """A variable that selects no interpreter, module, tool or SDK location."""
        if not isinstance(key, str) or not key:
            return False
        upper = key.upper()
        if upper in SAFE_GIT_ENV_KEYS and literal_value:
            return True
        if upper in SAFE_DOTNET_LITERAL_ENV_KEYS and literal_value:
            return True
        if upper in SAFE_DOTNET_DATA_ENV_KEYS:
            return True
        if upper in ENVIRONMENT_PROTECTED or upper.startswith((*ENVIRONMENT_PROTECTED_PREFIXES, *protected_process_prefixes)):
            return False
        # Home and configuration roots select user site and tool locations; keep them literal.
        return literal_value or upper not in ENVIRONMENT_LOCATIONS

    def parse_python_source(self, target_path):
        """Parse and cache a committed regular Python module for cross-module static proofs."""
        if target_path in self.parsed_python:
            return self.parsed_python[target_path]
        if not self.regular(target_path):
            self.parsed_python[target_path] = None
            return None
        try:
            text = (self.files[target_path]["text"] if target_path in self.files
                    else self.blob(target_path).decode("utf-8-sig"))
            tree = ast.parse(text.removeprefix("\ufeff"))
        except (SyntaxError, ValueError, UnicodeError, RecursionError):
            self.parsed_python[target_path] = None
            return None
        nodes, parents = [], {}
        for index, node in enumerate(ast.walk(tree)):
            if index > MAX_PYTHON_PROOF_NODES * 16:
                self.parsed_python[target_path] = None
                return None
            nodes.append(node)
            for child in ast.iter_child_nodes(node):
                parents[child] = node
        aliases = {}
        for node in nodes:
            if isinstance(node, ast.Import):
                for item in node.names:
                    aliases.setdefault(item.asname or item.name, set()).add(item.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                for item in node.names:
                    aliases.setdefault(item.asname or item.name, set()).add(node.module + "." + item.name)

        def names(expression):
            head, dot, tail = expression.partition(".")
            if "[" in head:
                head, bracket, subscript = head.partition("[")
                suffix = bracket + subscript + (dot + tail if dot else "")
            else:
                suffix = dot + tail if dot else ""
            resolved = {target + suffix for target in aliases.get(head, {head})}
            return resolved | {target.removeprefix("builtins.") for target in resolved}

        assignments = [node for node in nodes if isinstance(node, (ast.Assign, ast.AnnAssign))]
        for _ in range(8):
            changed = False
            for node in assignments:
                if node.value is None or not isinstance(node.value, (ast.Name, ast.Attribute)):
                    continue
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                resolved = {candidate for candidate in names(ast.unparse(node.value))
                            if candidate.split(".", 1)[0] in {"subprocess", "importlib", "runpy", "sys", "site", "os",
                                                              "asyncio", "pty", "contextlib", "functools",
                                                              "builtins", "__builtins__"}}
                if not resolved:
                    continue
                for target in targets:
                    if isinstance(target, ast.Name):
                        binding = aliases.setdefault(target.id, set())
                        previous = len(binding)
                        binding.update(resolved)
                        changed |= len(binding) != previous
                        if len(binding) > 100:
                            self.parsed_python[target_path] = None
                            return None
            if not changed:
                break
        else:
            self.parsed_python[target_path] = None
            return None

        result = (tree, parents, nodes, names)
        self.parsed_python[target_path] = result
        return result

    def resolve_local_module(self, module, importer_path, cwd, roots, relative=0):
        """Resolve an unambiguous committed local Python module on the importer's search roots."""
        if not isinstance(module, str) or not MODULE.fullmatch(module) or not importer_path:
            return None
        parent = str(PurePosixPath(importer_path).parent)
        import_roots = roots if roots is not None else (parent,)
        if relative:
            for _ in range(relative - 1):
                if parent in {".", ""}:
                    return None
                parent = str(PurePosixPath(parent).parent)
            search_roots = (parent,)
        else:
            search_roots = tuple(dict.fromkeys((*import_roots, parent, cwd or ".", ".")))
        found = []
        for root in search_roots:
            stem = posixpath.normpath(posixpath.join(root, module.replace(".", "/")))
            if stem == ".." or stem.startswith("../"):
                continue
            try:
                self.import_path(stem)
            except DeliveryError:
                return None
            for candidate in (stem + ".py", stem + "/__init__.py"):
                if candidate in self.items and candidate not in found:
                    found.append(candidate)
        if len(found) != 1 or not self.regular(found[0]):
            return None
        return found[0]

    @staticmethod
    def scope_reads_safe(name, scope, walk, nodes, parents=None):
        """scope_reads is sound when name has no Global/Nonlocal and is not directly in a nested ClassDef body."""
        if any(isinstance(entry, (ast.Global, ast.Nonlocal)) and name in entry.names for entry in nodes):
            return False
        if parents is not None:
            return not any(isinstance(entry, ast.Name) and entry.id == name
                           and isinstance(Discovery.scope_of(entry, parents), ast.ClassDef)
                           for entry in walk)
        return not any(isinstance(entry, ast.ClassDef) and entry is not scope for entry in walk)

    def literal_string_set(self, expression, parents, nodes, *, path=None, line=None, exports=None):
        """A non-empty literal set/frozenset/tuple/list of strings, inline or via a read-only binding."""
        def literal_collection(node):
            if isinstance(node, (ast.Set, ast.Tuple, ast.List)):
                return bool(node.elts) and all(
                    isinstance(item, ast.Constant) and isinstance(item.value, str) and item.value for item in node.elts)
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in {"frozenset", "set"} and len(node.args) == 1 and not node.keywords
                    and self.unshadowed(node.func.id, nodes)):
                return literal_collection(node.args[0])
            return False

        if literal_collection(expression):
            return True
        if not (isinstance(expression, ast.Name) and isinstance(expression.ctx, ast.Load)):
            return False
        if not self.proof_namespace_safe(nodes):
            return False
        scope, walk, bindings = self.owning_scope(expression.id, expression, parents, nodes)
        if (scope is None or len(walk) > MAX_PYTHON_PROOF_NODES or len(bindings) != 1
                or not isinstance(bindings[0], ast.Name)
                or not self.scope_reads_safe(expression.id, scope, walk, nodes)):
            return False
        definition = parents.get(bindings[0])
        targets = (definition.targets if isinstance(definition, ast.Assign)
                   else [definition.target] if isinstance(definition, ast.AnnAssign) else [])
        if len(targets) != 1 or targets[0] is not bindings[0] or definition.value is None:
            return False
        if not literal_collection(definition.value):
            return False
        if isinstance(scope, ast.Module):
            immutable = (isinstance(definition.value, ast.Tuple)
                         or isinstance(definition.value, ast.Call) and isinstance(definition.value.func, ast.Name)
                         and definition.value.func.id == "frozenset")
            if not immutable:
                return False
        for read in self.scope_reads(expression.id, scope, walk, parents, nodes):
            if read is bindings[0]:
                continue
            parent = parents.get(read)
            if not (isinstance(parent, ast.Compare) and len(parent.ops) == 1
                    and len(parent.comparators) == 1 and parent.comparators[0] is read
                    and isinstance(parent.ops[0], (ast.In, ast.NotIn))):
                return False
        if isinstance(scope, ast.Module):
            if exports is not None:
                exports.append(("module-level environment allowlist", expression.id))
            elif path is not None and line is not None:
                self.exported_proofs.append((path, line, "module-level environment allowlist", self.window == path,
                                             expression.id))
            else:
                return False
        return True

    def environment_dict_comp(self, value, names, parents, nodes, *, path=None, line=None, exports=None, prefixes=()):
        """('git_strip' | 'allowlist' | 'denylist', source) for safe os.environ.items() dict comprehensions."""
        if (not isinstance(value, ast.DictComp) or not isinstance(value.key, ast.Name)
                or not isinstance(value.value, ast.Name) or value.key.id == value.value.id
                or len(value.generators) != 1):
            return None
        generator = value.generators[0]
        if (generator.is_async or len(generator.ifs) != 1 or not isinstance(generator.target, ast.Tuple)
                or len(generator.target.elts) != 2
                or not all(isinstance(item, ast.Name) for item in generator.target.elts)
                or generator.target.elts[0].id != value.key.id or generator.target.elts[1].id != value.value.id):
            return None
        iterate = generator.iter
        if not (isinstance(iterate, ast.Call) and not iterate.args and not iterate.keywords
                and isinstance(iterate.func, ast.Attribute) and iterate.func.attr == "items"):
            return None
        source = self.environment_source(iterate.func.value, names)
        if source is None:
            return None
        condition = generator.ifs[0]
        if (isinstance(condition, ast.UnaryOp) and isinstance(condition.op, ast.Not)
                and isinstance(condition.operand, ast.Call) and len(condition.operand.args) == 1
                and not condition.operand.keywords
                and isinstance(condition.operand.func, ast.Attribute)
                and condition.operand.func.attr == "startswith"
                and isinstance(condition.operand.func.value, ast.Call)
                and not condition.operand.func.value.args and not condition.operand.func.value.keywords
                and isinstance(condition.operand.func.value.func, ast.Attribute)
                and isinstance(condition.operand.func.value.func.value, ast.Name)
                and condition.operand.func.value.func.value.id == value.key.id
                and isinstance(condition.operand.args[0], ast.Constant)):
            case_method = condition.operand.func.value.func.attr
            prefix = condition.operand.args[0].value
            if (case_method == "upper" and prefix == "GIT_") or (case_method == "lower" and prefix == "git_"):
                return "git_strip", source
        if (isinstance(condition, ast.Compare) and isinstance(condition.left, ast.Name)
                and condition.left.id == value.key.id and len(condition.ops) == 1
                and isinstance(condition.ops[0], ast.In) and len(condition.comparators) == 1
                and self.literal_string_set(condition.comparators[0], parents, nodes,
                                            path=path, line=line, exports=exports)):
            return "allowlist", source
        # Safe denylist comprehension: `k != "SAFE"` / `k.lower() not in ("safe1", "safe2")`.
        if isinstance(condition, ast.Compare) and len(condition.ops) == 1 and len(condition.comparators) == 1:
            left = condition.left
            key_match = (isinstance(left, ast.Name) and left.id == value.key.id) or (
                isinstance(left, ast.Call) and not left.args and not left.keywords
                and isinstance(left.func, ast.Attribute) and left.func.attr in {"lower", "upper", "casefold"}
                and isinstance(left.func.value, ast.Name) and left.func.value.id == value.key.id)
            if key_match:
                op, comp = condition.ops[0], condition.comparators[0]
                excluded = None
                if isinstance(op, ast.NotEq) and isinstance(comp, ast.Constant) and isinstance(comp.value, str):
                    excluded = [comp.value]
                elif isinstance(op, ast.NotIn):
                    if isinstance(comp, (ast.Tuple, ast.List, ast.Set)) and comp.elts:
                        if all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in comp.elts):
                            excluded = [e.value for e in comp.elts]
                    elif isinstance(comp, ast.Name) and isinstance(comp.ctx, ast.Load):
                        scope, _, binds = self.owning_scope(comp.id, comp, parents, nodes)
                        if (scope is not None and len(binds) == 1 and isinstance(binds[0], ast.Name)):
                            defn = parents.get(binds[0])
                            if (isinstance(defn, ast.Assign) and len(defn.targets) == 1 and defn.targets[0] is binds[0]
                                    and isinstance(defn.value, ast.Tuple) and defn.value.elts
                                    and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in defn.value.elts)):
                                excluded = [e.value for e in defn.value.elts]
                                if isinstance(scope, ast.Module) and exports is not None:
                                    exports.append(("module-level environment denylist", comp.id))
                if excluded and all(self.environment_key(k, prefixes, literal_value=True) for k in excluded):
                    return "denylist", source
        return None

    def safe_git_env_expr(self, value, names, parents, nodes, local_git_strips=None):
        """Prove a dict stripping GIT_* and setting only SAFE_GIT_ENV_KEYS with literal strings."""
        local_git_strips = local_git_strips or {}

        def base_source(expr):
            if isinstance(expr, ast.Name) and expr.id in local_git_strips:
                return local_git_strips[expr.id]
            comp = self.environment_dict_comp(expr, names, parents, nodes)
            return comp[1] if comp is not None and comp[0] == "git_strip" else None

        def safe_pairs(pairs):
            return all(isinstance(key, str) and key.upper() in SAFE_GIT_ENV_KEYS
                       and isinstance(item, ast.Constant) and isinstance(item.value, str) for key, item in pairs)

        source = base_source(value)
        if source is not None:
            return self.environment_source_proved(source, names, parents, nodes)
        if isinstance(value, ast.BinOp) and isinstance(value.op, ast.BitOr) and isinstance(value.right, ast.Dict):
            source = base_source(value.left)
            if (source is not None and all(isinstance(key, ast.Constant) and isinstance(key.value, str)
                                           for key in value.right.keys)):
                pairs = [(key.value, item) for key, item in zip(value.right.keys, value.right.values)]
                return safe_pairs(pairs) and self.environment_source_proved(source, names, parents, nodes)
        if (isinstance(value, ast.Call) and isinstance(value.func, ast.Name) and value.func.id == "dict"
                and len(value.args) == 1 and all(keyword.arg is not None for keyword in value.keywords)
                and self.unshadowed("dict", nodes)):
            source = base_source(value.args[0])
            if source is not None:
                pairs = [(keyword.arg, keyword.value) for keyword in value.keywords]
                return safe_pairs(pairs) and self.environment_source_proved(source, names, parents, nodes)
        if isinstance(value, ast.Dict) and value.keys and value.keys[0] is None:
            source = base_source(value.values[0])
            if (source is not None and all(isinstance(key, ast.Constant) and isinstance(key.value, str)
                                           for key in value.keys[1:])):
                pairs = [(key.value, item) for key, item in zip(value.keys[1:], value.values[1:])]
                return safe_pairs(pairs) and self.environment_source_proved(source, names, parents, nodes)
        return False

    def safe_env_helper_function(self, function, names, parents, nodes, *, path=None, line=None, exports=None,
                                 prefixes=()):
        """'git_safe', 'allowlist' or 'copy' for a zero-arg undecorated module helper returning a safe env."""
        if (not isinstance(function, ast.FunctionDef) or function.decorator_list
                or not isinstance(parents.get(function), ast.Module)
                or function.args.posonlyargs or function.args.args or function.args.kwonlyargs
                or function.args.vararg is not None or function.args.kwarg is not None):
            return None
        if not self.proof_namespace_safe(nodes) or len(self.proof_bindings(function.name, nodes)) != 1:
            return None
        body = list(function.body)
        if (body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
                and isinstance(body[0].value.value, str)):
            body = body[1:]
        if len(body) == 1 and isinstance(body[0], ast.Return) and body[0].value is not None:
            if self.safe_git_env_expr(body[0].value, names, parents, nodes):
                return "git_safe"
            comp = self.environment_dict_comp(body[0].value, names, parents, nodes,
                                              path=path, line=line, exports=exports, prefixes=prefixes)
            if comp is not None and comp[0] in {"allowlist", "denylist"} and self.environment_source_proved(comp[1], names, parents, nodes):
                return "allowlist" if comp[0] == "allowlist" else "copy"
            copy = self.environment_copy(body[0].value, names, nodes)
            if copy is not None and self.environment_additions(copy, lambda _: False, names, parents, nodes, prefixes):
                return "copy"
            return None
        if (len(body) == 2 and isinstance(body[0], ast.Assign) and len(body[0].targets) == 1
                and isinstance(body[0].targets[0], ast.Name)
                and isinstance(body[1], ast.Return) and body[1].value is not None):
            comp = self.environment_dict_comp(body[0].value, names, parents, nodes)
            if comp is not None and comp[0] == "git_strip":
                if self.safe_git_env_expr(body[1].value, names, parents, nodes, {body[0].targets[0].id: comp[1]}):
                    return "git_safe"
        # General local os.environ copy helper: `env = os.environ.copy(); ...; return env`.
        if (body and isinstance(body[-1], ast.Return) and isinstance(body[-1].value, ast.Name)
                and isinstance(body[0], ast.Assign) and len(body[0].targets) == 1
                and isinstance(body[0].targets[0], ast.Name) and body[0].targets[0].id == body[-1].value.id):
            var_name = body[-1].value.id
            walk = list(ast.walk(function))
            if len(walk) <= MAX_PYTHON_PROOF_NODES and self.scope_reads_safe(var_name, function, walk, nodes):
                binds = [b for b in self.proof_bindings(var_name, walk) if self.scope_of(b, parents) is function]
                copy = self.environment_copy(body[0].value, names, nodes)
                if len(binds) == 1 and binds[0] is body[0].targets[0] and copy is not None:
                    def carrier(entry):
                        return isinstance(entry, ast.Name) and entry.id == var_name
                    if (self.environment_additions(copy, carrier, names, parents, nodes, prefixes)
                            and all(self.environment_use(entry, carrier, names, parents, nodes, prefixes, 0)
                                    for entry in self.scope_reads(var_name, function, walk, parents, nodes)
                                    if entry is not binds[0] and entry is not body[-1].value)):
                        return "copy"
        return None

    def resolve_env_helper_call(self, value, names, parents, nodes, path, cwd, roots, *, line=None, exports=None,
                                prefixes=()):
        """(kind, def_path, func_name) for a zero-arg call to a local or imported safe env helper."""
        if not (isinstance(value, ast.Call) and not value.args and not value.keywords):
            return None
        if not self.proof_namespace_safe(nodes):
            return None
        if isinstance(value.func, ast.Name):
            bindings = self.proof_bindings(value.func.id, nodes)
            if len(bindings) != 1:
                return None
            binding = bindings[0]
            if isinstance(binding, ast.FunctionDef):
                kind = self.safe_env_helper_function(binding, names, parents, nodes,
                                                     path=path, line=line, exports=exports, prefixes=prefixes)
                return (kind, path, binding.name) if kind else None
            if isinstance(binding, ast.alias):
                declaration = parents.get(binding)
                if (isinstance(declaration, ast.ImportFrom) and declaration.module
                        and isinstance(parents.get(declaration), ast.Module)):
                    target = self.resolve_local_module(declaration.module, path, cwd, roots, declaration.level)
                    parsed = self.parse_python_source(target) if target else None
                    if parsed is None:
                        return None
                    _, t_parents, t_nodes, t_names = parsed
                    t_bindings = self.proof_bindings(binding.name, t_nodes)
                    if len(t_bindings) == 1 and isinstance(t_bindings[0], ast.FunctionDef):
                        kind = self.safe_env_helper_function(t_bindings[0], t_names, t_parents, t_nodes,
                                                             path=target, line=t_bindings[0].lineno, prefixes=prefixes)
                        return (kind, target, binding.name) if kind else None
            return None
        if isinstance(value.func, ast.Attribute) and isinstance(value.func.value, ast.Name):
            bindings = self.proof_bindings(value.func.value.id, nodes)
            if len(bindings) == 1 and isinstance(bindings[0], ast.alias):
                declaration = parents.get(bindings[0])
                if (isinstance(declaration, ast.Import) and isinstance(parents.get(declaration), ast.Module)
                        and not (bindings[0].asname is None and "." in bindings[0].name)):
                    target = self.resolve_local_module(bindings[0].name, path, cwd, roots)
                    parsed = self.parse_python_source(target) if target else None
                    if parsed is None:
                        return None
                    _, t_parents, t_nodes, t_names = parsed
                    t_bindings = self.proof_bindings(value.func.attr, t_nodes)
                    if len(t_bindings) == 1 and isinstance(t_bindings[0], ast.FunctionDef):
                        kind = self.safe_env_helper_function(t_bindings[0], t_names, t_parents, t_nodes,
                                                             path=target, line=t_bindings[0].lineno, prefixes=prefixes)
                        return (kind, target, value.func.attr) if kind else None
        return None

    @staticmethod
    def environment_prefix(prefix, protected_process_prefixes):
        """A removal prefix that cannot cover a protected variable."""
        prefixes = (*ENVIRONMENT_PROTECTED_PREFIXES, *protected_process_prefixes)
        return (Discovery.environment_key(prefix, protected_process_prefixes, literal_value=True)
                and not any(key.startswith(prefix.upper()) for key in ENVIRONMENT_PROTECTED)
                and not any(key.startswith(prefix.upper()) or prefix.upper().startswith(key) for key in prefixes))

    def environment_data(self, expression, carrier, nodes):
        """A value built only from names, reads, literals, f-strings, +, / and %, builtin str, and .read_text()."""
        for entry in ast.walk(expression):
            if carrier(entry):
                return False
            if isinstance(entry, ast.Call):
                is_str = (isinstance(entry.func, ast.Name) and entry.func.id == "str" and len(entry.args) <= 1
                          and not entry.keywords and self.unshadowed("str", nodes))
                is_read_text = (isinstance(entry.func, ast.Attribute) and entry.func.attr == "read_text"
                                and not entry.args
                                and all(kw.arg in {"encoding", "errors"} for kw in entry.keywords))
                if not (is_str or is_read_text):
                    return False
            elif isinstance(entry, ast.BinOp):
                if not isinstance(entry.op, (ast.Add, ast.Div, ast.Mod)):
                    return False
            elif not isinstance(entry, (ast.Constant, ast.Name, ast.Attribute, ast.Subscript, ast.JoinedStr,
                                        ast.FormattedValue, ast.Load, ast.Add, ast.Div, ast.Mod, ast.keyword)):
                return False
            if isinstance(entry, ast.Starred):
                return False
        return True

    def environment_source(self, expression, names):
        """The root name of a proved os.environ expression."""
        if names(ast.unparse(expression)) != {"os.environ"}:
            return None
        source = expression
        while isinstance(source, ast.Attribute):
            source = source.value
        return source.id if isinstance(source, ast.Name) else None

    def environment_copy(self, value, names, nodes):
        """(source, additions) for os.environ.copy(), dict(os.environ, ...) or {**os.environ, ...}."""
        if (isinstance(value, ast.Call) and not value.args and not value.keywords
                and isinstance(value.func, ast.Attribute) and value.func.attr == "copy"):
            source = self.environment_source(value.func.value, names)
            return (source, []) if source else None
        if (isinstance(value, ast.Call) and isinstance(value.func, ast.Name) and value.func.id == "dict"
                and len(value.args) == 1 and all(keyword.arg is not None for keyword in value.keywords)
                and self.unshadowed("dict", nodes)):
            source = self.environment_source(value.args[0], names)
            return (source, [(keyword.arg, keyword.value) for keyword in value.keywords]) if source else None
        if isinstance(value, ast.Dict) and value.keys and value.keys[0] is None:
            source = self.environment_source(value.values[0], names)
            if source is None or not all(isinstance(key, ast.Constant) and isinstance(key.value, str)
                                         for key in value.keys[1:]):
                return None
            return source, [(key.value, item) for key, item in zip(value.keys[1:], value.values[1:])]
        return None

    def mock_patch(self, nodes, parents):
        """Module-level bindings of unittest.mock.patch or unittest.mock, used only to call patch/methods."""
        def compute():
            if any(PurePosixPath(item).name == "unittest.py" or item == "unittest" or item.startswith("unittest/")
                   or "/unittest/" in item or item.endswith("/unittest") for item in self.items):
                return None, None
            patch_name, mock_name = None, None
            for entry in nodes:
                if (isinstance(entry, ast.ImportFrom) and entry.module == "unittest.mock" and not entry.level
                        and isinstance(parents.get(entry), ast.Module)):
                    for item in entry.names:
                        name = item.asname or item.name
                        if item.name != "patch" or len(self.proof_bindings(name, nodes)) != 1:
                            continue
                        if all(not (isinstance(use, ast.Name) and use.id == name) or isinstance(use.ctx, ast.Load) and (
                                isinstance(parents.get(use), ast.Attribute) and parents[use].value is use
                                and not isinstance(parents[use].ctx, (ast.Store, ast.Del))
                                or isinstance(parents.get(use), ast.Call) and parents[use].func is use)
                               for use in nodes):
                            patch_name = name
                elif (isinstance(entry, ast.ImportFrom) and entry.module == "unittest" and not entry.level
                      and isinstance(parents.get(entry), ast.Module)):
                    for item in entry.names:
                        name = item.asname or item.name
                        if item.name != "mock" or len(self.proof_bindings(name, nodes)) != 1:
                            continue
                        if all(not (isinstance(use, ast.Name) and use.id == name) or isinstance(use.ctx, ast.Load) and (
                                isinstance(parents.get(use), ast.Attribute) and parents[use].value is use
                                and not isinstance(parents[use].ctx, (ast.Store, ast.Del)))
                               for use in nodes):
                            mock_name = name
            return patch_name, mock_name
        return self.proof_memo(nodes, "mock.patch", compute)

    def environment_source_proved(self, source_name, names, parents, nodes):
        """os.environ is never replaced, privately accessed or passed to unknown code in this source."""
        def compute():
            if len(self.proof_bindings(source_name, nodes)) != 1:
                return False
            patch, mock_mod = self.mock_patch(nodes, parents)

            def read(entry):
                access = parents.get(entry)
                call = parents.get(access)
                if (isinstance(access, ast.Attribute) and access.value is entry
                        and access.attr in {"copy", "get", "items", "keys", "values"}
                        and isinstance(call, ast.Call) and call.func is access):
                    return True
                if isinstance(access, ast.Subscript) and access.value is entry and isinstance(access.ctx, ast.Load):
                    return True
                if (isinstance(access, ast.Compare) and any(item is entry for item in access.comparators)
                        and all(isinstance(operator, (ast.In, ast.NotIn)) for operator in access.ops)):
                    return True
                if isinstance(access, (ast.For, ast.comprehension)) and access.iter is entry:
                    return True
                if isinstance(access, ast.Dict) and any(key is None and item is entry
                                                        for key, item in zip(access.keys, access.values)):
                    return True
                if isinstance(access, ast.Call) and access.args[:1] == [entry]:
                    if isinstance(access.func, ast.Name) and access.func.id == "dict" and self.unshadowed("dict", nodes):
                        return True
                    # patch.dict / mock.patch.dict changes and restores the mapping through its public API.
                    if (patch and isinstance(access.func, ast.Attribute) and access.func.attr == "dict"
                            and isinstance(access.func.value, ast.Name) and access.func.value.id == patch):
                        return True
                    if (mock_mod and isinstance(access.func, ast.Attribute) and access.func.attr == "dict"
                            and isinstance(access.func.value, ast.Attribute) and access.func.value.attr == "patch"
                            and isinstance(access.func.value.value, ast.Name) and access.func.value.value.id == mock_mod):
                        return True
                return False

            imported = False
            for entry in nodes:
                if isinstance(entry, ast.Import):
                    for item in entry.names:
                        if (item.asname or item.name) == source_name:
                            if item.name != "os":
                                return False
                            imported = True
                elif isinstance(entry, ast.ImportFrom):
                    for item in entry.names:
                        if (item.asname or item.name) == source_name:
                            if entry.module != "os" or item.name != "environ" or entry.level:
                                return False
                            imported = True
                elif ((isinstance(entry, ast.Name) and isinstance(entry.ctx, (ast.Store, ast.Del)) and entry.id == source_name)
                      or (isinstance(entry, ast.arg) and entry.arg == source_name)
                      or (isinstance(entry, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and entry.name == source_name)):
                    return False
                elif isinstance(entry, (ast.Attribute, ast.Subscript)) and isinstance(entry.ctx, (ast.Store, ast.Del)):
                    if any(candidate == "os.environ" or candidate.startswith("os.environ.")
                           or candidate.startswith("os.environ[")
                           or candidate == "os.devnull" for candidate in names(ast.unparse(entry))):
                        return False
                elif isinstance(entry, (ast.Name, ast.Attribute)) and isinstance(entry.ctx, ast.Load):
                    if names(ast.unparse(entry)) == {"os.environ"} and not read(entry):
                        return False
                elif isinstance(entry, ast.Call):
                    # Neither the source module nor its mutable mapping may escape
                    # into an unknown callback.
                    if names(ast.unparse(entry.func)) & {"globals", "locals", "vars", "setattr", "delattr"}:
                        return False
                    for argument in [*entry.args, *(keyword.value for keyword in entry.keywords)]:
                        targets = names(ast.unparse(argument))
                        if "os" in targets or "os.environ" in targets and not read(argument):
                            return False
            return imported
        return self.proof_memo(nodes, ("environ", source_name), compute)

    def environment_literal_keys(self, expression, parents, nodes):
        """The literal names a key expression can take: a string, or a loop over literal strings/immutable tuple."""
        if isinstance(expression, ast.Constant) and isinstance(expression.value, str):
            return [expression.value]
        if not isinstance(expression, ast.Name):
            return None
        loop = self.environment_loop(expression, parents, nodes)
        if loop is None:
            return None
        seq = loop.iter
        if isinstance(seq, ast.Name) and isinstance(seq.ctx, ast.Load) and self.proof_namespace_safe(nodes):
            scope, walk, bindings = self.owning_scope(seq.id, seq, parents, nodes)
            if (isinstance(scope, ast.Module) and len(bindings) == 1 and isinstance(bindings[0], ast.Name)
                    and self.scope_reads_safe(seq.id, scope, walk, nodes, parents)):
                defn = parents.get(bindings[0])
                if (isinstance(defn, ast.Assign) and len(defn.targets) == 1 and defn.targets[0] is bindings[0]
                        and isinstance(defn.value, ast.Tuple) and defn.value.elts):
                    seq = defn.value
        if not isinstance(seq, (ast.Tuple, ast.List)) or not seq.elts or not all(
                isinstance(item, ast.Constant) and isinstance(item.value, str) for item in seq.elts):
            return None
        return [item.value for item in seq.elts]

    def environment_loop(self, name, parents, nodes):
        """The enclosing loop that alone binds a key name, within the same scope."""
        cursor = parents.get(name)
        while cursor is not None and not isinstance(cursor, SCOPES):
            if (isinstance(cursor, ast.For) and isinstance(cursor.target, ast.Name) and cursor.target.id == name.id
                    and not cursor.orelse):
                if (self.proof_bindings(name.id, list(ast.walk(cursor))) != [cursor.target]
                        or any(isinstance(entry, (ast.Global, ast.Nonlocal)) and name.id in entry.names for entry in nodes)):
                    return None
                return cursor
            cursor = parents.get(cursor)
        return None

    def environment_prefix_loop(self, key, statement, carrier, parents, nodes, prefixes):
        """for KEY in tuple(env) / list(env): if KEY.startswith(PREFIXES): env.pop(KEY) / del env[KEY]."""
        loop = self.environment_loop(key, parents, nodes) if isinstance(key, ast.Name) else None
        if loop is None:
            return False
        iterate = loop.iter
        if not (isinstance(iterate, ast.Call) and isinstance(iterate.func, ast.Name) and iterate.func.id in {"tuple", "list"}
                and len(iterate.args) == 1 and not iterate.keywords and carrier(iterate.args[0])
                and self.unshadowed(iterate.func.id, nodes)):
            return False
        if len(loop.body) != 1 or not isinstance(loop.body[0], ast.If) or loop.body[0].orelse:
            return False
        branch = loop.body[0]
        if branch.body != [statement]:
            return False
        test = branch.test
        if not (isinstance(test, ast.Call) and isinstance(test.func, ast.Attribute) and test.func.attr == "startswith"
                and isinstance(test.func.value, ast.Name) and test.func.value.id == key.id
                and len(test.args) == 1 and not test.keywords):
            return False
        values = test.args[0].elts if isinstance(test.args[0], ast.Tuple) else [test.args[0]]
        return bool(values) and all(isinstance(value, ast.Constant) and isinstance(value.value, str)
                                    and self.environment_prefix(value.value, prefixes) for value in values)

    def standard_env(self):
        """No tracked file can stand in for the env command that an unset prefix relies on."""
        return not any(posixpath.basename(item).lower() in {"env", "env.exe", "env.cmd", "env.bat", "env.com"}
                       for item in self.items)

    def argv_interpreter(self, elements, names):
        """Index of sys.executable in a literal argv: first, or right after a leading env unset prefix."""
        if not elements:
            return None
        if "sys.executable" in names(ast.unparse(elements[0])):
            return 0
        prefix = env_unsets([item.value if isinstance(item, ast.Constant) and isinstance(item.value, str) else None
                             for item in elements])
        if (prefix is not None and prefix[1] < len(elements)
                and "sys.executable" in names(ast.unparse(elements[prefix[1]]))):
            return prefix[1]
        return None

    @staticmethod
    def unset_operand(node, parents):
        """A literal that only the leading env unset prefix of an argv passed straight to a call reads."""
        sequence = parents.get(node)
        consumer = parents.get(sequence)
        if (not isinstance(sequence, (ast.List, ast.Tuple)) or not isinstance(consumer, ast.Call)
                or not consumer.args or consumer.args[0] is not sequence):
            return False
        prefix = env_unsets(sequences(sequence)[0])
        index = next(index for index, item in enumerate(sequence.elts) if item is node)
        return prefix is not None and 0 < index < prefix[1] < len(sequence.elts)

    @staticmethod
    def removal_statement(statement):
        """(receiver, key) for ENV.pop(KEY[, DEFAULT]) as a statement or del ENV[KEY]."""
        if (isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Call)
                and isinstance(statement.value.func, ast.Attribute) and statement.value.func.attr == "pop"
                and isinstance(statement.value.func.value, ast.Name) and not statement.value.keywords
                and 1 <= len(statement.value.args) <= 2):
            return statement.value.func.value, statement.value.args[0]
        if (isinstance(statement, ast.Delete) and len(statement.targets) == 1
                and isinstance(statement.targets[0], ast.Subscript) and isinstance(statement.targets[0].value, ast.Name)):
            return statement.targets[0].value, statement.targets[0].slice
        return None

    def local_environment_copy(self, name, parents, nodes, names):
        """The one assignment binding a local name to a proved os.environ copy, a plain dict, or None."""
        scope, _, bindings = self.owning_scope(name.id, name, parents, nodes)
        if scope is None or len(bindings) != 1 or not isinstance(bindings[0], ast.Name):
            return None
        definition = parents.get(bindings[0])
        targets = (definition.targets if isinstance(definition, ast.Assign)
                   else [definition.target] if isinstance(definition, ast.AnnAssign) else [])
        if len(targets) != 1 or targets[0] is not bindings[0] or definition.value is None:
            return None
        copy = self.environment_copy(definition.value, names, nodes)
        if copy is None or not self.environment_source_proved(copy[0], names, parents, nodes):
            return None
        return definition

    def private_github_env_override(self, node, parents, nodes, names):
        """A literal 'GITHUB_ENV' key that only overrides a private child path inside a local os.environ copy."""
        mapping = parents.get(node)
        if not isinstance(mapping, ast.Dict) or not any(k is node for k in mapping.keys):
            return False
        assign = parents.get(mapping)
        if not (isinstance(assign, ast.Assign) and len(assign.targets) == 1
                and isinstance(assign.targets[0], ast.Name)):
            return False
        copy = self.environment_copy(mapping, names, nodes)
        if copy is None or not self.environment_source_proved(copy[0], names, parents, nodes):
            return False
        idx = next(i for i, k in enumerate(mapping.keys) if k is node)
        val = mapping.values[idx]
        # Value must be private data (never reading os.environ or os.getenv).
        for entry in ast.walk(val):
            if isinstance(entry, (ast.Name, ast.Attribute)) and names(ast.unparse(entry)) & {"os.environ", "os.environb", "os.getenv"}:
                return False
        var = assign.targets[0]
        return self.local_environment_copy(var, parents, nodes, names) is assign

    def environment_removal_key(self, node, parents, nodes, names):
        """A literal key that only removes a variable from a local os.environ copy, discarding its value.

        The forms are ENV.pop(KEY[, DEFAULT]) as a statement, del ENV[KEY] and
        a loop over literal keys whose only statement is one of these with the
        loop name as its key. ENV is bound once to a proved copy, a plain dict,
        so the removal cannot read the value or reach the file it names.
        """
        container = parents.get(node)
        loop = parents.get(container)
        if isinstance(container, (ast.Tuple, ast.List)) and isinstance(loop, ast.For) and loop.iter is container:
            found = self.removal_statement(loop.body[0]) if len(loop.body) == 1 and not loop.orelse else None
            if (found is None or not isinstance(loop.target, ast.Name) or not isinstance(found[1], ast.Name)
                    or found[1].id != loop.target.id):
                return False
        else:
            # loop is the statement holding the call or subscript.
            found = self.removal_statement(loop) if loop is not None else None
            if found is None or found[1] is not node:
                return False
        return self.local_environment_copy(found[0], parents, nodes, names) is not None

    def removed_names(self, statement, carrier, nodes):
        """The literal variable names one statement in a copy's own block removes from it."""
        def removal(entry, key=None):
            found = self.removal_statement(entry)
            if found is None or found[0].id != carrier:
                return None
            if key is None:
                return found[1].value if isinstance(found[1], ast.Constant) and isinstance(found[1].value, str) else None
            return key if isinstance(found[1], ast.Name) and found[1].id == key else None
        single = removal(statement)
        if single is not None:
            return {single}
        if not isinstance(statement, ast.For) or statement.orelse or len(statement.body) != 1 or not isinstance(
                statement.target, ast.Name):
            return set()
        key, body = statement.target.id, statement.body[0]
        if isinstance(statement.iter, (ast.Tuple, ast.List)):
            if removal(body, key) is None or not all(
                    isinstance(item, ast.Constant) and isinstance(item.value, str) for item in statement.iter.elts):
                return set()
            return {item.value for item in statement.iter.elts}
        # for KEY in tuple(ENV) / list(ENV): if KEY.startswith(PREFIXES): remove KEY.
        iterate = statement.iter
        if not (isinstance(iterate, ast.Call) and isinstance(iterate.func, ast.Name) and iterate.func.id in {"tuple", "list"}
                and len(iterate.args) == 1 and not iterate.keywords and isinstance(iterate.args[0], ast.Name)
                and iterate.args[0].id == carrier and self.unshadowed(iterate.func.id, nodes)):
            return set()
        if not isinstance(body, ast.If) or body.orelse or len(body.body) != 1 or removal(body.body[0], key) is None:
            return set()
        test = body.test
        if not (isinstance(test, ast.Call) and isinstance(test.func, ast.Attribute) and test.func.attr == "startswith"
                and isinstance(test.func.value, ast.Name) and test.func.value.id == key
                and len(test.args) == 1 and not test.keywords):
            return set()
        values = test.args[0].elts if isinstance(test.args[0], ast.Tuple) else [test.args[0]]
        if not values or not all(isinstance(value, ast.Constant) and isinstance(value.value, str) for value in values):
            return set()
        return {name for name in WORKFLOW_FILES if name.startswith(tuple(value.value for value in values))}

    def environment_removals(self, value, parents, nodes, names):
        """The workflow command file variables that a proved local os.environ copy no longer holds at this read.

        The copy is a local name bound once. Each removal is a statement in the
        binding's own block, after the binding and before the statement that
        holds this read: ENV.pop(KEY[, DEFAULT]), del ENV[KEY], a loop over
        literal keys whose only statement is one of these, or the prefix loop
        over tuple(ENV). Every addition to a proved copy uses a literal key, so
        no literal anywhere in the source may name one of these variables except
        as such a removal key or an env unset operand.
        """
        if not isinstance(value, ast.Name) or not isinstance(value.ctx, ast.Load):
            return frozenset()
        definition = self.local_environment_copy(value, parents, nodes, names)
        holder = parents.get(definition) if definition is not None else None
        block = next((field for field in (getattr(holder, name, None) for name in ("body", "orelse", "finalbody"))
                      if isinstance(field, list) and any(statement is definition for statement in field)), None)
        if block is None:
            return frozenset()
        statement = value
        while statement is not None and not any(statement is item for item in block):
            statement = parents.get(statement)
        begin = next(index for index, item in enumerate(block) if item is definition)
        end = next((index for index, item in enumerate(block) if item is statement), None)
        if end is None or end <= begin:
            return frozenset()

        def only_removals():
            for entry in nodes:
                if isinstance(entry, ast.keyword) and entry.arg and entry.arg.upper() in WORKFLOW_FILES:
                    return False
                if (isinstance(entry, ast.Constant) and isinstance(entry.value, str)
                        and entry.value.upper() in WORKFLOW_FILES and not self.unset_operand(entry, parents)
                        and not self.environment_removal_key(entry, parents, nodes, names)):
                    return False
            return True
        if not self.proof_memo(nodes, "workflow-file-removals", only_removals):
            return frozenset()
        removed = set()
        for item in block[begin + 1:end]:
            removed |= self.removed_names(item, value.id, nodes)
        return frozenset(removed & WORKFLOW_FILES)

    def standard_process_call(self, call, names, parents, nodes):
        """A subprocess API call through the standard module, which reads but never changes its arguments."""
        if not isinstance(call, ast.Call) or not names(ast.unparse(call.func)) <= COMMAND_APIS:
            return False
        if self.proof_memo(nodes, "local-subprocess", lambda: any(
                item in {"subprocess.py", "subprocess/__init__.py"} or item.endswith(("/subprocess.py", "/subprocess/__init__.py"))
                for item in self.items)):
            return False
        function = call.func
        if isinstance(function, ast.Attribute) and isinstance(function.value, ast.Name):
            return self.proof_module(function.value.id, "subprocess", function.value, nodes, parents)
        if isinstance(function, ast.Name):
            bindings = self.proof_bindings(function.id, nodes)
            declaration = parents.get(bindings[0]) if len(bindings) == 1 else None
            return (isinstance(declaration, ast.ImportFrom) and declaration.module == "subprocess"
                    and not declaration.level and isinstance(parents.get(declaration), ast.Module))
        return False

    def environment_use(self, entry, carrier, names, parents, nodes, prefixes, depth, *,
                        readonly=False, path=None, cwd=".", roots=None, line=None):
        """One reference to a proved copy only reads it, consumes it or makes a literal safe-key change."""
        parent = parents.get(entry)

        def literal(value):
            return isinstance(value, ast.Constant) and isinstance(value.value, str)

        def addition(key, value):
            return (self.environment_key(key, prefixes, literal_value=literal(value))
                    and self.environment_data(value, carrier, nodes))

        def removal(keys):
            return bool(keys) and all(self.environment_key(key, prefixes, literal_value=True) for key in keys)

        # Read-only dict spread `{**env, ...}` or dict merge `env | {...}` does not mutate env.
        if not readonly and isinstance(parent, ast.Dict) and any(k is None and v is entry for k, v in zip(parent.keys, parent.values)):
            return True
        if not readonly and isinstance(parent, ast.BinOp) and isinstance(parent.op, ast.BitOr) and parent.left is entry and isinstance(parent.right, ast.Dict):
            return True
        # Conditional **({"env": env} if env is not None else {}) passed to a standard subprocess call.
        if (isinstance(parent, ast.Dict) and len(parent.keys) == 1 and len(parent.values) == 1
                and parent.values[0] is entry and isinstance(parent.keys[0], ast.Constant)
                and parent.keys[0].value == "env"):
            conditional = parents.get(parent)
            keyword = parents.get(conditional)
            call = parents.get(keyword)
            if (isinstance(conditional, ast.IfExp) and parent in (conditional.body, conditional.orelse)
                    and isinstance(keyword, ast.keyword) and keyword.arg is None and keyword.value is conditional
                    and isinstance(call, ast.Call) and self.standard_process_call(call, names, parents, nodes)):
                return True
            return False
        if isinstance(parent, ast.keyword) and parent.value is entry:
            call = parents.get(parent)
            if not isinstance(call, ast.Call):
                return False
            if parent.arg == "env" and self.standard_process_call(call, names, parents, nodes):
                return True
            return parent.arg is not None and self.forwarded_environment(
                call, parent.arg, None, names, parents, nodes, prefixes, depth,
                readonly=readonly, path=path, cwd=cwd, roots=roots, line=line)
        if isinstance(parent, ast.Attribute) and parent.value is entry:
            call = parents.get(parent)
            if not isinstance(call, ast.Call) or call.func is not parent:
                return False
            if any(carrier(item) for argument in (*call.args, *(keyword.value for keyword in call.keywords))
                   for item in ast.walk(argument)):
                return False
            if parent.attr in {"get", "copy", "items", "keys", "values"}:
                return True
            if readonly:
                return False
            if parent.attr == "update":
                if call.args:
                    if len(call.args) != 1 or call.keywords or not isinstance(call.args[0], ast.Dict):
                        return False
                    pairs = [(key.value if literal(key) else None, value)
                             for key, value in zip(call.args[0].keys, call.args[0].values)]
                else:
                    pairs = [(keyword.arg, keyword.value) for keyword in call.keywords]
                return bool(pairs) and all(addition(key, value) for key, value in pairs)
            if parent.attr in {"pop", "setdefault"} and not call.keywords and 1 <= len(call.args) <= 2:
                keys = self.environment_literal_keys(call.args[0], parents, nodes)
                default = call.args[1] if len(call.args) == 2 else None
                if keys is None:
                    statement = parents.get(call)
                    return (parent.attr == "pop" and default is None and isinstance(statement, ast.Expr)
                            and self.environment_prefix_loop(call.args[0], statement, carrier, parents, nodes, prefixes))
                if parent.attr == "pop":
                    return removal(keys) and (default is None or self.environment_data(default, carrier, nodes))
                return all(addition(key, default if default is not None else ast.Constant(None)) for key in keys)
            return False
        if isinstance(parent, ast.Subscript) and parent.value is entry:
            if isinstance(parent.ctx, ast.Load):
                return True
            if readonly:
                return False
            keys = self.environment_literal_keys(parent.slice, parents, nodes)
            statement = parents.get(parent)
            if isinstance(parent.ctx, ast.Del):
                if not isinstance(statement, ast.Delete) or statement.targets != [parent]:
                    return False
                return removal(keys) if keys is not None else self.environment_prefix_loop(
                    parent.slice, statement, carrier, parents, nodes, prefixes)
            if keys is None:
                return False
            if isinstance(statement, ast.Assign) and any(target is parent for target in statement.targets):
                value = statement.value
            elif isinstance(statement, (ast.AugAssign, ast.AnnAssign)) and statement.target is parent and statement.value:
                value = statement.value
            else:
                return False
            return all(addition(key, value) for key in keys)
        if isinstance(parent, ast.Compare):
            if (any(item is entry for item in parent.comparators)
                    and all(isinstance(operator, (ast.In, ast.NotIn)) for operator in parent.ops)):
                return True
            if (parent.left is entry and len(parent.ops) == 1
                    and isinstance(parent.ops[0], (ast.Is, ast.IsNot))
                    and len(parent.comparators) == 1 and isinstance(parent.comparators[0], ast.Constant)
                    and parent.comparators[0].value is None):
                return True
            return False
        if isinstance(parent, (ast.For, ast.comprehension)) and parent.iter is entry:
            return True
        if isinstance(parent, ast.Call) and any(item is entry for item in parent.args):
            if (isinstance(parent.func, ast.Name) and parent.func.id in {"list", "tuple", "len", "sorted", "set"}
                    and len(parent.args) == 1 and not parent.keywords and self.unshadowed(parent.func.id, nodes)):
                return True
            position = next(index for index, item in enumerate(parent.args) if item is entry)
            return self.forwarded_environment(
                parent, None, position, names, parents, nodes, prefixes, depth,
                readonly=readonly, path=path, cwd=cwd, roots=roots, line=line)
        return False

    def forwarded_environment(self, call, keyword, position, names, parents, nodes, prefixes, depth, *,
                              readonly=False, path=None, cwd=".", roots=None, line=None):
        """A copy passed to a proved local or imported function whose parameter is itself only a proved carrier."""
        if depth >= 8:
            return False
        target_path, t_names, t_parents, t_nodes, func_name = path, names, parents, nodes, None
        t_cwd, t_roots = cwd, roots
        function = None
        if isinstance(call.func, ast.Name):
            function = self.proof_function(call.func.id, nodes, parents, nested=True)
            if function is None and path is not None:
                bindings = self.proof_bindings(call.func.id, nodes)
                if len(bindings) == 1 and isinstance(bindings[0], ast.alias):
                    declaration = parents.get(bindings[0])
                    if (isinstance(declaration, ast.ImportFrom) and declaration.module
                            and isinstance(parents.get(declaration), ast.Module)):
                        resolved = self.resolve_local_module(declaration.module, path, cwd, roots, declaration.level)
                        parsed = self.parse_python_source(resolved) if resolved else None
                        if parsed is not None:
                            _, t_parents, t_nodes, t_names = parsed
                            if self.proof_namespace_safe(t_nodes):
                                t_bindings = self.proof_bindings(bindings[0].name, t_nodes)
                                if (len(t_bindings) == 1 and isinstance(t_bindings[0], ast.FunctionDef)
                                        and not t_bindings[0].decorator_list
                                        and isinstance(t_parents.get(t_bindings[0]), ast.Module)):
                                    function, target_path, func_name = t_bindings[0], resolved, bindings[0].name
                                    t_cwd, t_roots = self.python_context.get(
                                        resolved, (".", (str(PurePosixPath(resolved).parent),)))
                                    readonly = True
        elif (isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name)
              and path is not None):
            bindings = self.proof_bindings(call.func.value.id, nodes)
            if len(bindings) == 1 and isinstance(bindings[0], ast.alias):
                declaration = parents.get(bindings[0])
                if (isinstance(declaration, ast.Import) and isinstance(parents.get(declaration), ast.Module)
                        and not (bindings[0].asname is None and "." in bindings[0].name)):
                    resolved = self.resolve_local_module(bindings[0].name, path, cwd, roots)
                    parsed = self.parse_python_source(resolved) if resolved else None
                    if parsed is not None:
                        _, t_parents, t_nodes, t_names = parsed
                        if self.proof_namespace_safe(t_nodes):
                            t_bindings = self.proof_bindings(call.func.attr, t_nodes)
                            if (len(t_bindings) == 1 and isinstance(t_bindings[0], ast.FunctionDef)
                                    and not t_bindings[0].decorator_list
                                    and isinstance(t_parents.get(t_bindings[0]), ast.Module)):
                                function, target_path, func_name = t_bindings[0], resolved, call.func.attr
                                t_cwd, t_roots = self.python_context.get(
                                    resolved, (".", (str(PurePosixPath(resolved).parent),)))
                                readonly = True
        if function is None:
            return False
        positional = [*function.args.posonlyargs, *function.args.args]
        if keyword is None:
            if any(isinstance(item, ast.Starred) for item in call.args[:position + 1]) or position >= len(positional):
                return False
            parameter = positional[position]
        else:
            candidates = [item for item in (*function.args.args, *function.args.kwonlyargs) if item.arg == keyword]
            if len(candidates) != 1:
                return False
            parameter = candidates[0]
        walk = list(ast.walk(function))
        if (len(walk) > MAX_PYTHON_PROOF_NODES or self.proof_bindings(parameter.arg, walk) != [parameter]
                or not self.scope_reads_safe(parameter.arg, function, walk, t_nodes)):
            return False

        def carrier(entry):
            return isinstance(entry, ast.Name) and entry.id == parameter.arg
        ok = all(self.environment_use(entry, carrier, t_names, t_parents, t_nodes, prefixes, depth + 1,
                                      readonly=readonly, path=target_path, cwd=t_cwd, roots=t_roots, line=line)
                 for entry in self.scope_reads(parameter.arg, function, walk, t_parents, t_nodes))
        if ok and func_name is not None and target_path != path and line is not None:
            self.env_helper_proofs.append((target_path, path, line, func_name, self.window == path))
        return ok

    def environment_additions(self, copy, carrier, names, parents, nodes, prefixes):
        source, additions = copy
        return (self.environment_source_proved(source, names, parents, nodes) and all(
            self.environment_key(key, prefixes, literal_value=isinstance(item, ast.Constant) and isinstance(item.value, str))
            and self.environment_data(item, carrier, nodes) for key, item in additions))

    def copied_environment(self, value, invocation, parents, all_nodes, names, *, protected_process_prefixes=(),
                           exports=None, path=None, cwd=".", roots=None, line=None, allow_forwarded_param=True,
                           allow_allowlist=True):
        """Prove an environment that can differ from the inherited one only in literal safe keys.

        The copy is inline, a local bound once, an instance attribute whose
        every assignment and reference in its class is proved, a safe Git
        inspection helper (local or imported), a literal os.environ allowlist
        comprehension, or a read-only forwarded env parameter verified across
        discovered callers. The proof is anchored at the value itself.
        """
        prefixes = tuple(protected_process_prefixes)
        copy = self.environment_copy(value, names, all_nodes)
        if copy is not None:
            return self.environment_additions(copy, lambda entry: False, names, parents, all_nodes, prefixes)
        if self.safe_git_env_expr(value, names, parents, all_nodes):
            return True
        comp_exports = []
        comp = self.environment_dict_comp(value, names, parents, all_nodes, path=path, line=line,
                                          exports=comp_exports, prefixes=prefixes)
        if comp is not None and (comp[0] == "denylist" or (allow_allowlist and comp[0] == "allowlist")):
            if self.environment_source_proved(comp[1], names, parents, all_nodes):
                if exports is not None:
                    exports.extend(comp_exports)
                return True
            return False
        helper_exports = []
        helper = self.resolve_env_helper_call(value, names, parents, all_nodes, path, cwd, roots,
                                              line=line, exports=helper_exports, prefixes=prefixes)
        if helper is not None and (allow_allowlist or helper[0] != "allowlist"):
            if exports is not None:
                exports.extend(helper_exports)
            if path is not None and line is not None:
                self.env_helper_proofs.append((helper[1], path, line, helper[2], self.window == path))
            return True
        # Inline merge `base_env | {literal safe keys...}` where base_env is itself a proved non-allowlist copy.
        if (isinstance(value, ast.BinOp) and isinstance(value.op, ast.BitOr)
                and isinstance(value.right, ast.Dict)
                and all(isinstance(k, ast.Constant) and isinstance(k.value, str) for k in value.right.keys)):
            additions = [(k.value, v) for k, v in zip(value.right.keys, value.right.values)]
            if (all(self.environment_key(k, prefixes, literal_value=isinstance(v, ast.Constant) and isinstance(v.value, str))
                    and self.environment_data(v, lambda _: False, all_nodes) for k, v in additions)
                    and self.copied_environment(value.left, invocation, parents, all_nodes, names,
                                                protected_process_prefixes=prefixes, exports=exports,
                                                path=path, cwd=cwd, roots=roots, line=line,
                                                allow_forwarded_param=allow_forwarded_param,
                                                allow_allowlist=False)):
                return True
        if isinstance(value, ast.Name) and isinstance(value.ctx, ast.Load):
            scope, walk, bindings = self.owning_scope(value.id, value, parents, all_nodes)
            if (scope is None or len(walk) > MAX_PYTHON_PROOF_NODES or len(bindings) != 1
                    or not self.scope_reads_safe(value.id, scope, walk, all_nodes, parents)):
                return False
            if (allow_forwarded_param and path is not None and line is not None
                    and isinstance(bindings[0], ast.arg) and isinstance(scope, ast.FunctionDef)
                    and bindings[0] not in (scope.args.vararg, scope.args.kwarg)
                    and not scope.decorator_list and isinstance(parents.get(scope), ast.Module)
                    and len(self.proof_bindings(scope.name, all_nodes)) == 1
                    and self.proof_namespace_safe(all_nodes)):
                positional = [*scope.args.posonlyargs, *scope.args.args]
                defaults = dict(zip(
                    [item.arg for item in positional][len(positional) - len(scope.args.defaults):],
                    scope.args.defaults))
                defaults.update({item.arg: default for item, default in zip(scope.args.kwonlyargs, scope.args.kw_defaults)
                                 if default is not None})
                default = defaults.get(value.id)
                if default is not None and not (isinstance(default, ast.Constant) and default.value is None):
                    return False

                def param_carrier(entry):
                    return isinstance(entry, ast.Name) and entry.id == value.id
                if all(self.environment_use(entry, param_carrier, names, parents, all_nodes, prefixes, 0,
                                            readonly=True, path=path, cwd=cwd, roots=roots, line=line)
                       for entry in self.scope_reads(value.id, scope, walk, parents, all_nodes)):
                    param_index = next((index for index, item in enumerate(positional) if item is bindings[0]), None)
                    kwonly = param_index is None
                    self.forwarded_env_proofs.append(
                        (path, line, scope.name, value.id, param_index, kwonly,
                         default is not None, prefixes, self.window == path))
                    return True
                return False
            if not isinstance(bindings[0], ast.Name):
                return False
            definition = parents.get(bindings[0])
            targets = (definition.targets if isinstance(definition, ast.Assign)
                       else [definition.target] if isinstance(definition, ast.AnnAssign) else [])
            if len(targets) != 1 or targets[0] is not bindings[0] or definition.value is None:
                return False

            def carrier(entry):
                return isinstance(entry, ast.Name) and entry.id == value.id
            copy = self.environment_copy(definition.value, names, all_nodes)
            readonly = False
            helper_record = None
            local_exports = []
            if copy is not None:
                origin_ok = self.environment_additions(copy, carrier, names, parents, all_nodes, prefixes)
            elif self.safe_git_env_expr(definition.value, names, parents, all_nodes):
                origin_ok = True
            else:
                comp = self.environment_dict_comp(definition.value, names, parents, all_nodes,
                                                  path=path, line=line, exports=local_exports, prefixes=prefixes)
                if comp is not None and (comp[0] == "denylist" or (allow_allowlist and comp[0] == "allowlist")):
                    origin_ok = self.environment_source_proved(comp[1], names, parents, all_nodes)
                    readonly = comp[0] == "allowlist"
                elif (isinstance(definition.value, ast.BinOp) and isinstance(definition.value.op, ast.BitOr)
                      and isinstance(definition.value.right, ast.Dict)
                      and all(isinstance(k, ast.Constant) and isinstance(k.value, str) for k in definition.value.right.keys)):
                    additions = [(k.value, v) for k, v in zip(definition.value.right.keys, definition.value.right.values)]
                    origin_ok = (
                        all(self.environment_key(k, prefixes, literal_value=isinstance(v, ast.Constant) and isinstance(v.value, str))
                            and self.environment_data(v, carrier, all_nodes) for k, v in additions)
                        and self.copied_environment(definition.value.left, invocation, parents, all_nodes, names,
                                                    protected_process_prefixes=prefixes, exports=local_exports,
                                                    path=path, cwd=cwd, roots=roots, line=line,
                                                    allow_forwarded_param=allow_forwarded_param,
                                                    allow_allowlist=False)
                    )
                else:
                    helper = self.resolve_env_helper_call(definition.value, names, parents, all_nodes, path, cwd, roots,
                                                          line=line, exports=local_exports, prefixes=prefixes)
                    origin_ok = helper is not None and (allow_allowlist or helper[0] != "allowlist")
                    if helper is not None:
                        readonly = helper[0] == "allowlist"
                        helper_record = helper
            proved = (origin_ok
                      and all(self.environment_use(entry, carrier, names, parents, all_nodes, prefixes, 0,
                                                   readonly=readonly, path=path, cwd=cwd, roots=roots, line=line)
                              for entry in self.scope_reads(value.id, scope, walk, parents, all_nodes)
                              if entry is not bindings[0]))
            if proved and exports is not None:
                exports.extend(local_exports)
            if proved and helper_record is not None and path is not None and line is not None:
                self.env_helper_proofs.append((helper_record[1], path, line, helper_record[2], self.window == path))
            if proved and isinstance(scope, ast.Module) and exports is not None:
                exports.append(("module-level environment copy", None))
            return proved
        if (isinstance(value, ast.Attribute) and isinstance(value.ctx, ast.Load) and isinstance(value.value, ast.Name)):
            proved = self.instance_environment(value, parents, all_nodes, names, prefixes)
            if proved and exports is not None:
                exports.append(("instance environment copy", None))
            return proved
        return False

    def instance_environment(self, value, parents, nodes, names, prefixes):
        """self.NAME in a method of a module-level test or plain class, assigned only proved copies."""
        attribute, receiver = value.attr, value.value.id
        method = self.scope_of(value, parents)
        owner = parents.get(method)
        if (not isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)) or not isinstance(owner, ast.ClassDef)
                or not isinstance(parents.get(owner), ast.Module)):
            return False

        def self_name(function):
            arguments = [*function.args.posonlyargs, *function.args.args]
            if (not isinstance(function, (ast.FunctionDef, ast.AsyncFunctionDef)) or function.decorator_list
                    or not arguments or len(self.proof_bindings(arguments[0].arg, list(ast.walk(function)))) != 1):
                return None
            return arguments[0].arg

        if self_name(method) != receiver:
            return False

        def standard_base(base):
            """object, unittest.TestCase or a TestCase imported once from the standard unittest."""
            if isinstance(base, ast.Name) and base.id == "object":
                return self.unshadowed("object", nodes)
            if (isinstance(base, ast.Attribute) and base.attr == "TestCase" and isinstance(base.value, ast.Name)
                    and self.proof_import(base.value.id, "unittest", nodes, parents)):
                return True
            if not isinstance(base, ast.Name):
                return False
            bindings = self.proof_bindings(base.id, nodes)
            declaration = parents.get(bindings[0]) if len(bindings) == 1 else None
            return (isinstance(bindings[0] if bindings else None, ast.alias) and bindings[0].name == "TestCase"
                    and isinstance(declaration, ast.ImportFrom) and declaration.module == "unittest"
                    and not declaration.level and isinstance(parents.get(declaration), ast.Module))

        def compute():
            if owner.decorator_list or owner.keywords or not all(standard_base(base) for base in owner.bases):
                return False
            if any(not (isinstance(base, ast.Name) and base.id == "object") for base in owner.bases) and (
                    self.mock_patch_unsafe_unittest()):
                return False
            for entry in nodes:
                if isinstance(entry, ast.Attribute) and entry.attr in {
                        "__dict__", "__setattr__", "__delattr__", "__getattribute__", "__getattr__", "__class__"}:
                    return False
                if isinstance(entry, ast.Call) and isinstance(entry.func, ast.Name):
                    if entry.func.id == "vars":
                        return False
                    if entry.func.id in {"getattr", "setattr", "delattr"}:
                        selected = entry.args[1] if len(entry.args) > 1 else None
                        if not (isinstance(selected, ast.Constant) and isinstance(selected.value, str)
                                and selected.value != attribute):
                            return False
                if isinstance(entry, ast.ClassDef) and any(
                        statement.name == attribute if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef))
                        else self.proof_bindings(attribute, list(ast.walk(statement))) for statement in entry.body):
                    return False

            def carrier(entry):
                return isinstance(entry, ast.Attribute) and entry.attr == attribute
            for entry in nodes:
                if not carrier(entry):
                    continue
                if isinstance(entry.ctx, ast.Load):
                    if not self.environment_use(entry, carrier, names, parents, nodes, prefixes, 0):
                        return False
                    continue
                statement = parents.get(entry)
                function = self.scope_of(entry, parents)
                if (not isinstance(entry.ctx, ast.Store) or not isinstance(statement, ast.Assign)
                        or len(statement.targets) != 1 or statement.targets[0] is not entry
                        or not isinstance(entry.value, ast.Name) or parents.get(function) is not owner
                        or self_name(function) != entry.value.id):
                    return False
                copy = self.environment_copy(statement.value, names, nodes)
                if copy is None or not self.environment_additions(copy, carrier, names, parents, nodes, prefixes):
                    return False
            return True
        return self.proof_memo(nodes, ("instance-environment", attribute, id(owner), prefixes), compute)

    def mock_patch_unsafe_unittest(self):
        """A tracked unittest package would replace the standard TestCase base."""
        return any(PurePosixPath(item).name == "unittest.py" or item == "unittest" or item.startswith("unittest/")
                   or "/unittest/" in item or item.endswith("/unittest") for item in self.items)

    @staticmethod
    def proof_bindings(name, nodes):
        """All syntactic bindings, including forms that have no Name(Store) node."""
        result = []
        for entry in nodes:
            if (isinstance(entry, ast.Name) and isinstance(entry.ctx, (ast.Store, ast.Del)) and entry.id == name
                    or isinstance(entry, ast.arg) and entry.arg == name
                    or isinstance(entry, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and entry.name == name
                    or isinstance(entry, ast.ExceptHandler) and entry.name == name
                    or isinstance(entry, (ast.MatchAs, ast.MatchStar)) and entry.name == name
                    or isinstance(entry, ast.MatchMapping) and entry.rest == name
                    or isinstance(entry, (ast.Global, ast.Nonlocal)) and name in entry.names):
                result.append(entry)
            elif isinstance(entry, ast.Import):
                result.extend(item for item in entry.names if (item.asname or item.name.split(".")[0]) == name)
            elif isinstance(entry, ast.ImportFrom):
                result.extend(item for item in entry.names if (item.asname or item.name) == name)
        return result

    @staticmethod
    def proof_namespace_safe(nodes):
        """Reflection can replace bindings without a visible assignment; refuse that subset."""
        reflective = {"globals", "locals", "vars", "getattr", "setattr", "delattr", "exec", "eval", "__import__"}
        attributes = reflective | {"__dict__", "__globals__", "__code__", "__closure__", "__setattr__", "f_globals", "f_locals", "modules"}
        if len(nodes) > MAX_PYTHON_PROOF_NODES:
            return False
        # Allow `sys.modules[SPEC.name] = MOD` stores immediately registering a spec_from_file_location module.
        safe_modules_attrs = set()
        for entry in nodes:
            if (isinstance(entry, ast.Assign) and len(entry.targets) == 1
                    and isinstance(entry.targets[0], ast.Subscript)
                    and isinstance(entry.targets[0].value, ast.Attribute)
                    and entry.targets[0].value.attr == "modules"
                    and isinstance(entry.targets[0].value.value, ast.Name)
                    and isinstance(entry.targets[0].slice, ast.Attribute)
                    and entry.targets[0].slice.attr == "name"
                    and isinstance(entry.targets[0].slice.value, ast.Name)
                    and isinstance(entry.value, ast.Name)):
                safe_modules_attrs.add(id(entry.targets[0].value))
        return not any(
            isinstance(entry, ast.Call) and isinstance(entry.func, ast.Name) and entry.func.id in reflective
            or isinstance(entry, ast.Attribute) and entry.attr in attributes and id(entry) not in safe_modules_attrs
            or isinstance(entry, ast.ImportFrom) and any(item.name == "*" or entry.module == "builtins"
                                                       and item.name in reflective for item in entry.names)
            for entry in nodes)

    @staticmethod
    def proof_function(name, nodes, parents, *, nested=False):
        bindings = Discovery.proof_bindings(name, nodes)
        if (len(bindings) != 1 or not isinstance(bindings[0], ast.FunctionDef) or bindings[0].decorator_list
                or not isinstance(parents.get(bindings[0]), (ast.Module, ast.FunctionDef) if nested else ast.Module)):
            return None
        if any(isinstance(entry, ast.Name) and isinstance(entry.ctx, ast.Load) and entry.id == name
               and (not isinstance(parents.get(entry), ast.Call) or parents[entry].func is not entry) for entry in nodes):
            return None
        return bindings[0]

    @staticmethod
    def proof_import(name, module, nodes, parents):
        bindings = Discovery.proof_bindings(name, nodes)
        if len(bindings) != 1 or not isinstance(bindings[0], ast.alias):
            return False
        declaration = parents.get(bindings[0])
        if (not isinstance(declaration, ast.Import) or bindings[0].name != module
                or not isinstance(parents.get(declaration), ast.Module)):
            return False
        def base(entry):
            while isinstance(entry, (ast.Attribute, ast.Subscript)):
                entry = entry.value
            return entry.id if isinstance(entry, ast.Name) else None
        return not any(
            isinstance(entry, (ast.Attribute, ast.Subscript)) and isinstance(entry.ctx, (ast.Store, ast.Del)) and base(entry) == name
            or isinstance(entry, ast.Name) and isinstance(entry.ctx, ast.Load) and entry.id == name
            and (not isinstance(parents.get(entry), ast.Attribute) or parents[entry].value is not entry)
            for entry in nodes)

    @staticmethod
    def forwarded_argv(expression, invocation, parents, nodes, wrappers=None):
        """Expand only direct immutable *args forwarding and finite literal tuple loops.

        Each *args wrapper the expansion passes through is added to wrappers.
        """
        if not Discovery.proof_namespace_safe(nodes):
            raise ValueError("unsafe forwarded namespace or proof limit")
        functions = {}
        for entry in nodes:
            if isinstance(entry, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions.setdefault(entry.name, []).append(entry)
        def owner(entry):
            while entry is not None and not isinstance(entry, (ast.FunctionDef, ast.AsyncFunctionDef)):
                entry = parents.get(entry)
            return entry
        def sequence(items, at, stack):
            if len(stack) > 8 or len(items) > 256:
                raise ValueError("forwarded argv expansion limit exceeded")
            choices = [[]]
            for item in items:
                alternatives = variable(item.value, at, stack) if isinstance(item, ast.Starred) else [[item]]
                if len(choices) * len(alternatives) > 128:
                    raise ValueError("forwarded argv expansion limit exceeded")
                choices = [left + right for left in choices for right in alternatives]
                if len(choices) > 128 or any(len(choice) > 256 for choice in choices):
                    raise ValueError("forwarded argv expansion limit exceeded")
            return choices
        def variable(item, at, stack):
            if (isinstance(item, ast.Tuple) and len(item.elts) <= 256
                    and all(isinstance(value, ast.Constant) and isinstance(value.value, str) for value in item.elts)):
                return [item.elts]
            if not isinstance(item, ast.Name):
                raise ValueError("unresolved forwarded argv")
            bindings = Discovery.proof_bindings(item.id, nodes)
            if len(bindings) == 1 and isinstance(bindings[0], ast.Name):
                definition = parents.get(bindings[0])
                if (isinstance(definition, ast.Assign) and len(definition.targets) == 1
                        and isinstance(parents.get(definition), ast.Module)
                        and isinstance(definition.value, ast.Tuple)):
                    return variable(definition.value, at, stack)
            scope = owner(at)
            # A once-bound local list/tuple prefix that is never mutated and only expanded via *.
            if isinstance(scope, ast.FunctionDef):
                walk = list(ast.walk(scope))
                local_bindings = [b for b in Discovery.proof_bindings(item.id, walk)
                                  if Discovery.scope_of(b, parents) is scope]
                if (len(local_bindings) == 1 and isinstance(local_bindings[0], ast.Name)
                        and not any(isinstance(entry, (ast.Global, ast.Nonlocal)) and item.id in entry.names
                                    for entry in nodes)):
                    definition = parents.get(local_bindings[0])
                    if (isinstance(definition, ast.Assign) and len(definition.targets) == 1
                            and definition.targets[0] is local_bindings[0]
                            and isinstance(definition.value, (ast.List, ast.Tuple))
                            and len(definition.value.elts) <= 256
                            and not any(isinstance(elt, ast.Starred) for elt in definition.value.elts)
                            and definition.lineno < getattr(at, "lineno", 0)):
                        reads = [entry for entry in walk if isinstance(entry, ast.Name) and entry.id == item.id
                                 and entry is not local_bindings[0]
                                 and isinstance(entry.ctx, ast.Load)]
                        if reads and all(isinstance(parents.get(read), ast.Starred) and parents[read].value is read
                                         for read in reads):
                            return [list(definition.value.elts)]
            cursor = at
            while cursor is not None and cursor is not scope:
                if (isinstance(cursor, ast.For) and isinstance(cursor.target, ast.Name)
                        and cursor.target.id == item.id and not cursor.orelse):
                    literal = ast.literal_eval(cursor.iter)
                    loop = list(ast.walk(cursor))
                    # A list row is mutable: its loop name may only reach this argv.
                    mutable = isinstance(literal, (tuple, list)) and any(isinstance(row, list) for row in literal)
                    if (not isinstance(literal, (tuple, list)) or not literal or len(literal) > 128
                            or any(not isinstance(row, (tuple, list)) or len(row) > 256
                                   or any(not isinstance(value, str) for value in row) for row in literal)
                            or Discovery.proof_bindings(item.id, loop) != [cursor.target]
                            or any(isinstance(entry, (ast.Global, ast.Nonlocal)) and item.id in entry.names
                                   for entry in nodes)
                            or mutable and [entry for entry in loop if isinstance(entry, ast.Name) and entry.id == item.id]
                            != [cursor.target, item]):
                        raise ValueError("unresolved forwarded tuple loop")
                    return [[ast.Constant(value) for value in row] for row in literal]
                cursor = parents.get(cursor)
            if (scope is None or scope.decorator_list or scope.args.vararg is None or scope.args.vararg.arg != item.id
                    or len(functions.get(scope.name, [])) != 1 or scope.name in stack
                    or Discovery.proof_function(scope.name, nodes, parents, nested=True) is not scope
                    or Discovery.proof_bindings(item.id, list(ast.walk(scope))) != [scope.args.vararg]):
                raise ValueError("unresolved forwarded argv")
            # A wrapper alias, callback, shadowed callable or **kwargs cannot
            # silently introduce callers outside this finite direct-call graph.
            if any(isinstance(entry, ast.Name) and entry.id == scope.name
                   and (not isinstance(entry.ctx, ast.Load) or not isinstance(parents.get(entry), ast.Call)
                        or parents[entry].func is not entry) for entry in nodes):
                raise ValueError("unsafe forwarded wrapper indirection")
            if any(isinstance(entry, ast.arg) and entry.arg == scope.name for entry in nodes):
                raise ValueError("shadowed forwarded wrapper")
            calls = [entry for entry in nodes if isinstance(entry, ast.Call)
                     and isinstance(entry.func, ast.Name) and entry.func.id == scope.name]
            if not calls or len(calls) > 128:
                raise ValueError("unresolved forwarded wrapper callers")
            if wrappers is not None:
                wrappers.append(scope)
            result = []
            fixed = len(scope.args.posonlyargs) + len(scope.args.args)
            for caller in calls:
                if any(keyword.arg is None for keyword in caller.keywords) or len(caller.args) < fixed:
                    raise ValueError("unresolved forwarded wrapper options")
                result.extend(sequence(caller.args[fixed:], caller, (*stack, scope.name)))
                if len(result) > 128:
                    raise ValueError("forwarded argv expansion limit exceeded")
            return result
        if isinstance(expression, (ast.List, ast.Tuple)):
            return sequence(expression.elts, invocation, ())
        return variable(expression, invocation, ())

    @staticmethod
    def git_option_prefix(words):
        """Return the subcommand index and directory operands of known Git global options."""
        index, directories = 1, []
        while index < len(words):
            option = words[index]
            if option == "--no-replace-objects":
                index += 1
            elif option == "-C" and index + 1 < len(words):
                directories.append(words[index + 1])
                index += 2
            else:
                break
        return index, directories

    def git_data_argv(self, arguments):
        """Prove the Git operation and its option boundaries without running Git."""
        words = [item.value if isinstance(item, ast.Constant) and isinstance(item.value, str) else None
                 for item in arguments]
        if not words or words[0] != "git":
            return False
        index, _ = self.git_option_prefix(words)
        if index >= len(words):
            return False
        verb = words[index]
        flags = GIT_READ_FLAGS.get(verb, GIT_LOCAL_FLAGS.get(verb))
        if flags is None:
            return False
        words = words[index + 1:]
        if verb == "rev-parse" and words == ["--local-env-vars"]:
            return True
        if verb == "remote":
            if words[:1] != ["get-url"]:
                return False
            words = words[1:]
        separator = "--" in words
        stop = words.index("--") if separator else len(words)
        before, after = words[:stop], words[stop + 1:]
        before_flags = [word for word in before if word is not None and word.startswith("-")]
        if any(word not in flags and word.split("=", 1)[0] not in flags
               and not any(option.endswith("=") and word.startswith(option) for option in flags)
               for word in before_flags):
            return False
        if verb in GIT_LOCAL_FLAGS:
            if not separator or None in before:
                return False
            if verb == "checkout":
                return "--detach" in before_flags and len(before) == len(before_flags) + 1 and not after
            if len(before) != len(before_flags) or not after or not after[0]:
                return False
            if not re.fullmatch(r"(?:\./|\.\./|/(?!/))[^:\\]+", after[0]):
                return False
            if verb == "clone":
                return "--no-checkout" in before_flags and len(after) == 2
            return ({"--no-auto-maintenance", "--no-recurse-submodules"} <= set(before_flags)
                    and len(after) >= 2)
        # These modes can interpret an opaque revision as an option. An
        # explicit terminator keeps it in the operand portion of the argv.
        if verb in {"diff", "show"} and "--end-of-options" in before:
            before = before[:before.index("--end-of-options")]
        if verb in {"archive", "diff", "show"} and None in before:
            return False
        if verb == "cat-file" and None in before:
            return (len(before) == 2 and before[0] in {"-t", "-s", "-e", "-p", "blob", "tree", "commit", "tag"}
                    and before[1] is None)
        return True

    @staticmethod
    def conditional_env_keywords(keywords):
        """Expand conditional mappings that supply only the subprocess env keyword."""
        result = []
        for keyword in keywords:
            if keyword.arg is not None:
                result.append(keyword)
                continue
            if not isinstance(keyword.value, ast.IfExp):
                raise DeliveryError("unresolved subprocess positional/options expansion")
            for branch in (keyword.value.body, keyword.value.orelse):
                if not isinstance(branch, ast.Dict) or (branch.keys and (
                        len(branch.keys) != 1 or not isinstance(branch.keys[0], ast.Constant)
                        or branch.keys[0].value != "env")):
                    raise DeliveryError("unresolved subprocess positional/options expansion")
                result.extend(ast.keyword(arg="env", value=value) for value in branch.values)
        return result

    def export_wrappers(self, wrappers, path, line, parents):
        """Module-level wrappers are proved only at callers in their own source; importers must not reach them."""
        for function in dict.fromkeys(wrappers):
            if isinstance(parents.get(function), ast.Module):
                self.exported_proofs.append((path, line, "forwarded wrapper", self.window == path, function.name))

    def git_subprocess_argv(self, first, node, call, path, cwd, action, roots, parents, nodes, offset=0):
        """Return the finite argv forms of a literal subprocess Git operation."""
        if call in {"subprocess.getoutput", "subprocess.getstatusoutput"}:
            return ()
        sequence = isinstance(first, (ast.List, ast.Tuple))
        if sequence and (not first.elts or isinstance(first.elts[0], ast.Constant)
                         and first.elts[0].value != "git"):
            return ()
        expanded = sequence and any(isinstance(item, ast.Starred) for item in first.elts)
        if not isinstance(first, ast.Name) and not expanded and (
                not sequence or not isinstance(first.elts[0], ast.Constant)):
            return ()
        standard_api = (isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name)
                        and self.proof_import(node.func.value.id, "subprocess", nodes, parents))
        if isinstance(node.func, ast.Name):
            bindings = self.proof_bindings(node.func.id, nodes)
            declaration = parents.get(bindings[0]) if len(bindings) == 1 else None
            standard_api = (isinstance(declaration, ast.ImportFrom) and declaration.module == "subprocess"
                            and declaration.level == 0 and isinstance(parents.get(declaration), ast.Module))
        wrappers = []
        if sequence and not expanded:
            variants = [first.elts]
        else:
            if not standard_api:
                return ()
            try:
                variants = self.forwarded_argv(first, first, parents, nodes, wrappers)
            except (ValueError, TypeError, SyntaxError):
                return ()
        if not any(variant and isinstance(variant[0], ast.Constant) and variant[0].value == "git"
                   for variant in variants):
            return ()
        if not standard_api or self.import_module("subprocess", path, cwd, action, roots=roots):
            raise DeliveryError("unproved subprocess API for Git discovery")
        message = self.git_error()
        if message:
            raise DeliveryError(message)
        if not all(self.git_data_argv(variant) for variant in variants):
            raise DeliveryError("unsupported Git mode or unresolved Git options")
        self.export_wrappers(wrappers, path, node.lineno + offset, parents)
        self.git_sites.append((path, node.lineno + offset, self.window == path))
        return variants

    def include_git_operands(self, variants, path, cwd, action, line):
        """Include ordinary literal references below proved literal Git directories."""
        for variant in variants:
            words = [item.value if isinstance(item, ast.Constant) and isinstance(item.value, str) else None
                     for item in variant]
            _, directories = self.git_option_prefix(words)
            directory = cwd
            for operand in directories:
                if operand is None:
                    break
                if not operand:
                    continue
                expanded, anchored = self.expand(operand, path, action)
                candidate = posixpath.normpath(posixpath.join("." if anchored else directory, expanded))
                if (candidate == ".." or candidate.startswith(("/", "../"))
                        or re.match(r"^[A-Za-z]:/", candidate) or any(char in expanded for char in "$`*?{}~")):
                    break
                try:
                    directory = self.resolve(operand, path=path, cwd=directory, action=action, allow_root=True)
                except DeliveryError as error:
                    raise DeliveryError("unsafe Git -C working directory: " + clean(error)) from None
                if directory in self.items and directory not in self.pins:
                    raise DeliveryError("unsafe Git -C working directory: " + clean(directory))
            self.include([(line, word) for word in words if word is not None], path, directory, action,
                         self.bases(path, action, [cwd, directory]))

    def discover_python_file_argv(self, first, node, call, path, cwd, action, roots, names, parents, nodes, offset=0):
        """Find a direct Python file operand before inspecting its data arguments."""
        if (not isinstance(first, (ast.List, ast.Tuple)) or len(first.elts) < 3
                or call in {"subprocess.getoutput", "subprocess.getstatusoutput"}
                or not isinstance(node.func, ast.Attribute) or not isinstance(node.func.value, ast.Name)):
            return False
        interpreter, *arguments = first.elts
        is_sys_exec = (isinstance(interpreter, ast.Attribute) and isinstance(interpreter.value, ast.Name)
                       and names(ast.unparse(interpreter)) == {"sys.executable"})
        is_lit_python = isinstance(interpreter, ast.Constant) and interpreter.value in {"python3", "python"}
        if not (is_sys_exec or is_lit_python):
            return False

        position = 0
        switches = {"-B", "-E", "-I", "-O", "-OO", "-P", "-s", "-S", "-u", "--"}
        for value in arguments:
            if not isinstance(value, ast.Constant) or value.value not in switches:
                break
            position += 1
            if value.value == "--":
                break
        # Existing parsing handles all-literal argv and cases with no trailing
        # data. A computed value before the file operand cannot be forwarded.
        if position >= len(arguments) - 1 or all(isinstance(value, ast.Constant) for value in arguments[position + 1:]):
            return False
        if (not self.proof_namespace_safe(nodes)
                or (is_sys_exec and not self.proof_import(interpreter.value.id, "sys", nodes, parents))
                or not self.proof_import(node.func.value.id, "subprocess", nodes, parents)
                or self.import_module("subprocess", path, cwd, action, roots=roots)):
            return False
        if is_lit_python:
            err = self.python_error()
            if err:
                raise DeliveryError(err)
        source = arguments[position]
        bases = self.bases(path, action, [cwd, *roots])
        if isinstance(source, ast.Constant):
            target = source.value
            if (not isinstance(target, str) or not target or target.startswith("-") or len(target) > MAX_LITERAL
                    or any(character in target for character in "$`*?{}~\\")):
                return False
        else:
            try:
                target = "$GITHUB_WORKSPACE/" + self.python_source_path(source, path, cwd, action, nodes, parents, roots=roots)
            except (ValueError, TypeError):
                return False
        if any(keyword.arg in {"shell", "preexec_fn"} and not (
                isinstance(keyword.value, ast.Constant) and (keyword.value.value is None
                                                           or keyword.arg == "shell" and keyword.value.value is False))
               for keyword in node.keywords):
            raise DeliveryError("unsupported shell or pre-execution callback for Python file invocation")
        if is_lit_python:
            self.python_exec_sites.append((path, node.lineno + offset, self.window == path))
        for resolved in self.targets(target, path=path, cwd=cwd, action=action, bases=bases):
            self.language(resolved, "python")
            self.add(resolved, "python", cwd, action)
        return True

    def fixed_msbuild_properties(self, arguments, invocation, parents, nodes, *, path=None, line=None):
        """Approve starred MSBuild -p:Name=Value or --artifacts-path sequences and trailing options."""
        expanded = [index for index, argument in enumerate(arguments) if isinstance(argument, ast.Starred)]
        if not expanded:
            return True
        first_star = expanded[0]
        if first_star < 2 or not self.proof_namespace_safe(nodes):
            return False
        exported_dicts = []

        def is_option_flag(item):
            if isinstance(item, ast.Constant) and isinstance(item.value, str):
                return item.value.startswith("-")
            if (isinstance(item, ast.JoinedStr) and item.values
                    and isinstance(item.values[0], ast.Constant) and isinstance(item.values[0].value, str)):
                head = item.values[0].value
                return bool(re.match(r"^-p:[A-Za-z_][A-Za-z0-9_]*=", head) or head.startswith("-getProperty:"))
            return False

        def is_property_expr(item, scope, walk, depth=0):
            if depth > 4:
                return False
            prefix = item.values[0] if isinstance(item, ast.JoinedStr) and item.values else item
            if (isinstance(prefix, ast.Constant) and isinstance(prefix.value, str)
                    and re.match(r"^-p:[A-Za-z_][A-Za-z0-9_]*=", prefix.value)):
                return True
            if (isinstance(item, ast.Name) and isinstance(item.ctx, ast.Load)
                    and isinstance(scope, ast.FunctionDef)
                    and not any(isinstance(entry, (ast.Global, ast.Nonlocal)) and item.id in entry.names
                                for entry in nodes)):
                local_bindings = [b for b in self.proof_bindings(item.id, walk) if self.scope_of(b, parents) is scope]
                if len(local_bindings) == 1 and isinstance(local_bindings[0], ast.Name):
                    defn = parents.get(local_bindings[0])
                    if (isinstance(defn, ast.Assign) and len(defn.targets) == 1
                            and defn.targets[0] is local_bindings[0] and defn.lineno < invocation.lineno):
                        return is_property_expr(defn.value, scope, walk, depth + 1)
            return False

        def is_property_listcomp(expr):
            if (not isinstance(expr, ast.ListComp) or len(expr.generators) != 1
                    or expr.generators[0].is_async or expr.generators[0].ifs):
                return False
            gen = expr.generators[0]
            if not (isinstance(gen.target, ast.Tuple) and len(gen.target.elts) == 2
                    and all(isinstance(e, ast.Name) for e in gen.target.elts)):
                return False
            val_name = gen.target.elts[1].id
            if not (isinstance(gen.iter, ast.Call) and not gen.iter.args and not gen.iter.keywords
                    and isinstance(gen.iter.func, ast.Attribute) and gen.iter.func.attr == "items"
                    and isinstance(gen.iter.func.value, ast.Name)):
                return False
            dict_name = gen.iter.func.value.id
            dict_bindings = self.proof_bindings(dict_name, nodes)
            if len(dict_bindings) != 1 or not isinstance(dict_bindings[0], ast.Name):
                return False
            defn = parents.get(dict_bindings[0])
            if (not isinstance(defn, ast.Assign) or len(defn.targets) != 1
                    or not isinstance(parents.get(defn), ast.Module) or not isinstance(defn.value, ast.Dict)):
                return False
            # Every read of the module-level dict must be strictly read-only (no .update()/escapes).
            for entry in nodes:
                if not (isinstance(entry, ast.Name) and entry.id == dict_name) or entry is dict_bindings[0]:
                    continue
                if not isinstance(entry.ctx, ast.Load):
                    return False
                holder = parents.get(entry)
                if (isinstance(holder, ast.Attribute) and holder.value is entry
                        and holder.attr in {"items", "values", "keys"}):
                    call_h = parents.get(holder)
                    if isinstance(call_h, ast.Call) and call_h.func is holder and not call_h.args and not call_h.keywords:
                        continue
                    return False
                if isinstance(holder, ast.Subscript) and holder.value is entry and isinstance(holder.ctx, ast.Load):
                    continue
                if isinstance(holder, (ast.For, ast.comprehension)) and holder.iter is entry:
                    continue
                if (isinstance(holder, ast.Compare) and len(holder.ops) == 1 and len(holder.comparators) == 1
                        and holder.comparators[0] is entry and isinstance(holder.ops[0], (ast.In, ast.NotIn))):
                    continue
                if (isinstance(holder, ast.Call) and isinstance(holder.func, ast.Name)
                        and holder.func.id in {"set", "len", "iter", "tuple", "list", "sorted"}
                        and len(holder.args) == 1 and holder.args[0] is entry and not holder.keywords
                        and self.unshadowed(holder.func.id, nodes)):
                    continue
                return False
            # Element must be f"-p:{val[idx]}=..." with unmodified string conversion and literal Tuple entries.
            if not (isinstance(expr.elt, ast.JoinedStr) and len(expr.elt.values) >= 3
                    and isinstance(expr.elt.values[0], ast.Constant) and expr.elt.values[0].value == "-p:"
                    and isinstance(expr.elt.values[1], ast.FormattedValue)
                    and expr.elt.values[1].conversion == -1 and expr.elt.values[1].format_spec is None
                    and isinstance(expr.elt.values[2], ast.Constant)
                    and isinstance(expr.elt.values[2].value, str) and expr.elt.values[2].value.startswith("=")):
                return False
            prop = expr.elt.values[1].value
            if not (isinstance(prop, ast.Subscript) and isinstance(prop.value, ast.Name)
                    and prop.value.id == val_name and isinstance(prop.slice, ast.Constant)
                    and type(prop.slice.value) is int and prop.slice.value >= 0):
                return False
            idx = prop.slice.value
            if not defn.value.values:
                return False
            for entry in defn.value.values:
                if not (isinstance(entry, ast.Tuple) and idx < len(entry.elts)
                        and isinstance(entry.elts[idx], ast.Constant)
                        and isinstance(entry.elts[idx].value, str)
                        and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", entry.elts[idx].value)):
                    return False
            exported_dicts.append(dict_name)
            return True

        def is_msbuild_sequence(name_node):
            if not isinstance(name_node, ast.Name):
                return False
            scope, walk, bindings = self.owning_scope(name_node.id, name_node, parents, nodes)
            if (scope is None or len(walk) > MAX_PYTHON_PROOF_NODES
                    or not isinstance(scope, (ast.Module, ast.FunctionDef))
                    or not self.scope_reads_safe(name_node.id, scope, walk, nodes)):
                return False
            container = invocation
            while container is not None and container is not scope:
                container = parents.get(container)
            if container is None:
                return False
            if isinstance(scope, ast.Module):
                if len(bindings) != 1 or not isinstance(bindings[0], ast.Name):
                    return False
                defn = parents.get(bindings[0])
                if (not isinstance(defn, ast.Assign) or len(defn.targets) != 1
                        or not isinstance(defn.value, ast.Tuple) or len(defn.value.elts) > 256
                        or defn.lineno >= invocation.lineno):
                    return False
                return all(is_property_expr(item, scope, walk) for item in defn.value.elts)
            assigns, augs = [], []
            for binding in bindings:
                if not isinstance(binding, ast.Name):
                    return False
                stmt = parents.get(binding)
                if (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and stmt.targets[0] is binding
                        and stmt.lineno < invocation.lineno):
                    assigns.append(stmt)
                elif (isinstance(stmt, ast.AugAssign) and isinstance(stmt.op, ast.Add)
                      and stmt.target is binding and stmt.lineno < invocation.lineno):
                    augs.append(stmt)
                else:
                    return False
            if len(assigns) != 1:
                return False
            for read in self.scope_reads(name_node.id, scope, walk, parents, nodes):
                if any(read is b for b in bindings):
                    continue
                if not (isinstance(parents.get(read), ast.Starred) and parents[read].value is read):
                    return False
            # Single ["--artifacts-path", <expr>] local list with no extensions or starred value.
            initial = assigns[0].value
            if (not augs and isinstance(initial, (ast.List, ast.Tuple)) and len(initial.elts) == 2
                    and isinstance(initial.elts[0], ast.Constant) and initial.elts[0].value == "--artifacts-path"
                    and not isinstance(initial.elts[1], ast.Starred)):
                return True
            for stmt in [assigns[0], *augs]:
                rhs = stmt.value
                if isinstance(rhs, (ast.List, ast.Tuple)):
                    if len(rhs.elts) > 256 or not all(is_property_expr(item, scope, walk) for item in rhs.elts):
                        return False
                elif is_property_listcomp(rhs):
                    continue
                else:
                    return False
            return True

        for argument in arguments[first_star:]:
            if isinstance(argument, ast.Starred):
                if not is_msbuild_sequence(argument.value):
                    return False
            elif not is_option_flag(argument):
                return False
        if path is not None and line is not None:
            for dict_name in dict.fromkeys(exported_dicts):
                self.exported_proofs.append((path, line, "MSBuild property dictionary", self.window == path, dict_name))
        return True

    def dotnet_elements(self, expression, names, parents, nodes, depth=0):
        """Elements of a literal list, a once-bound local list, or a concatenation with a literal list."""
        if depth > 4:
            return None
        if isinstance(expression, (ast.List, ast.Tuple)):
            return list(expression.elts)
        if (isinstance(expression, ast.BinOp) and isinstance(expression.op, ast.Add)
                and isinstance(expression.right, (ast.List, ast.Tuple))):
            left = self.dotnet_elements(expression.left, names, parents, nodes, depth + 1)
            return None if left is None else [*left, *expression.right.elts]
        if not isinstance(expression, ast.Name) or not isinstance(expression.ctx, ast.Load):
            return None
        scope, walk, bindings = self.owning_scope(expression.id, expression, parents, nodes)
        if (scope is None or len(walk) > MAX_PYTHON_PROOF_NODES or len(bindings) != 1
                or not isinstance(bindings[0], ast.Name)):
            return None
        definition = parents.get(bindings[0])
        if (not isinstance(definition, ast.Assign) or len(definition.targets) != 1
                or definition.targets[0] is not bindings[0] or not isinstance(definition.value, (ast.List, ast.Tuple))):
            return None
        if isinstance(scope, ast.Module):
            # Another source could import and change a module-level list.
            return None
        # A list is mutable: every read hands it, or a concatenated copy, straight to a process API,
        # or appends an MSBuild -p:Name=... property switch when the list is a dotnet build operation.
        is_dotnet_build = (len(definition.value.elts) >= 2
                           and isinstance(definition.value.elts[0], ast.Constant)
                           and definition.value.elts[0].value == "dotnet"
                           and isinstance(definition.value.elts[1], ast.Constant)
                           and definition.value.elts[1].value in DOTNET_BUILD_OPERATIONS)

        def safe_msbuild_prop(arg):
            if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                return bool(re.match(r"^-p:[A-Za-z_][A-Za-z0-9_]*=", arg.value))
            if isinstance(arg, ast.JoinedStr) and arg.values and isinstance(arg.values[0], ast.Constant):
                return isinstance(arg.values[0].value, str) and bool(re.match(r"^-p:[A-Za-z_][A-Za-z0-9_]*=", arg.values[0].value))
            if isinstance(arg, ast.BinOp) and isinstance(arg.op, ast.Add):
                return safe_msbuild_prop(arg.left)
            return False

        extra_elts = []
        for entry in self.scope_reads(expression.id, scope, walk, parents, nodes):
            if entry is bindings[0]:
                continue
            argument = entry
            consumer = parents.get(entry)
            if (is_dotnet_build and isinstance(consumer, ast.Attribute) and consumer.value is entry
                    and consumer.attr == "append"):
                call_node = parents.get(consumer)
                if (isinstance(call_node, ast.Call) and call_node.func is consumer and not call_node.keywords
                        and len(call_node.args) == 1 and isinstance(parents.get(call_node), ast.Expr)
                        and safe_msbuild_prop(call_node.args[0])):
                    extra_elts.append(call_node.args[0])
                    continue
                return None
            if (isinstance(consumer, ast.BinOp) and consumer.left is entry and isinstance(consumer.op, ast.Add)
                    and isinstance(consumer.right, (ast.List, ast.Tuple))):
                argument, consumer = consumer, parents.get(consumer)
            if not (isinstance(consumer, ast.Call) and consumer.args and consumer.args[0] is argument
                    and self.standard_process_call(consumer, names, parents, nodes)):
                return None
        return [*definition.value.elts, *extra_elts]

    def dotnet_lookup(self, expression, path, cwd, action, roots, parents, nodes):
        """shutil.which('dotnet'), directly or through a once-bound local name, from the standard module."""
        if isinstance(expression, ast.Name) and isinstance(expression.ctx, ast.Load):
            scope, _, bindings = self.owning_scope(expression.id, expression, parents, nodes)
            # An importer can rebind a module-scope name; only a function-local binding counts.
            if (scope is None or isinstance(scope, ast.Module) or len(bindings) != 1
                    or not isinstance(bindings[0], ast.Name)):
                return False
            definition = parents.get(bindings[0])
            if not isinstance(definition, ast.Assign) or len(definition.targets) != 1 or definition.targets[0] is not bindings[0]:
                return False
            expression = definition.value
        if not (isinstance(expression, ast.Call) and not expression.keywords and len(expression.args) == 1
                and isinstance(expression.args[0], ast.Constant) and expression.args[0].value == "dotnet"
                and isinstance(expression.func, ast.Attribute) and expression.func.attr == "which"
                and isinstance(expression.func.value, ast.Name)):
            return False
        # A string patch target can replace the lookup without naming the module.
        if self.proof_memo(nodes, "which-patch", lambda: any(
                isinstance(entry, ast.Constant) and isinstance(entry.value, str) and "shutil.which" in entry.value
                for entry in nodes)):
            return False
        return (self.proof_module(expression.func.value.id, "shutil", expression.func.value, nodes, parents)
                and not self.import_module("shutil", path, cwd, action, roots=roots))

    def fixed_dotnet_argv(self, first, call, path, cwd, action, roots, names, parents, nodes, *, line=None):
        """(elements, literal executable) of a fixed dotnet build, pack, restore or msbuild argv."""
        if not call.startswith("subprocess.") or call in {"subprocess.getoutput", "subprocess.getstatusoutput"}:
            return None
        elements = self.dotnet_elements(first, names, parents, nodes)
        if not elements or len(elements) < 2:
            return None
        if not (isinstance(elements[1], ast.Constant) and elements[1].value in DOTNET_BUILD_OPERATIONS):
            return None
        if any(isinstance(item, ast.Starred) for item in elements):
            if not self.fixed_msbuild_properties(elements, first, parents, nodes, path=path, line=line):
                return None
        if isinstance(elements[0], ast.Constant) and elements[0].value == "dotnet":
            return elements, True
        if self.dotnet_lookup(elements[0], path, cwd, action, roots, parents, nodes):
            return elements, False
        return None

    def dotnet_nuget_verify_argv(self, first, call, path, cwd, action, roots, names, parents, nodes):
        """Elements of a read-only ['dotnet', 'nuget', 'verify', <package>, <safe-flags...>] argv."""
        if not call.startswith("subprocess.") or call in {"subprocess.getoutput", "subprocess.getstatusoutput"}:
            return None
        elements = self.dotnet_elements(first, names, parents, nodes)
        if not elements or len(elements) < 4 or any(isinstance(item, ast.Starred) for item in elements):
            return None
        if not (isinstance(elements[1], ast.Constant) and elements[1].value == "nuget"
                and isinstance(elements[2], ast.Constant) and elements[2].value == "verify"):
            return None
        literal_exe = isinstance(elements[0], ast.Constant) and elements[0].value == "dotnet"
        if not literal_exe and not self.dotnet_lookup(elements[0], path, cwd, action, roots, parents, nodes):
            return None
        tail = elements[3:]
        package_operands, index = 0, 0
        while index < len(tail):
            item = tail[index]
            if isinstance(item, ast.Constant):
                if not isinstance(item.value, str):
                    return None
                if item.value.startswith("-"):
                    flag, eq, _ = item.value.partition("=")
                    if flag not in DOTNET_NUGET_VERIFY_FLAGS:
                        return None
                    if flag in DOTNET_NUGET_VERIFY_VALUE_FLAGS and not eq:
                        index += 1
                        if (index >= len(tail) or not isinstance(tail[index], ast.Constant)
                                or not isinstance(tail[index].value, str) or tail[index].value.startswith("-")):
                            return None
                else:
                    package_operands += 1
            else:
                package_operands += 1
            index += 1
        if package_operands != 1:
            return None
        return elements

    def taskkill_error(self):
        """A tracked taskkill binary would shadow the Windows process-termination utility."""
        if any(posixpath.basename(item).lower() in TASKKILL_EXECUTABLES for item in self.items):
            return "unproved taskkill executable: tracked taskkill command"
        return None

    def docker_error(self):
        """A tracked Docker binary would shadow the host Docker CLI."""
        if any(posixpath.basename(item).lower() in DOCKER_EXECUTABLES for item in self.items):
            return "unproved Docker executable: tracked Docker command"
        return None

    def git_error(self):
        """A tracked Git binary would shadow the host Git CLI."""
        if any(posixpath.basename(item).lower() in GIT_EXECUTABLES for item in self.items):
            return "unproved Git executable: tracked Git command"
        return None

    def aspire_error(self):
        """A tracked Aspire binary would shadow the host Aspire CLI."""
        if any(posixpath.basename(item).lower() in ASPIRE_EXECUTABLES for item in self.items):
            return "unproved Aspire executable: tracked Aspire command"
        return None

    def dapr_error(self):
        """A tracked Dapr binary would shadow the host Dapr CLI."""
        if any(posixpath.basename(item).lower() in DAPR_EXECUTABLES for item in self.items):
            return "unproved Dapr executable: tracked Dapr command"
        return None

    def openssl_error(self):
        """A tracked OpenSSL binary would shadow the host OpenSSL CLI."""
        if any(posixpath.basename(item).lower() in OPENSSL_EXECUTABLES for item in self.items):
            return "unproved OpenSSL executable: tracked OpenSSL command"
        return None

    def python_error(self):
        """A tracked Python binary would shadow the host Python interpreter."""
        if any(posixpath.basename(item).lower() in PYTHON_EXECUTABLES for item in self.items):
            return "unproved Python executable: tracked Python command"
        return None

    def managed_assembly_argv(self, first, call, path, cwd, action, roots, names, parents, nodes):
        """Elements of a computed ['dotnet', ASSEMBLY, *data] whose ASSEMBLY ends in a literal .dll name.

        The executable is the literal dotnet or the proved shutil.which form.
        A fully literal argv keeps its ordinary rules.
        """
        if not call.startswith("subprocess.") or call in {"subprocess.getoutput", "subprocess.getstatusoutput"}:
            return None
        elements = self.dotnet_elements(first, names, parents, nodes)
        if not elements or len(elements) < 2 or any(isinstance(item, ast.Starred) for item in elements):
            return None
        literal = isinstance(elements[0], ast.Constant) and elements[0].value == "dotnet"
        if (literal and isinstance(first, (ast.List, ast.Tuple))
                and all(isinstance(item, ast.Constant) and isinstance(item.value, str) for item in elements)):
            return None
        if not self.assembly_operand(elements[1], path, cwd, action, roots, parents, nodes):
            return None
        if not literal and not self.dotnet_lookup(elements[0], path, cwd, action, roots, parents, nodes):
            return None
        return elements

    def proved_pathlib_factory(self, path, cwd, action, roots, parents, nodes):
        """Return a predicate recognizing proved stdlib pathlib.Path constructors, or None."""
        if not self.proof_namespace_safe(nodes):
            return None
        if self.import_module("pathlib", path, cwd, action, roots=roots):
            return None

        def is_argparse_type_kw(entry, consumer):
            if not (isinstance(consumer, ast.keyword) and consumer.arg == "type" and consumer.value is entry):
                return False
            call = parents.get(consumer)
            if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                    and call.func.attr == "add_argument" and isinstance(call.func.value, ast.Name)):
                return False
            if self.import_module("argparse", path, cwd, action, roots=roots):
                return False
            pname = call.func.value.id
            scope, _, p_binds = self.owning_scope(pname, call.func.value, parents, nodes)
            if scope is None or len(p_binds) != 1 or not isinstance(p_binds[0], ast.Name):
                return False
            p_def = parents.get(p_binds[0])
            if not (isinstance(p_def, ast.Assign) and len(p_def.targets) == 1 and isinstance(p_def.value, ast.Call)):
                return False
            fn = p_def.value.func
            if isinstance(fn, ast.Attribute) and fn.attr == "ArgumentParser" and isinstance(fn.value, ast.Name):
                return self.proof_module(fn.value.id, "argparse", fn.value, nodes, parents)
            if isinstance(fn, ast.Name):
                fb = self.proof_bindings(fn.id, nodes)
                decl = parents.get(fb[0]) if len(fb) == 1 else None
                return (isinstance(decl, ast.ImportFrom) and decl.module == "argparse" and not decl.level
                        and isinstance(fb[0], ast.alias) and fb[0].name == "ArgumentParser"
                        and isinstance(parents.get(decl), ast.Module))
            return False

        def safe_use(entry):
            consumer = parents.get(entry)
            return (isinstance(consumer, ast.Call) and consumer.func is entry
                    or self.annotation(entry, parents)
                    or is_argparse_type_kw(entry, consumer)
                    or (isinstance(consumer, ast.Attribute) and consumer.value is entry
                        and consumer.attr in {"cwd", "home"}
                        and isinstance(parents.get(consumer), ast.Call)
                        and parents[consumer].func is consumer
                        and not parents[consumer].args and not parents[consumer].keywords)
                    or (isinstance(consumer, ast.Call) and isinstance(consumer.func, ast.Name)
                        and consumer.func.id in {"isinstance", "issubclass"} and len(consumer.args) == 2
                        and consumer.args[1] is entry and not consumer.keywords
                        and self.unshadowed(consumer.func.id, nodes)))

        def is_factory(node):
            if isinstance(node, ast.Name):
                bindings = self.proof_bindings(node.id, nodes)
                if len(bindings) != 1 or not isinstance(bindings[0], ast.alias):
                    return False
                decl = parents.get(bindings[0])
                if (not isinstance(decl, ast.ImportFrom) or decl.module != "pathlib" or decl.level
                        or bindings[0].name != "Path" or not isinstance(parents.get(decl), ast.Module)):
                    return False
                return all(safe_use(e) for e in nodes
                           if isinstance(e, ast.Name) and isinstance(e.ctx, ast.Load) and e.id == node.id)
            if (isinstance(node, ast.Attribute) and node.attr == "Path" and isinstance(node.value, ast.Name)
                    and self.proof_import(node.value.id, "pathlib", nodes, parents)):
                return all(safe_use(e) for e in nodes
                           if isinstance(e, ast.Attribute) and e.attr == "Path"
                           and isinstance(e.value, ast.Name) and e.value.id == node.value.id)
            return False
        return is_factory

    def is_proved_pathlib_expr(self, expr, path, cwd, action, roots, parents, nodes, *, depth=0, exports=None):
        """Prove that an expression evaluates to a stdlib pathlib.Path instance."""
        if depth > 16:
            return False
        factory = self.proved_pathlib_factory(path, cwd, action, roots, parents, nodes)
        if factory is None:
            return False
        if isinstance(expr, ast.Call) and not expr.keywords and len(expr.args) == 1 and factory(expr.func):
            return True
        if (isinstance(expr, ast.Call) and not expr.keywords and not expr.args
                and isinstance(expr.func, ast.Attribute) and expr.func.attr in {"cwd", "home"}
                and factory(expr.func.value)):
            return True
        if isinstance(expr, ast.Attribute) and expr.attr == "parent":
            return self.is_proved_pathlib_expr(expr.value, path, cwd, action, roots, parents, nodes,
                                               depth=depth + 1, exports=exports)
        if (isinstance(expr, ast.Call) and isinstance(expr.func, ast.Attribute)
                and expr.func.attr in {"resolve", "with_name", "with_suffix"}):
            return self.is_proved_pathlib_expr(expr.func.value, path, cwd, action, roots, parents, nodes,
                                               depth=depth + 1, exports=exports)
        if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Div):
            return self.is_proved_pathlib_expr(expr.left, path, cwd, action, roots, parents, nodes,
                                               depth=depth + 1, exports=exports)
        if isinstance(expr, ast.BoolOp) and isinstance(expr.op, ast.Or):
            return all(self.is_proved_pathlib_expr(v, path, cwd, action, roots, parents, nodes,
                                                   depth=depth + 1, exports=exports) for v in expr.values)
        # argparse Namespace attribute registered with type=Path (`args.work_directory`).
        if isinstance(expr, ast.Attribute) and isinstance(expr.value, ast.Name):
            scope, walk, binds = self.owning_scope(expr.value.id, expr.value, parents, nodes)
            if scope is not None and len(binds) == 1 and isinstance(binds[0], ast.Name):
                defn = parents.get(binds[0])
                if (isinstance(defn, ast.Assign) and len(defn.targets) == 1 and isinstance(defn.value, ast.Call)
                        and isinstance(defn.value.func, ast.Attribute) and defn.value.func.attr == "parse_args"
                        and isinstance(defn.value.func.value, ast.Name)):
                    pname = defn.value.func.value.id
                    for call in walk:
                        if (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                                and call.func.attr == "add_argument" and isinstance(call.func.value, ast.Name)
                                and call.func.value.id == pname and call.args
                                and isinstance(call.args[0], ast.Constant) and isinstance(call.args[0].value, str)):
                            dest = call.args[0].value.lstrip("-").replace("-", "_")
                            if dest == expr.attr and any(kw.arg == "type" and factory(kw.value) for kw in call.keywords):
                                return True
        # Local helper call whose every return yields a proved pathlib.Path.
        if isinstance(expr, ast.Call) and isinstance(expr.func, ast.Name):
            helper = self.proof_function(expr.func.id, nodes, parents, nested=True)
            if helper is not None:
                returns = [n for n in ast.walk(helper) if isinstance(n, ast.Return) and self.scope_of(n, parents) is helper]
                if returns and all(r.value is not None and self.is_proved_pathlib_expr(
                        r.value, path, cwd, action, roots, parents, nodes, depth=depth + 1, exports=exports)
                        for r in returns):
                    return True
        if isinstance(expr, ast.Name) and isinstance(expr.ctx, ast.Load):
            scope, walk, binds = self.owning_scope(expr.id, expr, parents, nodes)
            if scope is None or len(binds) != 1:
                return False
            if isinstance(binds[0], ast.Name):
                defn = parents.get(binds[0])
                if isinstance(defn, (ast.Assign, ast.AnnAssign)) and defn.value is not None:
                    targets = defn.targets if isinstance(defn, ast.Assign) else [defn.target]
                    if len(targets) == 1 and targets[0] is binds[0]:
                        return self.is_proved_pathlib_expr(defn.value, path, cwd, action, roots, parents, nodes,
                                                           depth=depth + 1, exports=exports)
            elif isinstance(binds[0], ast.arg) and isinstance(scope, ast.FunctionDef):
                callers = self.wrapper_callers(scope, parents, nodes)
                if not callers:
                    return False
                positional = [*scope.args.posonlyargs, *scope.args.args]
                p_idx = next((i for i, a in enumerate(positional) if a is binds[0]), None)
                for caller in callers:
                    if any(isinstance(a, ast.Starred) for a in caller.args) or any(kw.arg is None for kw in caller.keywords):
                        return False
                    supplied = None
                    if p_idx is not None and p_idx < len(caller.args):
                        supplied = caller.args[p_idx]
                    else:
                        matches = [kw.value for kw in caller.keywords if kw.arg == binds[0].arg]
                        if len(matches) == 1:
                            supplied = matches[0]
                    if supplied is None or not self.is_proved_pathlib_expr(
                            supplied, path, cwd, action, roots, parents, nodes, depth=depth + 1, exports=exports):
                        return False
                if exports is not None and isinstance(parents.get(scope), ast.Module):
                    exports.append(("managed-assembly path helper", scope.name))
                return True
        return False

    def assembly_operand(self, operand, path, cwd, action, roots, parents, nodes, *, exports=None):
        """An application operand whose final literal text ends in .dll.

        An f-string ends in its last literal part. A division keeps its literal
        name only when the left operand is a proved pathlib path, because other
        objects can define their own division.
        """
        if (isinstance(operand, ast.Call) and isinstance(operand.func, ast.Name) and operand.func.id == "str"
                and len(operand.args) == 1 and not operand.keywords and self.unshadowed("str", nodes)):
            operand = operand.args[0]
        if isinstance(operand, ast.Name) and isinstance(operand.ctx, ast.Load):
            scope, _, binds = self.owning_scope(operand.id, operand, parents, nodes)
            if scope is not None and not isinstance(scope, ast.Module) and len(binds) == 1 and isinstance(binds[0], ast.Name):
                defn = parents.get(binds[0])
                if isinstance(defn, ast.Assign) and len(defn.targets) == 1 and defn.targets[0] is binds[0]:
                    operand = defn.value
        if isinstance(operand, ast.JoinedStr):
            operand = operand.values[-1] if operand.values else None
        elif isinstance(operand, ast.BinOp) and isinstance(operand.op, ast.Div):
            source_ok = False
            try:
                self.python_source_path(operand.left, path, cwd, action, nodes, parents, roots=roots,
                                        record_pin_error=False)
                source_ok = True
            except (ValueError, TypeError):
                pass
            if not source_ok and not self.is_proved_pathlib_expr(
                    operand.left, path, cwd, action, roots, parents, nodes, exports=exports):
                return False
            operand = operand.right
        return isinstance(operand, ast.Constant) and isinstance(operand.value, str) and operand.value.endswith(".dll")

    def assembly_base_dir(self, operand, path, cwd, action, roots, parents, nodes, names, *, exports=None):
        """Return the leftmost proved pathlib base directory of a Path / ... / '*.dll' operand, or None."""
        if (isinstance(operand, ast.Call) and isinstance(operand.func, ast.Name) and operand.func.id == "str"
                and len(operand.args) == 1 and not operand.keywords and self.unshadowed("str", nodes)):
            operand = operand.args[0]
        if isinstance(operand, ast.Name) and isinstance(operand.ctx, ast.Load):
            scope, _, binds = self.owning_scope(operand.id, operand, parents, nodes)
            if scope is not None and not isinstance(scope, ast.Module) and len(binds) == 1 and isinstance(binds[0], ast.Name):
                defn = parents.get(binds[0])
                if isinstance(defn, ast.Assign) and len(defn.targets) == 1 and defn.targets[0] is binds[0]:
                    operand = defn.value
        if not (isinstance(operand, ast.BinOp) and isinstance(operand.op, ast.Div)):
            return None
        base = operand.left
        while isinstance(base, ast.BinOp) and isinstance(base.op, ast.Div):
            base = base.left
        if any(isinstance(e, (ast.Name, ast.Attribute)) and names(ast.unparse(e)) & {"os.environ", "os.environb", "os.getenv"}
               for e in ast.walk(base)):
            return None
        if self.is_proved_pathlib_expr(base, path, cwd, action, roots, parents, nodes, exports=exports):
            return base
        return None

    def openssl_x509_argv(self, first, node, call, path, cwd, action, roots, names, parents, nodes):
        """Validate self-signed certificate generation `openssl req -x509 ...` without config/engine loading."""
        if (not isinstance(first, (ast.List, ast.Tuple)) or len(first.elts) < 3
                or any(isinstance(item, ast.Starred) for item in first.elts)
                or call in {"subprocess.getoutput", "subprocess.getstatusoutput"}):
            return False
        fixed = [item.value if isinstance(item, ast.Constant) and isinstance(item.value, str) else None
                 for item in first.elts]
        if fixed[:2] != ["openssl", "req"] or "-x509" not in fixed[2:]:
            return False
        value_flags = {"-newkey", "-keyout", "-out", "-days", "-subj", "-addext", "-key", "-in"}
        bare_flags = {"-x509", "-nodes", "-noenc", "-batch", "-new", "-sha256", "-sha384", "-sha512"}
        i = 2
        while i < len(fixed):
            flag = fixed[i]
            if flag in bare_flags:
                i += 1
            elif flag in value_flags and i + 1 < len(fixed):
                i += 2
            else:
                return False
        if any(keyword.arg == "shell" and not (
                isinstance(keyword.value, ast.Constant) and keyword.value.value in (False, None))
               for keyword in node.keywords):
            raise DeliveryError("unsupported shell execution of a fixed tool operation")
        if any(keyword.arg == "preexec_fn" and not (
                isinstance(keyword.value, ast.Constant) and keyword.value.value is None)
               for keyword in node.keywords):
            raise DeliveryError("unsupported subprocess pre-execution callback")
        if (not self.standard_process_call(node, names, parents, nodes)
                or self.import_module("subprocess", path, cwd, action, roots=roots)):
            raise DeliveryError("unproved subprocess API for OpenSSL discovery")
        err = self.openssl_error()
        if err:
            raise DeliveryError(err)
        return True

    def dotnet_selection_error(self, *, directory=True):
        """Why the .NET host could start a module-supplied host or SDK.

        A relative PATH entry or lookup result resolves in the child's working
        directory, and the host reads global.json from that directory and its
        parents. SDK version and roll-forward settings choose among installed
        SDKs; SDK search paths can name a module directory and fail.
        """
        if any(posixpath.basename(item).lower() in DOTNET_EXECUTABLES for item in self.items):
            return "unproved .NET executable: tracked dotnet command"
        if not directory:
            return None
        for item in sorted(self.items):
            if posixpath.basename(item).lower() != "global.json":
                continue
            if not self.regular(item):
                return "unproved .NET SDK selection: unsafe global.json: " + clean(item)
            try:
                document = json.loads(self.blob(item).decode("utf-8-sig"), object_pairs_hook=unique_json_object)
                # Nesting past the key-search limit is unreadable too.
                paths = json_has_key(document, "paths")
            except (ValueError, UnicodeError, RecursionError):
                return "unproved .NET SDK selection: unreadable global.json: " + clean(item)
            if paths:
                return "unproved .NET SDK selection: global.json declares SDK search paths: " + clean(item)
        return None

    def dotnet_command_error(self, *, cwd=None):
        """Why the SDK fallback for a missing application .dll could start module code.

        hostfxr runs an existing .dll operand as an application without SDK
        resolution, but routes a missing one to the SDK. That SDK is selected
        through global.json in the working directory and its parents, and it
        resolves the operand as a dotnet-prefixed command on PATH, where a
        relative entry resolves in the working directory, or as a local tool.
        """
        message = self.dotnet_selection_error()
        if message:
            return message
        for item in sorted(self.items):
            parts = item.casefold().split("/")
            if parts[-1] == "dotnet-tools.json":
                # A tool manifest inside an acquired pinned submodule is only
                # visible to a dotnet process running inside that submodule.
                pin_root = self.source_root(item)
                if pin_root is None or (cwd is not None and (cwd == pin_root or cwd.startswith(pin_root + "/"))):
                    return "unproved .NET command lookup: tracked local tool manifest: " + clean(item)
            if any(part.startswith("dotnet-") for part in parts) and DOTNET_COMMAND.search(parts[-1]):
                return "unproved .NET command lookup: tracked dotnet-prefixed command: " + clean(item)
        return None

    def fixed_dotnet_operation(self, node, path, cwd, action, roots, parents, nodes, *, directory, environment, line,
                               assembly=False):
        """Safeguards for a fixed .NET operation or managed-assembly launch reached through a computed form."""
        if any(keyword.arg == "shell" and not (isinstance(keyword.value, ast.Constant) and keyword.value.value in (False, None))
               for keyword in node.keywords):
            raise DeliveryError("unsupported shell execution of a fixed tool operation")
        if any(keyword.arg == "preexec_fn" and not (isinstance(keyword.value, ast.Constant) and keyword.value.value is None)
               for keyword in node.keywords):
            raise DeliveryError("unsupported subprocess pre-execution callback")
        if (not isinstance(node.func, ast.Attribute) or not isinstance(node.func.value, ast.Name)
                or not self.proof_module(node.func.value.id, "subprocess", node.func.value, nodes, parents)
                or self.import_module("subprocess", path, cwd, action, roots=roots)):
            raise DeliveryError("unproved subprocess API for .NET discovery")
        if isinstance(environment, dict) and any(key.upper().startswith(DOTNET_ENV_PREFIXES) for key in environment):
            raise DeliveryError("unsupported subprocess environment affecting resolution")
        message = self.dotnet_command_error() if assembly else self.dotnet_selection_error(directory=directory)
        if message:
            raise DeliveryError(message)
        if directory:
            self.dotnet_directory_sites.append((path, line, self.window == path))
        if assembly:
            self.dotnet_assembly_sites.append((path, line, self.window == path))

    def transparent_argv(self, expression, nodes):
        """The name behind P, list(P), tuple(P), list(map(str, P)) or [*P]."""
        if isinstance(expression, ast.Name):
            return expression
        if (isinstance(expression, (ast.List, ast.Tuple)) and len(expression.elts) == 1
                and isinstance(expression.elts[0], ast.Starred) and isinstance(expression.elts[0].value, ast.Name)):
            return expression.elts[0].value
        if (isinstance(expression, ast.Call) and isinstance(expression.func, ast.Name) and expression.func.id in {"list", "tuple"}
                and len(expression.args) == 1 and not expression.keywords and self.unshadowed(expression.func.id, nodes)):
            inner = expression.args[0]
            if (isinstance(inner, ast.Call) and isinstance(inner.func, ast.Name) and inner.func.id == "map"
                    and len(inner.args) == 2 and not inner.keywords and isinstance(inner.args[0], ast.Name)
                    and inner.args[0].id == "str" and self.unshadowed("map", nodes) and self.unshadowed("str", nodes)):
                inner = inner.args[1]
            return inner if isinstance(inner, ast.Name) else None
        return None

    def proved_list_sink(self, expression, names, parents, nodes):
        """Prove a built-in list sink (inline []/list(), local list, or local dict['k'] initialized to [])."""
        def is_builtin_list(node):
            return (isinstance(node, ast.List)
                    or isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "list"
                    and not node.args and not node.keywords and self.unshadowed("list", nodes))

        if is_builtin_list(expression):
            return True
        if isinstance(expression, ast.Name) and isinstance(expression.ctx, ast.Load):
            scope, walk, bindings = self.owning_scope(expression.id, expression, parents, nodes)
            if (not isinstance(scope, ast.FunctionDef) or len(walk) > MAX_PYTHON_PROOF_NODES
                    or len(bindings) != 1 or not isinstance(bindings[0], ast.Name)
                    or not self.scope_reads_safe(expression.id, scope, walk, nodes)):
                return False
            defn = parents.get(bindings[0])
            if not (isinstance(defn, ast.Assign) and len(defn.targets) == 1 and defn.targets[0] is bindings[0]
                    and is_builtin_list(defn.value)):
                return False
            return True
        if (isinstance(expression, ast.Subscript) and isinstance(expression.ctx, ast.Load)
                and isinstance(expression.value, ast.Name)
                and isinstance(expression.slice, ast.Constant) and isinstance(expression.slice.value, str)):
            dict_name, key_name = expression.value.id, expression.slice.value
            scope, walk, bindings = self.owning_scope(dict_name, expression.value, parents, nodes)
            if (not isinstance(scope, ast.FunctionDef) or len(walk) > MAX_PYTHON_PROOF_NODES
                    or len(bindings) != 1 or not isinstance(bindings[0], ast.Name)
                    or not self.scope_reads_safe(dict_name, scope, walk, nodes)):
                return False
            defn = parents.get(bindings[0])
            if not (isinstance(defn, ast.Assign) and len(defn.targets) == 1 and defn.targets[0] is bindings[0]
                    and isinstance(defn.value, ast.Dict)
                    and all(isinstance(k, ast.Constant) and isinstance(k.value, str) for k in defn.value.keys)):
                return False
            matches = [v for k, v in zip(defn.value.keys, defn.value.values) if k.value == key_name]
            if len(matches) != 1 or not is_builtin_list(matches[0]):
                return False
            for read in self.scope_reads(dict_name, scope, walk, parents, nodes):
                if read is bindings[0]:
                    continue
                r_parent = parents.get(read)
                if (isinstance(r_parent, ast.Subscript) and r_parent.value is read
                        and isinstance(r_parent.slice, ast.Constant) and isinstance(r_parent.slice.value, str)):
                    if r_parent.slice.value == key_name and not isinstance(r_parent.ctx, ast.Load):
                        return False
                    continue
                if isinstance(r_parent, ast.Attribute) and r_parent.value is read and r_parent.attr == "update":
                    u_call = parents.get(r_parent)
                    if (isinstance(u_call, ast.Call) and u_call.func is r_parent and not u_call.keywords
                            and len(u_call.args) == 1 and isinstance(u_call.args[0], ast.Dict)
                            and all(isinstance(k, ast.Constant) and isinstance(k.value, str) and k.value != key_name
                                    for k in u_call.args[0].keys)):
                        continue
                    return False
                if (isinstance(r_parent, ast.Call) and r_parent.args[:1] == [read]
                        and names(ast.unparse(r_parent.func)) == {"json.dumps"}
                        and isinstance(r_parent.func, ast.Attribute) and isinstance(r_parent.func.value, ast.Name)
                        and self.proof_module(r_parent.func.value.id, "json", r_parent.func.value, nodes, parents)):
                    continue
                return False
            return True
        return False

    def sequence_read(self, entry, parents, nodes, *, sink_params=None):
        """A read of a forwarded argv that cannot change it or pass it on."""
        parent = parents.get(entry)
        if isinstance(parent, ast.Subscript) and parent.value is entry and isinstance(parent.ctx, ast.Load):
            return True
        if isinstance(parent, ast.Compare) or isinstance(parent, (ast.For, ast.comprehension)) and parent.iter is entry:
            return True
        if isinstance(parent, ast.FormattedValue) and parent.value is entry and parent.format_spec is None:
            return True
        # Storing argv in a once-bound local log/record dict that never mutates or leaks that entry.
        if (isinstance(parent, ast.Dict) and all(isinstance(key, ast.Constant) and isinstance(key.value, str)
                                                 for key in parent.keys)):
            assign = parents.get(parent)
            if (isinstance(assign, ast.Assign) and len(assign.targets) == 1
                    and isinstance(assign.targets[0], ast.Name)):
                rec_name = assign.targets[0].id
                argv_keys = {key.value for key, val in zip(parent.keys, parent.values) if val is entry}
                scope, walk, bindings = self.owning_scope(rec_name, assign.targets[0], parents, nodes)
                if (isinstance(scope, ast.FunctionDef) and len(walk) <= MAX_PYTHON_PROOF_NODES
                        and len(bindings) == 1 and bindings[0] is assign.targets[0]
                        and self.scope_reads_safe(rec_name, scope, walk, nodes)):
                    def safe_sink(sink_name):
                        sink_scope, sink_walk, sink_bindings = self.owning_scope(sink_name, assign, parents, nodes)
                        if (sink_scope is not scope or len(sink_bindings) != 1
                                or not self.scope_reads_safe(sink_name, scope, walk, nodes)):
                            return False
                        binding = sink_bindings[0]
                        if isinstance(binding, ast.Name):
                            defn = parents.get(binding)
                            if not (isinstance(defn, ast.Assign) and len(defn.targets) == 1
                                    and defn.targets[0] is binding
                                    and (isinstance(defn.value, ast.List)
                                         or isinstance(defn.value, ast.Call)
                                         and isinstance(defn.value.func, ast.Name) and defn.value.func.id == "list"
                                         and not defn.value.args and not defn.value.keywords
                                         and self.unshadowed("list", nodes))):
                                return False
                        elif isinstance(binding, ast.arg) and sink_params is not None:
                            if binding in (scope.args.vararg, scope.args.kwarg):
                                return False
                        else:
                            return False
                        for use in self.scope_reads(sink_name, scope, walk, parents, nodes):
                            if use is binding:
                                continue
                            u_parent = parents.get(use)
                            if (isinstance(u_parent, ast.Call) and isinstance(u_parent.func, ast.Name)
                                    and u_parent.func.id == "len" and len(u_parent.args) == 1
                                    and u_parent.args[0] is use and not u_parent.keywords
                                    and self.unshadowed("len", nodes)):
                                continue
                            if (isinstance(u_parent, ast.Attribute) and u_parent.value is use
                                    and u_parent.attr == "append"):
                                append_call = parents.get(u_parent)
                                if (isinstance(append_call, ast.Call) and append_call.func is u_parent
                                        and not append_call.keywords and len(append_call.args) == 1
                                        and isinstance(append_call.args[0], ast.Name)
                                        and append_call.args[0].id == rec_name):
                                    continue
                            return False
                        if isinstance(binding, ast.arg) and sink_params is not None:
                            sink_params.add(sink_name)
                        return True

                    def safe_record_read(read):
                        r_parent = parents.get(read)
                        if (isinstance(r_parent, ast.Subscript) and r_parent.value is read
                                and isinstance(r_parent.slice, ast.Constant)
                                and isinstance(r_parent.slice.value, str)
                                and r_parent.slice.value not in argv_keys):
                            return True
                        if (isinstance(r_parent, ast.Attribute) and r_parent.value is read
                                and r_parent.attr == "get"):
                            g_call = parents.get(r_parent)
                            return (isinstance(g_call, ast.Call) and g_call.func is r_parent
                                    and not g_call.keywords and 1 <= len(g_call.args) <= 2
                                    and isinstance(g_call.args[0], ast.Constant)
                                    and isinstance(g_call.args[0].value, str)
                                    and g_call.args[0].value not in argv_keys)
                        if (isinstance(r_parent, ast.Call) and not r_parent.keywords and len(r_parent.args) == 1
                                and r_parent.args[0] is read and isinstance(r_parent.func, ast.Attribute)
                                and r_parent.func.attr == "append" and isinstance(r_parent.func.value, ast.Name)):
                            return safe_sink(r_parent.func.value.id)
                        return False

                    if all(safe_record_read(read)
                           for read in self.scope_reads(rec_name, scope, walk, parents, nodes)
                           if read is not bindings[0]):
                        return True
            return False
        if not isinstance(parent, ast.Call) or parent.keywords:
            return False
        if (isinstance(parent.func, ast.Name) and len(parent.args) == 1 and parent.args[0] is entry
                and parent.func.id in {"list", "tuple", "len", "str", "repr", "sorted", "set", "bool"}
                and self.unshadowed(parent.func.id, nodes)):
            return True
        if (isinstance(parent.func, ast.Name) and parent.func.id == "map" and len(parent.args) == 2
                and parent.args[1] is entry and isinstance(parent.args[0], ast.Name) and parent.args[0].id == "str"
                and self.unshadowed("map", nodes) and self.unshadowed("str", nodes)):
            return True
        return (isinstance(parent.func, ast.Attribute) and parent.func.attr == "join" and len(parent.args) == 1
                and parent.args[0] is entry and isinstance(parent.func.value, ast.Constant)
                and isinstance(parent.func.value.value, str))

    def wrapper_callers(self, function, parents, nodes, *, helpers=None):
        """All direct call sites of a proved wrapper, including nested wrappers passed to local helpers."""
        if self.proof_function(function.name, nodes, parents, nested=True) is function:
            return [entry for entry in nodes if isinstance(entry, ast.Call)
                    and isinstance(entry.func, ast.Name) and entry.func.id == function.name]
        enclosing = self.scope_of(function, parents)
        if (not isinstance(enclosing, ast.FunctionDef) or function.decorator_list
                or not self.proof_namespace_safe(nodes)):
            return None
        walk = list(ast.walk(enclosing))
        if len(walk) > MAX_PYTHON_PROOF_NODES or not self.scope_reads_safe(function.name, enclosing, walk, nodes):
            return None
        bindings = [b for b in self.proof_bindings(function.name, walk) if self.scope_of(b, parents) is enclosing]
        if bindings != [function]:
            return None
        callers, seen = [], set()

        def add_caller(call_node):
            if id(call_node) not in seen:
                seen.add(id(call_node))
                callers.append(call_node)

        for read in self.scope_reads(function.name, enclosing, walk, parents, nodes):
            parent = parents.get(read)
            if isinstance(parent, ast.Call) and parent.func is read:
                add_caller(parent)
                continue
            # Nested wrapper passed as a callback argument to a proved direct-call local helper.
            call_node, kw_name, pos_index = None, None, None
            if isinstance(parent, ast.Call) and any(arg is read for arg in parent.args):
                call_node = parent
                pos_index = next(index for index, arg in enumerate(parent.args) if arg is read)
            elif isinstance(parent, ast.keyword) and parent.value is read and parent.arg is not None:
                holder = parents.get(parent)
                if isinstance(holder, ast.Call):
                    call_node, kw_name = holder, parent.arg
            if (call_node is None or not isinstance(call_node.func, ast.Name)
                    or any(isinstance(arg, ast.Starred) for arg in call_node.args)
                    or any(kw.arg is None for kw in call_node.keywords)):
                return None
            helper = self.proof_function(call_node.func.id, nodes, parents, nested=True)
            if helper is None or helper is function:
                return None
            h_positional = [*helper.args.posonlyargs, *helper.args.args]
            if kw_name is None:
                if pos_index >= len(h_positional):
                    return None
                param = h_positional[pos_index]
            else:
                matches = [p for p in (*helper.args.args, *helper.args.kwonlyargs) if p.arg == kw_name]
                if len(matches) != 1:
                    return None
                param = matches[0]
            h_walk = list(ast.walk(helper))
            if (len(h_walk) > MAX_PYTHON_PROOF_NODES or self.proof_bindings(param.arg, h_walk) != [param]
                    or not self.scope_reads_safe(param.arg, helper, h_walk, nodes)):
                return None
            for h_read in self.scope_reads(param.arg, helper, h_walk, parents, nodes):
                h_parent = parents.get(h_read)
                if not (isinstance(h_parent, ast.Call) and h_parent.func is h_read):
                    return None
                add_caller(h_parent)
            if helpers is not None and isinstance(parents.get(helper), ast.Module):
                helpers.append(helper)
        return callers

    def python_call(self, call, node, path, cwd, action, roots, offset, names, parents, nodes):
        try:
            self.direct_python_call(call, node, path, cwd, action, roots, offset, names, parents, nodes)
        except DeliveryError:
            if not (call in COMMAND_APIS and call.startswith("subprocess.") and node.args
                    and self.forward_wrapper(call, node, path, cwd, action, roots, offset, names, parents, nodes)):
                raise

    def forward_wrapper(self, call, node, path, cwd, action, roots, offset, names, parents, nodes):
        """Prove a wrapper's argv, cwd or env parameter at every direct call site.

        Each call site is checked as the same subprocess call with its own
        arguments in place of those parameters, within fixed depth and variant
        budgets. The wrapper may only read its argv parameter and may only use
        its env parameter as a proved copy. Returns False when the call has no
        such parameter or the wrapper is not a proved direct-call function.
        """
        function = self.scope_of(node, parents)
        # Like a direct call, only argv may be positional: a later positional
        # (such as Popen's executable) would never be examined.
        if (not isinstance(function, ast.FunctionDef) or call in {"subprocess.getoutput", "subprocess.getstatusoutput"}
                or len(node.args) != 1 or self.works_platform_context(path, cwd, action, offset)
                or not self.standard_process_call(node, names, parents, nodes)
                or self.import_module("subprocess", path, cwd, action, roots=roots)
                or any(keyword.arg == "shell" and not (isinstance(keyword.value, ast.Constant)
                                                       and keyword.value.value in (None, False))
                       for keyword in node.keywords)):
            return False
        parameters = {item.arg: item for item in (*function.args.posonlyargs, *function.args.args,
                                                  *function.args.kwonlyargs)}
        vararg_name = function.args.vararg.arg if function.args.vararg is not None else None
        if vararg_name is not None:
            parameters[vararg_name] = function.args.vararg
        first = node.args[0]
        slots = {}
        argv = self.transparent_argv(first, nodes)
        vararg_template = False
        if argv is not None and argv.id in parameters and self.owning_scope(argv.id, argv, parents, nodes)[0] is function:
            slots["argv"] = argv.id
        elif (vararg_name is not None and isinstance(first, (ast.List, ast.Tuple))
              and sum(1 for item in first.elts if isinstance(item, ast.Starred)
                      and isinstance(item.value, ast.Name) and item.value.id == vararg_name) == 1
              and not any(isinstance(item, ast.Starred)
                          and not (isinstance(item.value, ast.Name) and item.value.id == vararg_name)
                          for item in first.elts)):
            star_node = next(item.value for item in first.elts if isinstance(item, ast.Starred))
            if self.owning_scope(vararg_name, star_node, parents, nodes)[0] is function:
                slots["argv"] = vararg_name
                argv = star_node
                vararg_template = True
        for keyword in node.keywords:
            if (keyword.arg in {"cwd", "env"} and isinstance(keyword.value, ast.Name)
                    and keyword.value.id in parameters
                    and self.owning_scope(keyword.value.id, keyword.value, parents, nodes)[0] is function):
                slots[keyword.arg] = keyword.value.id
        if not slots:
            return False
        callback_helpers = []
        callers = self.wrapper_callers(function, parents, nodes, helpers=callback_helpers)
        if callers is None:
            return False
        if not self.forward_stack:
            self.forward_budget = 0
        if function.name in self.forward_stack or len(self.forward_stack) >= MAX_FORWARDED_DEPTH:
            raise DeliveryError("unresolved forwarded wrapper: recursion or depth limit exceeded")
        walk = list(ast.walk(function))
        if len(walk) > MAX_PYTHON_PROOF_NODES:
            raise DeliveryError("unresolved forwarded wrapper: proof limit exceeded")
        inside = {id(entry) for entry in ast.walk(first)}
        sink_params = set()
        for role, name in slots.items():
            if self.proof_bindings(name, walk) != [parameters[name]]:
                raise DeliveryError("unresolved forwarded wrapper parameter: " + clean(name))

            def carrier(entry, name=name):
                return isinstance(entry, ast.Name) and entry.id == name
            uses = [entry for entry in walk if carrier(entry)]
            if role == "argv" and not all(id(entry) in inside or self.sequence_read(entry, parents, nodes,
                                                                                    sink_params=sink_params)
                                          for entry in uses):
                raise DeliveryError("unresolved forwarded wrapper argv: the wrapper changes or passes on its parameter")
            if role == "env" and not all(self.environment_use(entry, carrier, names, parents, nodes,
                                                              (*GIT_ENV_PREFIXES, *DOTNET_ENV_PREFIXES), 0)
                                         for entry in uses):
                raise DeliveryError("unresolved forwarded wrapper env: the wrapper changes or passes on its parameter")
        if not callers:
            # Callers outside this source are unknown; keep the direct diagnostic.
            return False
        if len(callers) > MAX_FORWARDED_VARIANTS:
            raise DeliveryError("unresolved forwarded wrapper callers")
        positional = [*function.args.posonlyargs, *function.args.args]
        defaults = dict(zip([item.arg for item in positional][len(positional) - len(function.args.defaults):],
                            function.args.defaults))
        defaults.update({item.arg: value for item, value in zip(function.args.kwonlyargs, function.args.kw_defaults)
                         if value is not None})
        failures = []
        for caller in callers:
            try:
                self.forward_caller(call, node, function, caller, first, argv, slots, parameters, positional, defaults,
                                    path, cwd, action, roots, offset, names, parents, nodes, sink_params=sink_params,
                                    vararg_name=vararg_name, vararg_template=vararg_template)
            except ForwardedWrapperErrors as error:
                failures.extend(error.messages)
            except DeliveryError as error:
                failures.append(clean(error))
                if self.forward_budget > MAX_FORWARDED_VARIANTS:
                    break
        if failures:
            if vararg_template:
                return False
            # One diagnostic per failing caller, each naming that caller's line.
            raise ForwardedWrapperErrors(failures)
        if isinstance(parents.get(function), ast.Module):
            self.exported_proofs.append((path, node.lineno + offset, "forwarded wrapper", self.window == path,
                                         function.name))
        for helper in dict.fromkeys(callback_helpers):
            self.exported_proofs.append((path, node.lineno + offset, "forwarded wrapper helper", self.window == path,
                                         helper.name))
        return True

    def expand_starred_varargs(self, args, caller, parents, nodes, path, offset, *, vararg_prefix=()):
        """Expand safe starred sequences in a vararg wrapper call into finite argument lists.

        Allows:
        - module-level immutable Tuple of string literals (records exported_proofs),
        - local once-bound List/Tuple of string literals (read-only),
        - enclosing `for x in (literal_string_tuples...)` loop variable,
        - hex64-validated container IDs in `docker inspect *identifiers`.
        Returns list[list[ast.expr]] or None if any starred operand is unresolved.
        """
        variants = [[]]
        is_docker_inspect = (
            len(args) == 3 and not vararg_prefix
            and isinstance(args[0], ast.Constant) and args[0].value == "docker"
            and isinstance(args[1], ast.Constant) and args[1].value == "inspect"
            and isinstance(args[2], ast.Starred)
        )
        for item in args:
            if not isinstance(item, ast.Starred):
                variants = [[*v, item] for v in variants]
                continue
            target = item.value
            if not isinstance(target, ast.Name) or not isinstance(target.ctx, ast.Load):
                return None
            if not self.proof_namespace_safe(nodes):
                return None
            scope, walk, binds = self.owning_scope(target.id, target, parents, nodes)
            if scope is None or len(walk) > MAX_PYTHON_PROOF_NODES or len(binds) != 1:
                return None
            choices = None
            if isinstance(binds[0], ast.Name):
                defn = parents.get(binds[0])
                if (isinstance(defn, ast.Assign) and len(defn.targets) == 1 and defn.targets[0] is binds[0]):
                    if isinstance(scope, ast.Module):
                        if (isinstance(defn.value, ast.Tuple) and len(defn.value.elts) <= 64
                                and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in defn.value.elts)):
                            choices = [list(defn.value.elts)]
                            self.exported_proofs.append(
                                (path, caller.lineno + offset, "module-level command tuple", self.window == path, target.id))
                    elif isinstance(defn.value, (ast.List, ast.Tuple)) and len(defn.value.elts) <= 64:
                        if (all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in defn.value.elts)
                                and all(not (isinstance(parents.get(r), (ast.Attribute, ast.Subscript))
                                             and parents[r].value is r
                                             and (isinstance(parents[r], ast.Subscript) and isinstance(parents[r].ctx, (ast.Store, ast.Del))
                                                  or isinstance(parents[r], ast.Attribute) and parents[r].attr in {"append", "extend", "insert", "pop", "remove", "clear"}))
                                        for r in self.scope_reads(target.id, scope, walk, parents, nodes) if r is not binds[0])):
                            choices = [list(defn.value.elts)]
                    elif is_docker_inspect and isinstance(scope, ast.FunctionDef):
                        # Prove every element passed re.fullmatch(r"[0-9a-f]{64}", ...) in the enclosing function
                        # and that the list is never mutated.
                        fn_text = ast.unparse(scope)
                        if (re.search(r'fullmatch\(\s*[\'"]\[0-9a-f\]\{64\}[\'"]', fn_text)
                                and all(not (isinstance(parents.get(r), (ast.Attribute, ast.Subscript))
                                             and parents[r].value is r
                                             and (isinstance(parents[r], ast.Subscript) and isinstance(parents[r].ctx, (ast.Store, ast.Del))
                                                  or isinstance(parents[r], ast.Attribute) and parents[r].attr in {"append", "extend", "insert", "pop", "remove", "clear"}))
                                        for r in self.scope_reads(target.id, scope, walk, parents, nodes) if r is not binds[0])):
                            choices = [[ast.Name(id=target.id, ctx=ast.Load())]]
                elif isinstance(defn, ast.For) and defn.target is binds[0] and not defn.orelse:
                    if (isinstance(defn.iter, (ast.Tuple, ast.List)) and defn.iter.elts
                            and len(defn.iter.elts) <= 16
                            and all(isinstance(t, (ast.Tuple, ast.List)) and len(t.elts) <= 32
                                    and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in t.elts)
                                    for t in defn.iter.elts)):
                        choices = [list(t.elts) for t in defn.iter.elts]
            if not choices:
                return None
            new_variants = []
            for base in variants:
                for ch in choices:
                    new_variants.append([*base, *ch])
            if len(new_variants) > 16:
                return None
            variants = new_variants
        return variants

    def forward_caller(self, call, node, function, caller, first, argv, slots, parameters, positional, defaults,
                       path, cwd, action, roots, offset, names, parents, nodes, *, sink_params=(),
                       vararg_name=None, vararg_template=False):
        """Prove one direct call site of a forwarding wrapper as the same subprocess call."""
        if any(keyword.arg is None for keyword in caller.keywords):
            raise DeliveryError("unresolved forwarded wrapper options at line " + str(caller.lineno + offset))
        uses_vararg = vararg_name is not None and slots.get("argv") == vararg_name
        if not uses_vararg and any(isinstance(item, ast.Starred) for item in caller.args):
            raise DeliveryError("unresolved forwarded wrapper options at line " + str(caller.lineno + offset))
        if uses_vararg and any(isinstance(item, ast.Starred) for item in caller.args[:len(positional)]):
            raise DeliveryError("unresolved forwarded wrapper options at line " + str(caller.lineno + offset))

        def argument(name):
            parameter = parameters[name]
            index = next((index for index, item in enumerate(positional) if item is parameter), None)
            if index is not None and index < len(caller.args):
                return caller.args[index]
            if not any(item is parameter for item in function.args.posonlyargs):
                matches = [keyword.value for keyword in caller.keywords if keyword.arg == name]
                if matches:
                    return matches[0]
            default = defaults.get(name)
            if isinstance(default, ast.Constant):
                return default
            raise DeliveryError("unresolved forwarded wrapper argument at line " + str(caller.lineno + offset))
        for sink_name in sink_params:
            if not self.proved_list_sink(argument(sink_name), names, parents, nodes):
                raise DeliveryError("unresolved forwarded wrapper record sink at line " + str(caller.lineno + offset))
        base_substitutes = {role: argument(name) for role, name in slots.items() if not (role == "argv" and uses_vararg)}
        if uses_vararg:
            extra_args = caller.args[len(positional):]
            if any(isinstance(item, ast.Starred) for item in extra_args):
                prefix_elts = first.elts if vararg_template else ()
                expanded_lists = self.expand_starred_varargs(extra_args, caller, parents, nodes, path, offset,
                                                             vararg_prefix=prefix_elts)
                if expanded_lists is None:
                    raise DeliveryError("unresolved forwarded wrapper options at line " + str(caller.lineno + offset))
            else:
                expanded_lists = [list(extra_args)]
            argv_candidates = []
            for extra_elts in expanded_lists:
                if vararg_template:
                    # Splice extra_elts in place of `*vararg` inside first.elts, also substituting fixed params.
                    spliced = []
                    for elt in first.elts:
                        if isinstance(elt, ast.Starred) and isinstance(elt.value, ast.Name) and elt.value.id == vararg_name:
                            spliced.extend(extra_elts)
                        else:
                            spliced.append(elt)
                    cand = ast.List(elts=spliced, ctx=ast.Load())
                else:
                    cand = ast.List(elts=extra_elts, ctx=ast.Load())
                ast.copy_location(cand, caller)
                argv_candidates.append(cand)
        else:
            argv_candidates = [base_substitutes.get("argv", first)]
            if "argv" in base_substitutes and first is not argv and isinstance(base_substitutes["argv"], ast.Constant):
                # list(...), tuple(...) and [*...] would split a string into one-character words.
                raise DeliveryError("unresolved forwarded wrapper argv at line " + str(caller.lineno + offset))

        for argv_expr in argv_candidates:
            substitutes = dict(base_substitutes)
            if uses_vararg:
                substitutes["argv"] = argv_expr
            keywords = [ast.keyword(arg=keyword.arg, value=substitutes[keyword.arg]) if keyword.arg in substitutes
                        else keyword for keyword in node.keywords]
            synthetic = ast.Call(func=node.func, args=[argv_expr], keywords=keywords)
            ast.copy_location(synthetic, caller)
            self.forward_budget += 1
            if self.forward_budget > MAX_FORWARDED_VARIANTS:
                raise DeliveryError("forwarded wrapper expansion limit exceeded")
            parents[synthetic] = caller
            self.forward_stack += (function.name,)
            prefix = f"forwarded wrapper call at line {caller.lineno + offset}: "
            try:
                self.python_call(call, synthetic, path, cwd, action, roots, offset, names, parents, nodes)
                if "argv" in substitutes:
                    self.forwarded_argvs[id(substitutes["argv"])] = substitutes["argv"]
            except ForwardedWrapperErrors as error:
                # A wrapper this caller forwards through failed at several of its own callers.
                raise ForwardedWrapperErrors([prefix + message for message in error.messages]) from None
            except DeliveryError as error:
                raise DeliveryError(prefix + clean(error)) from None
            finally:
                self.forward_stack = self.forward_stack[:-1]
                del parents[synthetic]
            directory = substitutes.get("cwd")
            if "argv" in substitutes and isinstance(directory, ast.Constant) and isinstance(directory.value, str):
                # Rule 1 also applies under the caller's literal working directory.
                try:
                    resolved = self.resolve(directory.value, path=path, cwd=cwd, action=action, allow_root=True,
                                            record_pin_error=False)
                except DeliveryError:
                    continue
                literals = [(entry.lineno + offset, entry.value) for entry in ast.walk(substitutes["argv"])
                            if isinstance(entry, ast.Constant) and isinstance(entry.value, str)]
                self.include(literals, path, resolved, action, self.bases(path, action, [cwd, resolved]))

    def direct_python_call(self, call, node, path, cwd, action, roots, offset, names, parents, nodes):
        if self.works_platform_context(path, cwd, action, offset):
            callsite = (path, node.lineno, call)
            target = self.works_platform_targets.get(callsite)
            if target is not None:
                source, language = target
                if call in UNSUPPORTED_CALLS:
                    # The reviewed loader imports this exact source.
                    self.import_edge(source, path)
                    self.opaque_record(path, target=source)
                self.add(source, language, cwd, action)
                return
            if callsite in WORKS_PLATFORM_GIT_CALLS:
                return
        if (self.works_platform_export_context(path, cwd, action, offset)
                and (path, node.lineno, call) in WORKS_PLATFORM_EXPORT_GIT_CALLS):
            return
        if (call == "importlib.util.spec_from_file_location" and len(node.args) == 2 and not node.keywords
                and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)
                and MODULE.fullmatch(node.args[0].value)
                and not self.import_module("importlib", path, cwd, action, roots=roots)):
            try:
                resolved = self.python_source_path(node.args[1], path, cwd, action, nodes, parents, roots=roots)
            except (ValueError, TypeError):
                resolved = None
            if resolved is not None and self.regular(resolved):
                self.language(resolved, "python")
                self.import_edge(resolved, path)
                self.add(resolved, "python", cwd, action, python_roots=roots)
                # Track structured module binding `spec = spec_from_file_location(...); mod = module_from_spec(spec); spec.loader.exec_module(mod)`
                # so name_reachers knows which attributes of the loaded module this importer actually reaches.
                structured = False
                assign = parents.get(node)
                if (isinstance(assign, ast.Assign) and len(assign.targets) == 1
                        and isinstance(assign.targets[0], ast.Name)):
                    spec_var = assign.targets[0]
                    scope, walk, s_binds = self.owning_scope(spec_var.id, spec_var, parents, nodes)
                    if scope is not None and len(s_binds) == 1 and s_binds[0] is spec_var:
                        mod_var = None
                        spec_ok = True
                        ignore_mod_reads = []
                        for r in self.scope_reads(spec_var.id, scope, walk, parents, nodes):
                            if r is spec_var:
                                continue
                            rp = parents.get(r)
                            if (isinstance(rp, ast.Call) and len(rp.args) == 1 and rp.args[0] is r and not rp.keywords
                                    and "importlib.util.module_from_spec" in names(ast.unparse(rp.func))):
                                m_assign = parents.get(rp)
                                if (isinstance(m_assign, ast.Assign) and len(m_assign.targets) == 1
                                        and isinstance(m_assign.targets[0], ast.Name) and mod_var is None):
                                    mod_var = m_assign.targets[0]
                                    continue
                                spec_ok = False
                                break
                            if isinstance(rp, ast.Compare) and rp.left is r:
                                continue
                            if isinstance(rp, ast.Attribute) and rp.value is r and rp.attr == "loader":
                                lp = parents.get(rp)
                                if isinstance(lp, ast.Compare) and lp.left is rp:
                                    continue
                                if (isinstance(lp, ast.Attribute) and lp.value is rp and lp.attr == "exec_module"
                                        and isinstance(parents.get(lp), ast.Call) and parents[lp].func is lp
                                        and len(parents[lp].args) == 1 and not parents[lp].keywords
                                        and isinstance(parents[lp].args[0], ast.Name)):
                                    ignore_mod_reads.append(id(parents[lp].args[0]))
                                    continue
                                spec_ok = False
                                break
                            if isinstance(rp, ast.Attribute) and rp.value is r and rp.attr == "name":
                                np = parents.get(rp)
                                if (isinstance(np, ast.Subscript) and np.slice is rp and isinstance(np.ctx, ast.Store)
                                        and "sys.modules" in names(ast.unparse(np.value))):
                                    n_assign = parents.get(np)
                                    if isinstance(n_assign, ast.Assign) and isinstance(n_assign.value, ast.Name):
                                        ignore_mod_reads.append(id(n_assign.value))
                                    continue
                                spec_ok = False
                                break
                            spec_ok = False
                            break
                        if spec_ok and mod_var is not None:
                            m_scope, m_walk, m_binds = self.owning_scope(mod_var.id, mod_var, parents, nodes)
                            if m_scope is scope and len(m_binds) == 1 and m_binds[0] is mod_var:
                                reflection = path in self.namespace_reflection
                                self.file_module_record(path, node, resolved, mod_var.id, m_scope, m_walk,
                                                        parents, nodes, reflection, ignore_reads=ignore_mod_reads)
                                structured = True
                if not structured:
                    self.opaque_record(path, target=resolved)
                return
        if call.startswith(UNSUPPORTED_PREFIXES) or call in UNSUPPORTED_CALLS:
            if call in UNSUPPORTED_CALLS:
                # A file loader or executed source text can import any module.
                self.unresolved_import(path, node.lineno + offset)
            raise DeliveryError("unsupported Python process/import API: " + clean(call))
        if call in {"importlib.import_module", "__import__"}:
            if not node.args or not isinstance(node.args[0], ast.Constant):
                raise DeliveryError("unresolved computed Python import")
            self.import_module(node.args[0].value, path, cwd, action, roots=roots)
        if call in COMMAND_APIS:
            # runpy returns the executed module's globals unless the call's value is discarded.
            namespace = call.startswith("runpy.") and not isinstance(parents.get(node), ast.Expr)
            if not node.args:
                if namespace:
                    self.unresolved_import(path, node.lineno + offset)
                raise DeliveryError("unresolved Python script invocation")
            first = node.args[0]
            git_argv = ()
            target_cwd = cwd
            # Workflow command file variables a proved env copy removes from the child.
            unset = frozenset()
            if call.startswith("subprocess."):
                if len(node.args) > 1:
                    raise DeliveryError("unresolved subprocess positional/options expansion")
                git_argv = self.git_subprocess_argv(first, node, call, path, cwd, action, roots, parents, nodes, offset)
                dotnet = None if git_argv else self.fixed_dotnet_argv(first, call, path, cwd, action, roots,
                                                                      names, parents, nodes, line=node.lineno + offset)
                nuget_verify = (None if git_argv or dotnet is not None else
                                self.dotnet_nuget_verify_argv(first, call, path, cwd, action, roots,
                                                              names, parents, nodes))
                # dotnet with an application .dll; a computed cwd requires matching a proved pathlib base dir.
                assembly_exports = []
                assembly = (None if git_argv or dotnet is not None or nuget_verify is not None else
                            self.managed_assembly_argv(first, call, path, cwd, action, roots, names, parents, nodes))
                assembly_dir = (self.assembly_base_dir(assembly[1], path, cwd, action, roots, parents, nodes, names,
                                                       exports=assembly_exports)
                                if assembly is not None else None)
                directory_data, literal_env, exports = False, None, [*assembly_exports]
                keywords = self.conditional_env_keywords(node.keywords) if git_argv else node.keywords
                if any(keyword.arg is None for keyword in keywords):
                    raise DeliveryError("unresolved subprocess positional/options expansion")
                for keyword in keywords:
                    if keyword.arg not in {"cwd", "executable", "shell", "env"}:
                        continue
                    if keyword.arg == "env":
                        if git_argv and self.works_platform_context(path, cwd, action, offset):
                            # The reviewed materializers preserve the job's executable lookup.
                            continue
                        if self.copied_environment(keyword.value, node, parents, nodes, names,
                                                   protected_process_prefixes=GIT_ENV_PREFIXES if git_argv
                                                   else DOTNET_ENV_PREFIXES if dotnet or nuget_verify or assembly else (),
                                                   exports=exports,
                                                   path=path if offset == 0 else None, cwd=cwd, roots=roots,
                                                   line=node.lineno + offset):
                            unset = self.environment_removals(keyword.value, parents, nodes, names)
                            continue
                    try:
                        option = ast.literal_eval(keyword.value)
                    except (ValueError, TypeError):
                        try:
                            if keyword.arg != "cwd":
                                raise ValueError("not a source-relative directory")
                            option = "$GITHUB_WORKSPACE/" + self.python_source_path(
                                keyword.value, path, cwd, action, nodes, parents, roots=roots,
                                record_pin_error=not (git_argv or dotnet))
                        except (ValueError, TypeError):
                            if (git_argv or dotnet) and keyword.arg == "cwd":
                                # Git and fixed .NET operations treat the directory as data.
                                directory_data = True
                                continue
                            if (assembly is not None and keyword.arg == "cwd" and assembly_dir is not None
                                    and ast.unparse(keyword.value) == ast.unparse(assembly_dir)):
                                continue
                            raise DeliveryError("unresolved computed subprocess " + keyword.arg) from None
                    if keyword.arg == "cwd" and option is not None:
                        if not isinstance(option, str):
                            raise DeliveryError("unresolved subprocess cwd")
                        try:
                            target_cwd = self.resolve(option, path=path, cwd=cwd, action=action, allow_root=True)
                        except DeliveryError as error:
                            raise DeliveryError("unsafe subprocess cwd: " + clean(error)) from None
                        for component in (PurePosixPath(target_cwd), *PurePosixPath(target_cwd).parents):
                            if str(component) in self.items and str(component) not in self.pins:
                                raise DeliveryError("unsafe subprocess working directory: " + clean(option))
                        if target_cwd != "." and target_cwd not in self.directories:
                            raise DeliveryError("missing committed subprocess working directory: " + clean(option))
                    elif keyword.arg == "executable" and option is not None:
                        raise DeliveryError("unsupported alternate subprocess executable")
                    elif keyword.arg == "env" and option is not None:
                        literal_env = option
                        if (not isinstance(option, dict) or any(not isinstance(key, str) or not isinstance(value, str)
                                                              for key, value in option.items())
                                or any(key.upper() in ENVIRONMENT_PROTECTED or
                                       git_argv and key.upper().startswith(GIT_ENV_PREFIXES)
                                       and key.upper() not in SAFE_GIT_ENV_KEYS
                                       for key in option)):
                            raise DeliveryError("unsupported subprocess environment affecting resolution")
                    elif keyword.arg == "shell" and option not in (None, False, True):
                        raise DeliveryError("unresolved subprocess shell option")
                for proof, exported_name in exports:
                    self.exported_proofs.append((path, node.lineno + offset, proof, self.window == path, exported_name))
                if assembly is not None:
                    self.fixed_dotnet_operation(node, path, cwd, action, roots, parents, nodes, directory=False,
                                                environment=literal_env, line=node.lineno + offset, assembly=True)
                    return
                if nuget_verify is not None:
                    self.fixed_dotnet_operation(node, path, cwd, action, roots, parents, nodes, directory=True,
                                                environment=literal_env, line=node.lineno + offset)
                    return
                if dotnet is not None and (directory_data or not dotnet[1]
                                           or not isinstance(first, (ast.List, ast.Tuple))
                                           or any(isinstance(item, ast.Starred) for item in dotnet[0])):
                    self.fixed_dotnet_operation(node, path, cwd, action, roots, parents, nodes, directory=directory_data,
                                                environment=literal_env, line=node.lineno + offset)
                    return
                if git_argv:
                    if any(keyword.arg == "shell" and not (isinstance(keyword.value, ast.Constant)
                           and keyword.value.value in (None, False)) for keyword in keywords):
                        raise DeliveryError("unsupported shell execution of a Git operation")
                    if any(keyword.arg == "preexec_fn" and not (isinstance(keyword.value, ast.Constant)
                           and keyword.value.value is None) for keyword in keywords):
                        raise DeliveryError("unsupported subprocess pre-execution callback")
                    self.include_git_operands(git_argv, path, target_cwd, action, node.lineno + offset)
                    return
                if self.discover_python_file_argv(first, node, call, path, target_cwd, action, roots, names, parents, nodes, offset):
                    return
                if self.openssl_x509_argv(first, node, call, path, cwd, action, roots, names, parents, nodes):
                    self.openssl_sites.append((path, node.lineno + offset, self.window == path))
                    return
            if isinstance(first, (ast.List, ast.Tuple)) and first.elts:
                fixed = [item.value if isinstance(item, ast.Constant) else None for item in first.elts]
                if fixed[:1] == ["dotnet"] and len(fixed) > 1:
                    compiler = fixed[1] in DOTNET_BUILD_OPERATIONS
                    named_tool = fixed[1:3] == ["tool", "run"] and len(fixed) > 3 and isinstance(fixed[3], str)
                    expanded = any(isinstance(item, ast.Starred) for item in first.elts)
                    if (compiler or named_tool) and not expanded:
                        if any(keyword.arg == "shell" and not (
                                isinstance(keyword.value, ast.Constant) and keyword.value.value in (False, None))
                               for keyword in node.keywords):
                            raise DeliveryError("unsupported shell execution of a fixed tool operation")
                        return
            if (isinstance(first, ast.Name) or isinstance(first, (ast.List, ast.Tuple))
                    and any(isinstance(item, ast.Starred) for item in first.elts)):
                try:
                    if (not call.startswith("subprocess.") or not isinstance(node.func, ast.Attribute)
                            or not isinstance(node.func.value, ast.Name)
                            or not self.proof_import(node.func.value.id, "subprocess", nodes, parents)
                            or self.import_module("subprocess", path, cwd, action, roots=roots)):
                        raise ValueError("untrusted forwarded subprocess namespace")
                    if any(keyword.arg == "shell" and not (isinstance(keyword.value, ast.Constant)
                            and keyword.value.value in (None, False)) for keyword in node.keywords):
                        raise ValueError("unsupported forwarded shell option")
                    wrappers = []
                    variants = self.forwarded_argv(first, first, parents, nodes, wrappers)
                    for variant in variants:
                        if variant and isinstance(variant[0], ast.Constant) and variant[0].value == "git":
                            raise ValueError("unsupported forwarded Git mode or operands")
                        command = [ast.literal_eval(item) for item in variant]
                        if not command or not all(isinstance(item, str) for item in command):
                            raise ValueError("unresolved forwarded executable or argument")
                        self.commands(path, shlex.join(command), target_cwd, action, offset=node.lineno - 1 + offset,
                                      unset=unset)
                    self.export_wrappers(wrappers, path, node.lineno + offset, parents)
                    return
                except (ValueError, TypeError, SyntaxError):
                    raise DeliveryError("unresolved computed Python script invocation; unsafe or unresolved forwarding") from None
            if isinstance(first, (ast.List, ast.Tuple)) and not any(isinstance(item, ast.Starred) for item in first.elts):
                fixed = [item.value if isinstance(item, ast.Constant) else None for item in first.elts]
                docker_data = fixed[:1] == ["docker"] and any(
                    len(fixed) == len(pattern) and all(word is None or actual == word
                                                       for actual, word in zip(fixed, pattern))
                    for pattern in DOCKER_DATA_OPERATIONS)
                if docker_data:
                    if any(keyword.arg == "shell" and not (
                            isinstance(keyword.value, ast.Constant) and keyword.value.value in (False, None))
                           for keyword in node.keywords):
                        raise DeliveryError("unsupported shell execution of a fixed tool operation")
                    if call in {"subprocess.getoutput", "subprocess.getstatusoutput"}:
                        raise DeliveryError("unsupported shell execution of a fixed tool operation")
                    if (not isinstance(node.func, ast.Attribute) or not isinstance(node.func.value, ast.Name)
                            or not self.proof_import(node.func.value.id, "subprocess", nodes, parents)
                            or self.import_module("subprocess", path, cwd, action, roots=roots)):
                        raise DeliveryError("unproved subprocess API for Docker discovery")
                    message = self.docker_error()
                    if message:
                        raise DeliveryError(message)
                    if any(keyword.arg == "preexec_fn" and not (
                            isinstance(keyword.value, ast.Constant) and keyword.value.value is None)
                           for keyword in node.keywords):
                        raise DeliveryError("unsupported subprocess pre-execution callback")
                    self.docker_sites.append((path, node.lineno + offset, self.window == path))
                    return
                taskkill_data = (bool(fixed) and isinstance(fixed[0], str)
                                 and fixed[0].lower() in {"taskkill", "taskkill.exe"}
                                 and any(len(fixed) == len(pattern)
                                         and all(word is None or (isinstance(actual, str) and actual.upper() == word.upper())
                                                 for actual, word in zip(fixed[1:], pattern[1:]))
                                         for pattern in TASKKILL_OPERATIONS))
                if taskkill_data:
                    if any(keyword.arg == "shell" and not (
                            isinstance(keyword.value, ast.Constant) and keyword.value.value in (False, None))
                           for keyword in node.keywords):
                        raise DeliveryError("unsupported shell execution of a fixed tool operation")
                    if call in {"subprocess.getoutput", "subprocess.getstatusoutput"}:
                        raise DeliveryError("unsupported shell execution of a fixed tool operation")
                    if (not self.standard_process_call(node, names, parents, nodes)
                            or self.import_module("subprocess", path, cwd, action, roots=roots)):
                        raise DeliveryError("unproved subprocess API for taskkill discovery")
                    message = self.taskkill_error()
                    if message:
                        raise DeliveryError(message)
                    if any(keyword.arg == "preexec_fn" and not (
                            isinstance(keyword.value, ast.Constant) and keyword.value.value is None)
                           for keyword in node.keywords):
                        raise DeliveryError("unsupported subprocess pre-execution callback")
                    self.taskkill_sites.append((path, node.lineno + offset, self.window == path))
                    return
            # sys.executable first, or right after a leading env unset prefix.
            interpreter = self.argv_interpreter(first.elts, names) if isinstance(first, (ast.List, ast.Tuple)) else None
            try:
                if interpreter is not None:
                    # sys.executable, or an alias of it, is the Python interpreter.
                    value = [*(ast.literal_eval(element) for element in first.elts[:interpreter]), "python",
                             *(ast.literal_eval(element) for element in first.elts[interpreter + 1:])]
                else:
                    value = ast.literal_eval(first)
            except (ValueError, TypeError, SyntaxError):
                # A native immutable pathlib operand can name a tracked script
                # without being a single Python string literal. Preserve its
                # workspace anchor when the subprocess has a different cwd.
                try:
                    def operand(element):
                        try:
                            return ast.literal_eval(element)
                        except (ValueError, TypeError):
                            target = self.python_source_path(element, path, cwd, action, nodes, parents, roots=roots)
                            if not self.regular(target) or self.script_format(target) not in SCRIPTS:
                                raise ValueError("computed operand is not a committed script")
                            return "$GITHUB_WORKSPACE/" + target

                    if isinstance(first, (ast.List, ast.Tuple)):
                        value = []
                        for index, element in enumerate(first.elts):
                            if index == interpreter and "sys.executable" in names(ast.unparse(element)):
                                if (not isinstance(element, ast.Attribute) or not isinstance(element.value, ast.Name)
                                        or not self.proof_import(element.value.id, "sys", nodes, parents)):
                                    raise ValueError("untrusted Python interpreter binding")
                                value.append("python")
                            else:
                                value.append(operand(element))
                    elif call == "runpy.run_path":
                        value = operand(first)
                    else:
                        raise ValueError("unsupported computed invocation")
                except (ValueError, TypeError, SyntaxError):
                    if call.startswith("runpy.") and namespace:
                        self.unresolved_import(path, node.lineno + offset)
                    raise DeliveryError("unresolved computed Python script invocation") from None
            if call == "runpy.run_module":
                if namespace:
                    if isinstance(value, str) and MODULE.fullmatch(value):
                        self.import_name(path, value)
                        self.opaque_record(path, refers=tuple(value.casefold().split(".")))
                    else:
                        self.unresolved_import(path, node.lineno + offset)
                self.import_module(value, path, cwd, action, roots=roots, required=True, execute=True)
            elif call == "runpy.run_path":
                bases = self.bases(path, action, [cwd, *roots])
                for resolved in self.targets(value, path=path, cwd=cwd, action=action, bases=bases):
                    self.language(resolved, "python")
                    if namespace:
                        self.import_edge(resolved, path)
                        self.opaque_record(path, target=resolved)
                    self.add(resolved, "python", cwd, action, python_roots=roots)
            elif isinstance(value, str):
                self.commands(path, value, target_cwd, action, offset=node.lineno - 1 + offset)
            elif isinstance(value, (list, tuple)) and all(isinstance(v, str) for v in value):
                # A proved copy applies to the argv itself, never to a shell command line.
                argv = (isinstance(first, (ast.List, ast.Tuple)) and call.startswith("subprocess.")
                        and call not in {"subprocess.getoutput", "subprocess.getstatusoutput"}
                        and not any(keyword.arg == "shell" and not (isinstance(keyword.value, ast.Constant)
                                                                    and keyword.value.value in (None, False))
                                    for keyword in node.keywords))
                self.commands(path, shlex.join(value), target_cwd, action, offset=node.lineno - 1 + offset,
                              unset=unset if argv else frozenset())
            else:
                raise DeliveryError("unresolved Python subprocess target")

    def owner(self, path):
        """A dormant file's action context is its nearest ancestor holding an action."""
        for parent in PurePosixPath(path).parents:
            directory = str(parent)
            if not (directory + "/").startswith(".github/actions/"):
                break
            if directory + "/action.yml" in self.items or directory + "/action.yaml" in self.items:
                return directory
        return str(PurePosixPath(path).parent)

    def discover(self):
        for root in (".github", ".github/actions"):
            # ls-tree -r returns this exact name only for a blob or gitlink,
            # never a directory. A substituted scope root is not empty scope.
            if root in self.items:
                self.error(root, 1, "unsafe action directory (blob/symlink/gitlink)")
        for path in sorted(self.items):
            if path.startswith(".github/actions/"):
                try:
                    safe_path(path)
                    if not self.regular(path):
                        raise DeliveryError("unsafe action source (symlink/gitlink)")
                    fmt = FORMATS.get(PurePosixPath(path).suffix.lower())
                    if fmt:
                        self.add(path, fmt, action=self.owner(path))
                    elif self.blob(path).split(b"\n", 1)[0].startswith(b"#!"):
                        self.add(path, action=self.owner(path))
                except (ValueError, UnicodeError) as error:
                    self.error(path, 1, str(error))
        while self.queue:
            path, cwd, action, python_roots, sourced, bash_syntax = self.queue.popleft()
            try:
                item = self.files[path]
                if PurePosixPath(path).name in {"action.yml", "action.yaml"}:
                    self.action(path, item["text"])
                elif item["format"] == "python":
                    self.python(path, item["text"], cwd, action, roots=python_roots)
                elif item["format"] in {"javascript", "typescript"}:
                    self.javascript(path, item["text"], cwd, action)
                elif item["format"] in {"bash", "powershell"}:
                    self.commands(path, item["text"], cwd, action, powershell=item["format"] == "powershell", sourced=sourced,
                                  bash_syntax=bash_syntax)
            except (ValueError, UnicodeError, RecursionError) as error:
                self.error(path, 1, "discovery failed: " + clean(error))
                if self.files.get(path, {}).get("format") == "python":
                    self.unresolved_import(path, 1)
        # Who can import each selected source, by name under any search path.
        importers, unresolved = self.import_index(), set(self.unresolved_imports)
        sources, observations = self.test_sources(importers), set()
        # Test sources that keep the boundary only if every unittest invocation
        # reaching them started without the workflow command file variables.
        inheriting = self.test_sources(importers, inheriting=True) - sources
        # A test source whose literal text names a workflow command file keeps
        # its boundary sites errors: a child it starts could write that file.
        boundary = sources - self.workflow_text
        # Verify cross-module forwarded env parameters before exported/helper proofs
        # so caller-side helpers and module-level/instance env copies are checked too.
        for (def_path, line, func_name, param_name, param_index, kwonly,
             has_none_default, prefixes, site) in self.forwarded_env_proofs:
            reachers = self.name_reachers(def_path, func_name, importers)
            def_components = self.module_components(def_path)
            failed, boundary_only = False, False
            if unresolved - boundary:
                failed = True
            elif unresolved & boundary:
                boundary_only = True
            total_callers = 0
            if not failed:
                for caller_path in sorted({def_path} | reachers):
                    in_boundary = caller_path in boundary and caller_path != def_path
                    parsed = self.parse_python_source(caller_path)
                    if parsed is None:
                        if in_boundary:
                            boundary_only = True
                            continue
                        failed = True
                        break
                    _, c_parents, c_nodes, c_names = parsed
                    if not self.proof_namespace_safe(c_nodes):
                        if in_boundary:
                            boundary_only = True
                            continue
                        failed = True
                        break
                    c_cwd, c_roots = self.python_context.get(
                        caller_path, (".", (str(PurePosixPath(caller_path).parent),)))
                    calls, unsafe_ref = [], False
                    if caller_path == def_path:
                        if len(self.proof_bindings(func_name, c_nodes)) != 1:
                            unsafe_ref = True
                        else:
                            for entry in c_nodes:
                                if isinstance(entry, ast.Name) and isinstance(entry.ctx, ast.Load) and entry.id == func_name:
                                    holder = c_parents.get(entry)
                                    if isinstance(holder, ast.Call) and holder.func is entry:
                                        calls.append(holder)
                                    else:
                                        unsafe_ref = True
                                        break
                    else:
                        direct_names, mod_names = set(), set()
                        for entry in c_nodes:
                            if isinstance(entry, ast.ImportFrom):
                                if entry.module:
                                    target = self.resolve_local_module(entry.module, caller_path, c_cwd, c_roots, entry.level)
                                    parts = tuple(entry.module.casefold().split("."))
                                    matches = (target == def_path
                                               or (target is None and def_components is not None
                                                   and def_components[-len(parts):] == parts))
                                    if matches:
                                        for alias in entry.names:
                                            if alias.name == "*":
                                                unsafe_ref = True
                                            elif alias.name == func_name:
                                                direct_names.add(alias.asname or alias.name)
                                elif entry.level > 0:
                                    # Relative "from . import name": module import or package __init__ symbol.
                                    base_dir = str(PurePosixPath(caller_path).parent)
                                    valid_rel = True
                                    for _ in range(entry.level - 1):
                                        if base_dir in {".", ""}:
                                            valid_rel = False
                                            break
                                        base_dir = str(PurePosixPath(base_dir).parent)
                                    pkg_init = posixpath.normpath(posixpath.join(base_dir, "__init__.py")) if valid_rel else None
                                    for alias in entry.names:
                                        if alias.name == "*":
                                            unsafe_ref = True
                                            continue
                                        if valid_rel and pkg_init == def_path and alias.name == func_name:
                                            direct_names.add(alias.asname or alias.name)
                                        elif valid_rel:
                                            target = self.resolve_local_module(alias.name, caller_path, c_cwd, c_roots, entry.level)
                                            if target == def_path:
                                                mod_names.add(alias.asname or alias.name)
                            elif isinstance(entry, ast.Import):
                                for alias in entry.names:
                                    target = self.resolve_local_module(alias.name, caller_path, c_cwd, c_roots)
                                    parts = tuple(alias.name.casefold().split("."))
                                    matches = (target == def_path
                                               or (target is None and def_components is not None
                                                   and def_components[-len(parts):] == parts))
                                    if matches:
                                        if alias.asname is None and "." in alias.name:
                                            unsafe_ref = True
                                        else:
                                            mod_names.add(alias.asname or alias.name)
                        if not unsafe_ref and not direct_names and not mod_names:
                            unsafe_ref = True
                        for local_name in direct_names:
                            # Transitive re-export of a directly imported name fails closed.
                            reexported = self.name_reachers(caller_path, local_name, importers)
                            if reexported:
                                if reexported <= boundary:
                                    boundary_only = True
                                else:
                                    unsafe_ref = True
                                    break
                            if len(self.proof_bindings(local_name, c_nodes)) != 1:
                                unsafe_ref = True
                                break
                            for entry in c_nodes:
                                if isinstance(entry, ast.Name) and isinstance(entry.ctx, ast.Load) and entry.id == local_name:
                                    holder = c_parents.get(entry)
                                    if isinstance(holder, ast.Call) and holder.func is entry:
                                        calls.append(holder)
                                    else:
                                        unsafe_ref = True
                                        break
                        for mod_name in mod_names:
                            reexported = self.name_reachers(caller_path, mod_name, importers)
                            if reexported:
                                if reexported <= boundary:
                                    boundary_only = True
                                else:
                                    unsafe_ref = True
                                    break
                            if len(self.proof_bindings(mod_name, c_nodes)) != 1:
                                unsafe_ref = True
                                break
                            for entry in c_nodes:
                                if isinstance(entry, ast.Name) and isinstance(entry.ctx, ast.Load) and entry.id == mod_name:
                                    holder = c_parents.get(entry)
                                    if not (isinstance(holder, ast.Attribute) and holder.value is entry
                                            and isinstance(holder.ctx, ast.Load)):
                                        unsafe_ref = True
                                        break
                                    if holder.attr == func_name:
                                        call_holder = c_parents.get(holder)
                                        if isinstance(call_holder, ast.Call) and call_holder.func is holder:
                                            calls.append(call_holder)
                                        else:
                                            unsafe_ref = True
                                            break
                    if not unsafe_ref:
                        for call_node in calls:
                            total_callers += 1
                            if ((not kwonly and any(isinstance(a, ast.Starred) for a in call_node.args))
                                    or any(kw.arg is None for kw in call_node.keywords)):
                                unsafe_ref = True
                                break
                            if not kwonly and param_index is not None and param_index < len(call_node.args):
                                supplied = call_node.args[param_index]
                            else:
                                matches = [kw.value for kw in call_node.keywords if kw.arg == param_name]
                                if len(matches) > 1:
                                    unsafe_ref = True
                                    break
                                if matches:
                                    supplied = matches[0]
                                elif has_none_default:
                                    supplied = None
                                else:
                                    unsafe_ref = True
                                    break
                            if supplied is None or (isinstance(supplied, ast.Constant) and supplied.value is None):
                                continue
                            caller_exports = []
                            if not self.copied_environment(
                                    supplied, call_node, c_parents, c_nodes, c_names,
                                    protected_process_prefixes=prefixes, exports=caller_exports,
                                    path=caller_path, cwd=c_cwd, roots=c_roots, line=call_node.lineno,
                                    allow_forwarded_param=False):
                                unsafe_ref = True
                                break
                            for proof, exported_name in caller_exports:
                                self.exported_proofs.append(
                                    (caller_path, call_node.lineno, proof, in_boundary, exported_name))
                    if unsafe_ref:
                        if in_boundary:
                            boundary_only = True
                        else:
                            failed = True
                            break
            if not failed and total_callers == 0:
                failed = True
            message = "local-script discovery: unresolved computed subprocess env"
            if failed:
                self.error(def_path, line, message, boundary=site)
            elif boundary_only:
                if def_path not in sources or def_path in boundary:
                    observations.add((clean(def_path), line, clean(message)))
                else:
                    self.error(def_path, line, message, boundary=site)
        # These proofs only see their own source: another discovered source
        # that imports it could call the wrapper or change the object. A
        # module-level wrapper fails only for importers that can reach its
        # name; a copy fails for any importer. Calls from test sources are
        # their test boundary sites, so imports by those sources alone are
        # observations; any other importer, including one whose import names
        # no module, keeps the error.
        reached = {}
        for path, line, proof, site, name in self.exported_proofs:
            if name is None:
                found = importers.get(path, set()) | unresolved
                message = f"local-script discovery: unresolved {proof}: its source is imported by other code"
            else:
                if (path, name) not in reached:
                    reached[path, name] = self.name_reachers(path, name, importers)
                found = reached[path, name] | unresolved
                message = f"local-script discovery: unresolved {proof}: other code can reach {name}"
            if not found:
                continue
            if found <= boundary and (path not in sources or path in boundary):
                observations.add((clean(path), line, clean(message)))
            elif path in boundary:
                # The source keeps its boundary, but an importer that names a
                # workflow command file does not: the proof stays an error.
                self.errors.append(f"{clean(path)}:{line}: {clean(message)}")
            else:
                self.error(path, line, message, boundary=site)
        # Verify that no importer or transitive reacher outside the test boundary
        # can replace a proved safe environment helper or non-mutating env consumer.
        for def_path, caller_path, line, func_name, site in self.env_helper_proofs:
            direct_or_reaching = (importers.get(def_path, set())
                                  | self.name_reachers(def_path, func_name, importers)
                                  | unresolved) - {def_path}
            def_components = self.module_components(def_path)
            bad = set()

            def has_unsafe_patch(imp_nodes):
                for entry in imp_nodes:
                    if not isinstance(entry, ast.Call):
                        continue
                    is_patch_obj = isinstance(entry.func, ast.Attribute) and entry.func.attr == "object"
                    is_patch = ((isinstance(entry.func, ast.Name) and entry.func.id == "patch")
                                or (isinstance(entry.func, ast.Attribute) and entry.func.attr == "patch"))
                    if is_patch_obj:
                        attr_arg = entry.args[1] if len(entry.args) > 1 else next(
                            (kw.value for kw in entry.keywords if kw.arg == "attribute"), None)
                        if (attr_arg is None or not isinstance(attr_arg, ast.Constant)
                                or not isinstance(attr_arg.value, str) or attr_arg.value == func_name
                                or any(kw.arg is None for kw in entry.keywords)):
                            return True
                    elif is_patch:
                        target_arg = entry.args[0] if entry.args else next(
                            (kw.value for kw in entry.keywords if kw.arg == "target"), None)
                        if (target_arg is None or not isinstance(target_arg, ast.Constant)
                                or not isinstance(target_arg.value, str) or func_name in target_arg.value
                                or any(kw.arg is None for kw in entry.keywords)):
                            return True
                return False

            for imp in direct_or_reaching:
                if imp in unresolved:
                    bad.add(imp)
                    continue
                parsed = self.parse_python_source(imp)
                if parsed is None:
                    bad.add(imp)
                    continue
                _, imp_parents, imp_nodes, _ = parsed
                if (not self.proof_namespace_safe(imp_nodes)
                        or any(isinstance(entry, ast.Attribute) and isinstance(entry.ctx, (ast.Store, ast.Del))
                               and entry.attr == func_name for entry in imp_nodes)
                        or has_unsafe_patch(imp_nodes)):
                    bad.add(imp)
                    continue
                # Reject non-attribute escapes of the imported module object itself.
                imp_cwd, imp_roots = self.python_context.get(imp, (".", (str(PurePosixPath(imp).parent),)))
                imp_mod_names = set()
                for entry in imp_nodes:
                    if isinstance(entry, ast.Import):
                        for alias in entry.names:
                            target = self.resolve_local_module(alias.name, imp, imp_cwd, imp_roots)
                            parts = tuple(alias.name.casefold().split("."))
                            if target == def_path or (target is None and def_components is not None
                                                      and def_components[-len(parts):] == parts):
                                imp_mod_names.add(alias.asname or alias.name.split(".", 1)[0])
                    elif isinstance(entry, ast.ImportFrom) and not entry.module and entry.level > 0:
                        for alias in entry.names:
                            if alias.name != "*":
                                target = self.resolve_local_module(alias.name, imp, imp_cwd, imp_roots, entry.level)
                                if target == def_path:
                                    imp_mod_names.add(alias.asname or alias.name)
                if any(isinstance(entry, ast.Name) and isinstance(entry.ctx, ast.Load) and entry.id in imp_mod_names
                       and not (isinstance(imp_parents.get(entry), ast.Attribute)
                                and imp_parents[entry].value is entry
                                and isinstance(imp_parents[entry].ctx, ast.Load))
                       for entry in imp_nodes):
                    bad.add(imp)
                    continue
            # Also catch string-target patch('mod.fn') in any other discovered Python file.
            for other, item in self.files.items():
                if other == def_path or other in direct_or_reaching or item.get("format") != "python":
                    continue
                parsed = self.parse_python_source(other)
                if parsed is not None and has_unsafe_patch(parsed[2]):
                    bad.add(other)
            if not bad:
                continue
            message = f"local-script discovery: unresolved computed subprocess env: {func_name} can be modified by other code"
            if bad <= boundary and (caller_path not in sources or caller_path in boundary):
                observations.add((clean(caller_path), line, clean(message)))
            elif caller_path in boundary:
                self.errors.append(f"{clean(caller_path)}:{line}: {clean(message)}")
            else:
                self.error(caller_path, line, message, boundary=site)
        # Pinned sources acquired later can add a host, SDK selection or command.
        for sites, error in ((self.dotnet_directory_sites, self.dotnet_selection_error),
                             (self.dotnet_assembly_sites, self.dotnet_command_error),
                             (self.taskkill_sites, self.taskkill_error),
                             (self.docker_sites, self.docker_error),
                             (self.git_sites, self.git_error),
                             (self.aspire_sites, self.aspire_error),
                             (self.dapr_sites, self.dapr_error),
                             (self.openssl_sites, self.openssl_error),
                             (self.python_exec_sites, self.python_error)):
            message = error() if sites else None
            if message:
                for path, line, site in sites:
                    self.error(path, line, "local-script discovery: " + message, boundary=site)
        # A swallowed probe or acquisition failure must still fail the row.
        for path, message in sorted(self.pin_errors.items()):
            self.errors.append(f"{clean(path)}: pinned-source acquisition failed: {clean(message)}")
        for path, message in sorted(self.pin_probe_errors.items()):
            if path in self.pin_errors:
                continue
            self.errors.append(f"{clean(path)}: pinned-source probe failed: {clean(message)}")
        for path, line, message in self.tentative:
            if path in boundary:
                observations.add((clean(path), line, clean(message)))
            elif path in sources:
                self.errors.append(f"{clean(path)}:{line}: {clean(message)}; no test boundary: "
                                   "the source names a GitHub workflow command file")
            elif path in inheriting:
                self.errors.append(f"{clean(path)}:{line}: {clean(message)}; no test boundary: a unittest invocation "
                                   "can start it with the GitHub workflow command file variables")
            else:
                self.errors.append(f"{clean(path)}:{line}: {clean(message)}")
        self.observations = [{"path": path, "line": line, "reason": reason}
                             for path, line, reason in sorted(observations, key=lambda item: (
                                 item[0], item[1] if isinstance(item[1], int) else -1, str(item[1]), item[2]))]
        return self.files, sorted(set(self.errors))

    def test_sources(self, importers, *, inheriting=False):
        """Selected test modules that only unittest selection and other such modules reach.

        Each unittest invocation that selects one must provably start without
        the workflow command file variables; inheriting also counts the others.
        Any other path, such as an action, a launch, a literal reference or an
        import from other code, keeps full rules. Imports count by name under
        any search path, and an import that names no module can reach every
        source. A global coverage limit keeps them everywhere.
        """
        if self.exhausted:
            return set()
        tests = {TEST_ORIGIN, INHERITING_TEST_ORIGIN} if inheriting else {TEST_ORIGIN}
        sources = {path for path, origins in self.origins.items() if origins & tests}
        unresolved = set(self.unresolved_imports)
        changed = True
        while changed:
            changed = False
            for path in sorted(sources):
                if (any(origin not in tests and not (origin[0] == "import" and origin[1] in sources)
                        for origin in self.origins[path])
                        or not (importers.get(path, set()) | unresolved) <= sources):
                    sources.discard(path)
                    changed = True
        return sources
