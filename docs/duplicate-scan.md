# Cross-module duplicate scan

`scan.yml` runs `tools/scan.py` daily at **03:07 UTC**. To run it on demand,
open **Cross-module duplicate scan** in CiCd Actions and choose **Run workflow**
on `main`. The job has a 55-minute limit and a Contents-read job token. The
controller and policy are checked out at the triggering CiCd commit. The scan
step is capped at 42 minutes to leave time for the summary and upload.
The controller scans registered public modules anonymously and reports
custom-action code copied between modules. A cross-module finding or incomplete
coverage fails the scan run and names the affected source. Nightly releases
and the Builds bump have their own verdicts. Nightly keepalive enables
`scan.yml` alongside the other scheduled workflows.

## Sources and scope

The registry is the committed [`setup/*.yml` tree](../setup/) at the controller's CiCd
revision, capped at 17 modules. Invalid names, case collisions, symlinks and a
Builds registration fail. Registration includes modules awaiting adoption;
`delivered/*`, enabled hooks and local submodule checkouts do not determine scope.
Every scan root is a registered module.

Each module is fetched anonymously from its fixed GitHub `main` origin into a
private Git object store. Reports record the full canonical commit SHA. The
controller reads tracked regular blobs without checking out or executing module
code, applying filters, running Git hooks or initializing submodules. When a
literal execution path enters a direct submodule, its path must appear in the
controller's committed module setup and have one matching committed
`.gitmodules` declaration with the official origin. The controller fetches the
gitlink's exact commit into a separate private object store, follows reachable
sources under the dependency path, and records its revision in the module's
`pinnedSources` field. Nested gitlinks, symlinks and traversal through the
dependency path fail discovery.

For Python `pathlib` lookups of the Builds root or its package catalog
(`references/Hexalith.Builds/Props/Directory.Packages.props`), discovery
verifies the official declaration and exact gitlink commit and records it in
`pinnedSources`. A catalog lookup also requires a regular catalog blob.
These data lookups grant no script, working-directory or import access.
Only supported relative JavaScript and TypeScript imports expose the shared
`Tools/` subtree. Builds remains ineligible for module registration.

A source blob is capped at 2 MiB; a module selects at most 2,000 files and 32 MiB; aggregate
staging is capped at 128 MiB, reports at 16 MiB and findings at 1,000. Fetch, parsing, discovery, unsafe
path, symlink, gitlink and capacity failures are explicit. A failed module cannot
prevent healthy siblings from contributing files and findings. Exceeding the
aggregate staging cap is also a run-level error, because omitted sources leave
every module's cross-module coverage incomplete.

An empty registry succeeds with an explicit zero scope. A registered repository
with no custom-action sources also succeeds with zero files after recording its
live revision. Neither case means a failed fetch or unresolved call was clean.
Repository configuration is never a detector input: `.jscpd*`, `.gitignore`,
`.ignore` and source suppression directives cannot waive detection.

## Discovery coverage model

Initial sources are the YAML, shell, PowerShell, Python, JavaScript and TypeScript files beneath
`.github/actions/**`, including dormant action directories. The selected
extensions are `.yml`, `.yaml`, `.sh`, `.bash`, `.ps1`, `.psm1`, `.py`,
`.js`, `.mjs`, `.cjs`, `.ts`, `.mts` and `.cts`. An
extensionless file with a shebang is selected too, and fails as an unsupported
language unless the shebang names a shell, PowerShell or Python. A dormant file's
action context, which `$GITHUB_ACTION_PATH` names, is its nearest ancestor
directory holding `action.yml` or `action.yaml`. Discovery reads every reachable
source as data and never executes it. Recognized calls refine resolution only.
Two fail-safe rules decide coverage: literal references are included, and
unmodeled indirection fails.

### Recognized calls refine resolution

Recognized forms supply the exact working directory, import roots and language:

- Each composite step is discovered independently, and its diagnostics name the
  step's line. A local `uses:` names exactly one `action.yml`/`action.yaml` under
  `.github/actions/`; any other `uses:` must pin a full commit SHA. Literal
  `working-directory` and literal Bash `cd` establish candidate working
  directories. Each later `cd` extends every preceding candidate, retaining
  both before/after contexts, including successive conditional changes.
- Workspace and action path expressions, their environment-variable forms
  (only at a variable-name boundary) and PowerShell `$PSScriptRoot`.
- Direct script paths; `bash`, `sh`, `dash`, `zsh`, `ksh`, `pwsh` and
  `powershell`; `source` and dot sourcing; literal `-c` and `-Command` strings;
  PowerShell `Import-Module` (directly or through `-Name`) and `using module`.
  Literal local modules in PowerShell `#requires -Modules` are traversed too.
  Literal attached parameter values such as `-Command:` retain their AST type.
  Interpreter options are read positionally, so later words are script
  arguments. Versioned and `.exe` interpreter spellings are recognized. A
  standalone Bash launcher can resolve a fixed Python script from
  `BASH_SOURCE[0]`. A bounded launcher that changes to an ancestor of its
  source directory before running a fixed Python script uses that directory
  for the child's working directory. A standalone Bash script can establish
  the same ancestor in a contiguous prologue that allocates a private scratch
  directory with `mktemp -d`, installs its cleanup trap, and changes directory.
  The prologue follows `set -euo pipefail` and may begin with a check for
  one optional argument from two literal values. The rejection branch can
  only print literal usage text and exit with a nonzero status.
  Plain indexed array assignments containing only literal words (and simple
  parameter expansions in `arr=()` / `arr+=(...)` for Bash scripts) are read
  as data, including multiline lists. Each literal script reference in the
  array remains in scope.
  In standalone Bash scripts, `BASH_SOURCE[0]` directory assignments and
  derived parent directory variables are tracked up to the first dynamic
  control boundary, allowing `cd "$repo_root"` and static relative paths built
  from those directory variables when they stay inside the module root.
- A bounded Bash `[[ ... ]]` test (including multi-line `&&`/`||` conditions
  without carriage returns) keeps its inner `&&` and `||` operators inside
  the condition. Supported comparisons use `-n`, `-z`, file unary tests
  (`-f`, `-d`, `-x`, `-r`, `-e`, `-s`, `-L`), `=`, `==`, `!=`, regex `=~`
  (with safe capture groups), and numeric comparisons (`-eq`, `-ne`, `-lt`,
  `-le`, `-gt`, `-ge`) only when both sides are literals, `BASH_REMATCH[N]`
  from a matching numeric regex in the same condition, or proved numeric
  variables (`(( ... ))` or `nproc` / `jq length` / `wc -l`). Operand forms
  are literal words or quoted simple parameter expansions (including `${var:-default}`
  and `${var:?msg}`). Literal references in the condition stay in scope.
  Substitution and compound execution checks still apply, and commands after
  the closing `]]` are discovered independently. Other shell interpreters keep
  ordinary list splitting.
- Bounded Bash substitutions (`$((...))` over proved numeric variables,
  `$(...)` and `<(...)` over pure read-only data pipelines, assignment-only
  `cd "$dir" && pwd`, standalone assignment `$(node <tracked>)` /
  `$(python3 <tracked>)`, and `var="$(python3 - ... <<'PY' ... PY )"`),
  error-exit brace groups (`|| { echo/printf ...; exit N; }`), pure data
  utilities (`sed` without `-e`/`e`/`w`/`W`/`r`/`R`/`-f`/`-i`, `awk` without
  `system`/`getline`/`|`, read-only `find` without `-exec`/`-ok`/`-delete`,
  `sort` without `--compress-program`, `ps`, `curl` without `-K`/`--config`,
  read-only `git rev-parse`/`diff`, bounded `docker` (`inspect`, `port`, `rm`,
  and fixed `run --rm --detach --publish 127.0.0.1::6379 <image>`), `aspire`,
  and `dapr`),
  and multi-line top-level pure data or literal-command forwarding functions
  are verified fail-closed without executing shell code. Non-resolution
  `case`/`for` blocks are traversed while rejecting resolution-variable loop
  targets (`PATH`, `PYTHONPATH`, etc.).
- The `env`, `exec`, `command`, `builtin`, `coproc`, `time`, `nohup`, `nice`,
  `sudo`, `doas`, `setsid`, `stdbuf`, `ionice`, `unbuffer` and `xargs` wrappers,
  plus `timeout DURATION`, `flock FILE` and `chrt PRIORITY`, also when called by
  absolute path. GNU `timeout` accepts literal durations, digit-validated
  variables proved by an earlier `[[ "$var" =~ ^[1-9][0-9]*$ ]]` guard, and the
  supported literal options `--signal=SIGNAL`, `--kill-after=DURATION`,
  `--foreground`, `--preserve-status` and `--verbose`. `command -v` and `command -V` are
  non-executing probes. The Linux `after-unit-tests` hook may run a literal
  Python script through the shared prepared virtual environment under a
  literal `timeout`. Discovery requires native preparation and the enabled
  hook in committed CI configuration, plus the matching official shared CI
  workflow at an immutable Builds v6 release from v6.2.0 onward. Action
  environment writes may not override `HEXALITH_CI_PYTHON`. Leading
  list and block words (`then`, `do`, `else`, `{`, `}`, `try`, `catch`,
  `finally` and similar), redirections and `NAME=value` or `NAME+=value` prefixes
  are skipped.
- `uv run` with every known option value consumed, where `-m`/`--module` means
  `python -m` and `--script`/`--gui-script` runs the target as Python, and the
  child command of `poetry`, `pipenv`, `pdm` and `hatch run`.
- Literal `eval`/`Invoke-Expression` text, `trap` handlers (including after
  `--`) and `find -exec`/`-ok` commands.
- Python file calls, `python -m` (a package's `__main__.py`), static
  `import`/`from` imports, namespace packages and every enclosing `__init__.py`.
  Literal `subprocess`, `os.system`, `os.popen`, `runpy`, `importlib.import_module`
  and `__import__` calls are followed too. So are static name aliases of these
  APIs, and `sys.executable` (or an alias of it) as argv[0]. Literal module
  names supplied by string may include dashes. A literal subprocess
  `cwd` applies to its child. File invocations keep the script's import root;
  `-m`, `-c` and inline Python action shells start from the working directory.
  `python -m unittest discover` accepts an explicit literal start directory
  and a literal filename pattern. It includes every matching test source and
  package initializer below that directory, and fails for unsafe sources.
  A Python argv list or tuple that passes `sys.executable -m unittest discover`
  to a wrapper is subject to the same discovery rules. A direct subprocess
  call still uses its own working directory. `python -m unittest` can also
  name literal tests after the `-v`, `-q`, `-f`, `-c` and `-b` flags, their
  long forms and `--locals`. A dotted name selects the module of its longest
  local prefix, which must be a module file because a package runs its own
  `load_tests`. A name with no local prefix is an installed test module,
  unless a tracked module file or directory anywhere carries its first
  component, compared case-insensitively, because another import root could
  supply it; that fails as an unsupported test runner. A
  `.py` operand under the working directory selects its file, which rule 1
  also includes as a literal reference. Other unittest options and operands
  fail. The selected modules are test sources; see
  [the test boundary](#test-boundary).
  A standalone Bash `python -` command on one line can read a closed, fully quoted heredoc.
  Its LF-delimited body is traversed as Python from every candidate working
  directory. Only literal words and quoted simple parameter expansions can
  follow the stdin marker.
  An early top-level Python import-path insertion can prove its source root
  from the imports, source-relative assignments and previously proved
  insertions that precede it.
  Source-relative `Path.with_name` can name a literal sibling, and `type=Path`
  on a proved stdlib `argparse.ArgumentParser.add_argument`, `isinstance`/`issubclass(..., Path)`,
  and read-only `Path.open` do not defeat `Path` proof checks. A
  source-relative path proof refuses class reflection anywhere in its
  source (`type(...)`, `__class__`, `__mro__` and `__subclasses__`), except
  a read of builtin `type(VALUE).__name__`, which yields a string. A direct
  `subprocess` call through `sys.executable` or literal `python3`/`python`
  (when no tracked `python` executable shadows it) with a proved Python file
  operand can forward computed data after the file operand. Computed
  executable or script operands, shell invocation and pre-execution callbacks
  remain failures. `importlib.util.spec_from_file_location(LITERAL_NAME, SOURCE_PATH)`
  with a proved `Path(__file__)`-anchored regular Python source (optionally
  with `module_from_spec`, `sys.modules[spec.name] = mod`, and
  `spec.loader.exec_module(mod)`) selects the target and records exact
  module attribute reachability. Syntax-only `bash -n` / `--noexec` checks
  (with no `-c`, `-s`, `-i`, `-l`, `--rcfile`, or `BASH_ENV`) are recognized
  as non-executing while still selecting literal script operands.
- Python argv with a fixed `dotnet build`, `pack`, `restore`, `msbuild`,
  `nuget verify`, or `tool run NAME` prefix consumes project, output, package
  and property data at the compiled-language boundary. The executable,
  operation and tool name must be literal. Build, pack, restore and msbuild may
  expand proved immutable tuples or local lists of `-p:Name=Value` operands
  with fixed property names (including `--artifacts-path`, literal-dict
  property comprehensions, and function-local `.append('-p:Name=...')` calls)
  when any following operands are literal options.
  `dotnet nuget verify` accepts exactly one package operand (either a single
  computed expression or a single non-flag literal string) plus literal verify
  flags (`--all`, `--certificate-fingerprint`, `-v`, `--verbosity`, with
  literal values for the value-taking flags); `--configfile`, computed flags,
  non-string constants, extra operands and other `dotnet nuget` verbs fail. Other argv expansion remains unsupported. Literal script
  references in these data operands still enter discovery. The executable can
  also be `shutil.which('dotnet')` from the standard module, directly or
  through a function-local name bound once to it; an importer could rebind a
  module-level name. The argv can be a function-local list bound once and only
  passed to standard subprocess calls, alone or concatenated with a literal
  list. A computed working directory for build, pack, restore and msbuild is
  directory data, as for Git. The .NET host reads `global.json` from that
  directory and its parents, and a relative PATH entry or lookup result
  resolves inside it. So every tracked `global.json` must be strict JSON
  without duplicate keys, nested at most 64 levels deep, and must not declare
  SDK search `paths`; SDK version and roll-forward settings only choose
  installed SDKs. A tracked `dotnet` host, an unproved subprocess API, a shell,
  a pre-execution callback and `DOTNET_`, `MSBuild`, `NUGET_`, host or loader
  variables in the environment fail. Pinned sources acquired later are checked
  again. `dotnet tool run` and `dotnet nuget verify` still keep a literal or
  inherited working directory. Computed executable, operation, shell or
  resolution-environment changes remain failures.
  Bash calls to the same fixed build, pack, restore and msbuild operations
  also accept simple shell parameter expansion in the data operands.
- Python argv `['dotnet', ASSEMBLY, *data]` that literal evaluation cannot
  read launches a managed application when the executable is the literal
  `dotnet` or the proved `shutil.which('dotnet')` lookup and ASSEMBLY's
  final literal text ends in `.dll`. ASSEMBLY is such a string, an f-string
  whose last part is that literal, or a proved source-relative pathlib path
  joined with it, optionally through builtin `str`. The argv forms are those
  of the fixed operations above, without starred operands. The .NET host
  (hostfxr, checked at `v11.0.0` in `src/native/corehost/fxr/command_line.cpp`
  and locally with host 11.0.0) runs an existing operand ending in `.dll` as
  an application, with no SDK resolution or command lookup, and the other
  operands are application data. Literal script references in them still
  enter discovery. A missing operand is routed to the SDK instead. The host
  selects that SDK through `global.json` in the working directory and its
  parents, and the SDK resolves the operand as a `dotnet-`-prefixed command
  on `PATH`, where a relative entry resolves in the working directory, or as
  a local tool. So the launch keeps a literal, inherited, or proved
  `pathlib.Path` assembly-matching working directory (anchored to the same
  proved `pathlib.Path` base as the `.dll` operand), every tracked `global.json`
  must meet the SDK selection rule above, and the module may not track a
  `dotnet` host, a `dotnet-tools.json` manifest (module-root, or inside a
  pinned submodule when `cwd` enters it), or a
  file with a path component starting with `dotnet-` whose name ends in
  `.dll`, alone or before one more extension such as a Windows `PATHEXT`
  suffix. Names compare case-insensitively. The safeguards for the
  subprocess API, shell, pre-execution callback and environment of the
  fixed operations apply, and pinned sources acquired later are checked
  again. An unproved working directory, other suffixes, `dotnet exec` and
  computed executables fail.
  Bash `grep` accepts simple parameter expansion in its data operands and a
  literal trailing dollar in its pattern.
- Python subprocess argv can pass data to bounded literal Docker forms
  (`pull --platform linux/amd64`, `create --network none IMAGE /bin/true`,
  `create IMAGE /sentry`, `cp SOURCE DESTINATION`, `rm [-f|--force] CONTAINER`,
  `stop --time 15 CONTAINER`, `inspect TARGET`, `volume inspect TARGET`,
  `ps --all --quiet --no-trunc`, `exec CONTAINER redis-cli -n DB DBSIZE`,
  `exec CONTAINER redis-cli --raw INFO server`, and hex64-validated
  `inspect *ids`) and self-signed `openssl req -x509` (without `-config`,
  `-engine`, or `-provider`). Discovery checks the command and argument
  positions, the standard subprocess import and the absence of a tracked
  executable.
  Shell invocation, alternate executables, callbacks and unproved environment
  changes fail. Literal script operands stay in discovery. Pinned sources
  acquired later are checked again.
- Python subprocess argv can terminate a Windows process tree with literal
  `taskkill /PID <pid> /T /F` (with `/PID <pid>`, `/T` and `/F` in supported
  literal flag orders). Discovery checks the standard subprocess import, the
  absence of a tracked `taskkill` executable, and rejects shells, alternate
  executables, callbacks, computed binaries/switches and unproved environments.
- Python subprocess argv using the standard Git executable can read metadata
  with literal `rev-parse`, `ls-files`, `ls-tree`, `status`, `cat-file`,
  `diff`, `show`, `archive` and `remote get-url` and supported literal flags
  (including `--binary`, `--no-renames` and `--ignore-submodules=none` for
  `diff`). The literal global option `--no-replace-objects` can appear before
  the subcommand, alongside `-C`.
  The literal `rev-parse --local-env-vars` query lists Git's repository-local
  environment variable names and takes no other operands or options.
  A computed `cwd` or `-C` operand is directory data. Computed paths after
  `--` are data. Modes with execution-sensitive options require proof that a
  computed operand cannot be treated as one of those options. Use
  `--end-of-options` before computed revisions in `diff` and `show`. A local
  `clone`, `fetch` or `checkout --detach` requires safe literal flags and
  `--`. Computed verbs, Git aliases, `-c`, `config`, `hook`, and
  `submodule foreach` fail. Literal tracked scripts remain in scope, including
  those under a proved literal working directory or `-C` path. Pinned sources
  acquired later are checked again for a tracked Git executable. Reviewed Git
  wrapper callsites in a hash-pinned Works Platform export module
  (`WORKS_PLATFORM_EXPORT`) clear only when the export's exact SHA-256 matches
  and no bytecode cache is present; any byte drift fails as `unproved`.
- Direct Python `*args` wrappers, once-bound local prefix lists and finite
  literal loops are expanded within fixed depth, argument and variant budgets.
  A loop row is a tuple, or a list whose loop name only reaches that process
  argv. Aliased or replaced callables, reflective namespace changes, unknown
  callers and computed process options fail. A wrapper whose subprocess argv,
  `cwd` or `env` is one of its parameters is checked at each direct call site
  in the same source, with that call's arguments in place of the parameters, up
  to 8 levels and 128 variants (including nested wrappers passed to proved
  direct-call local helpers in the same source). Each failing call site is
  reported, naming its line. The wrapper may only read its argv parameter
  (including f-string `{argv!r}` / `{argv}` formatting without a `format_spec`
  and storing it in a once-bound local record dict whose argv entry is neither
  read back for mutation nor leaked, optionally appended to a proved built-in
  list sink) and may use its env parameter only as a proved copy, and its
  subprocess call takes argv as its only positional argument. A wrapper without
  callers in its source, or one that is passed on to unknown code, decorated or
  a method, still fails.
  These proofs see only their own source. A module-level wrapper of either
  form, including each `*args` wrapper an expansion passes through, fails
  when other discovered code can reach its name, as
  [the import index](#import-index) decides, unless every such importer is a
  test source that keeps [the test boundary](#test-boundary). Importers that
  use only the source's other names leave the proof intact.
  Git wrappers must meet the same rules at every call site. A constant tuple
  or non-mutated local prefix list can supply operands. A conditional `**`
  mapping may supply only the subprocess `env` keyword, and the environment
  must preserve executable resolution in each branch. Git mode proof does not
  permit a shell, alternate executable, pre-execution callback or unresolved
  environment.
- A subprocess `env` can be `os.environ.copy()`, `dict(os.environ, ...)`,
  `{**os.environ, ...}`, `base_env | {...}` over a proved non-allowlist copy,
  a zero-argument local copy helper, a safe Git inspection environment
  stripping `GIT_*` and setting only literal `GIT_NO_REPLACE_OBJECTS`,
  `GIT_NO_LAZY_FETCH`, or `GIT_OPTIONAL_LOCKS` (inline, through a zero-argument
  local or imported helper, or through a read-only forwarded `env` parameter
  verified across all discovered callers), a denylist dict comprehension
  `{k: v for k, v in os.environ.items() if k not in DROP}` over a literal
  collection of non-resolution keys, or a read-only allowlist dict comprehension
  `{k: v for k, v in os.environ.items() if k in ALLOWED}` over a literal
  string collection (`set`, `frozenset`, `tuple`, or `list`; immutable
  `frozenset`/`tuple` at module scope) without value transforms or added keys:
  inline, in a local bound once,
  through a proved wrapper parameter, or in one instance attribute. Changes use
  literal keys or a loop over literal keys (including immutable module-level
  tuples). Added values are built only from names, reads (including `.read_text()`),
  literals, f-strings, `+`, `/`, `%` and builtin `str`; other
  calls fail. Keys can also be removed through a `startswith` filter over a
  `list` or `tuple` of the keys. Keys and removal prefixes cannot name
  resolution variables (`PATH`, `PYTHON*`, `NODE*`, `NPM_CONFIG_*`, `PS*`,
  `POWERSHELL*`, `BASH_ENV` and similar) or the Git (other than the three
  safe literal flags above) and .NET variables above for those children
  (except `NUGET_PACKAGES` as cache path data and literal
  `DOTNET_CLI_DO_NOT_USE_MSBUILD_SERVER`, `MSBUILDDISABLENODEREUSE`,
  `DOTNET_CLI_UI_LANGUAGE`). A private local file override for `GITHUB_ENV`
  in a copied child environment is allowed outside the test boundary while
  ambient `os.environ['GITHUB_ENV']` writes remain rejected. Home and configuration roots need literal values. Other references may only read
  the copy, check `is None`/`is not None`, pass it as the `env` (or
  conditional `**({"env": env} if env is not None else {})`) of a proved
  standard `subprocess` call, or pass it to a proved local or non-mutating
  imported function. Imported helpers and forwarded `env` consumers fail if
  another discovered non-test importer can modify the helper or pass an
  unproved environment. An instance attribute is assigned only copies, in
  methods of one module-level class based on `object` or `unittest.TestCase`.
  Every reference to that attribute name in the source must be one of those
  uses. A module-level copy or an instance attribute fails when other
  discovered code imports its source, as the import index decides, unless every
  importer is a test source that keeps the test boundary. The source may not
  replace or write `os.environ`, or pass it or `os` to unknown code.
  `patch.dict(os.environ, ...)` from `unittest.mock` (including `from unittest import mock`)
  is allowed because it changes the process environment through the public
  mapping API. Aliases, unknown mutations, reflection and other escapes fail.
  Each scope proof is limited to 16,384 nodes.

### Rule 1: literal references are included

Every literal in a reachable source counts: a shell word after quote removal, a
Python string constant (including list and tuple elements and the words inside
it), or a scalar in an action file. It is a reference when it names a tracked
regular shell, PowerShell or Python script, by suffix or as an extensionless file
with a supported shebang. The reference is included and traversed whatever
consumes it: any command, wrapper, runner, block, pipeline, redirection, heredoc
body or API. For example, `cat scripts/tool.py` and `echo "see scripts/x.sh"`
include those scripts.

References resolve against every candidate base:

- the workspace root;
- the owning action directory;
- the referencing file's directory;
- every literal working directory that the source establishes, before and after
  each change, so a conditional `cd` keeps both directories.

Every match is included, and over-inclusion is acceptable. A literal never pulls
in YAML outside `.github/actions`, and a literal that names nothing is data.
Selected children are traversed under every established working directory,
including when an earlier reference already selected that child. Selection does
not erase an additional invocation context. Traversal remains bounded at 8,000
distinct file/context combinations; exceeding that bound fails coverage.

Module names follow the same rule. In any literal sequence (a line's shell words,
a heredoc body line, a Python string, a list, tuple or set, or a call's
arguments), the operand of `-m` or `--module` names a module. So does every
module that the Python code in a `-c` operand imports, including through
`importlib.import_module`, `__import__` or `runpy.run_module`. A word holding
whitespace is tokenized again, so command strings and nested `bash -c` or
`pwsh -Command` text count too. Each module resolves from every base as an
import root; its file, its package initializer and `__main__.py`, and every
enclosing `__init__.py` are included. So `xvfb-run python -m tool`,
`Start-Job { python -m tool }` and
`sys.modules['subprocess'].run(['python', '-m', 'tool'])` include a local
`tool.py` across the precise and conservative discovery paths.
Ancestor initializers are included even when the exact imported namespace has
neither `__init__.py` nor `__main__.py`. Action input defaults and step `with`
scalars participate in literal reference discovery as well.

From an execution position (a command word, interpreter operand, sourced path or
`runpy.run_path` target), a literal is resolved precisely first. When that exact
target is not tracked, every base is tried, and the literal fails coverage only
when it resolves against none of them. A precise path that is unsafe, escapes the
module or crosses a symlink, blob or gitlink still fails. A tracked script in
another supported language also fails, for example `bash x.py`, `python x.sh`,
`pwsh -File x.sh`, `uv run --script x.sh`, Bash `source x.py` or `. x.ps1`, or
`bash tool` when `tool` has a Python shebang. Sourcing runs the target in the
current shell's language, and a directly executed script whose shebang names a
different supported language than its suffix fails as ambiguous. A `node`,
`nodejs`, `deno`, `bun`, `ruby`, `perl` or `php` call of a tracked local script
also fails, as an unsupported language.

Python imports resolve against every candidate root: the invocation roots, the
importing file's directory, the working directory and the workspace root. Every
match is included. A required `python -m` module fails as missing only when its
top-level package exists locally; otherwise, as with `pip`, it is an installed
tool. A `from module import name` of a non-local module never selects a local
file named `name`. Every precise import and literal-module fallback checks the
leaf, each intermediate package-path component and all ancestor initializers.
Tracked symlinks and gitlinks fail as unsafe; an unsafe package directory or
initializer cannot disappear as a non-local import.

### Rule 2: unmodeled indirection fails

These fail coverage with a diagnostic naming the source file and line:

- A computed value in an execution position: a command word, interpreter
  operand, sourced path, import or process-API target, or working directory.
  The structural forms are command substitution (`$(...)` and backticks),
  Bash subshells and other parenthesized syntax, and Bash function definitions.
  PowerShell declarations, assignments, conditions and function bodies are
  parsed with PowerShell's AST parser; every nested command is inspected,
  including commands in assignment values and interpolated subexpressions.
  Computed PowerShell invocations, argument expressions, argument splatting,
  method calls, and pipeline-fed `Invoke-Expression` remain unsupported. So
  are brace groups that start a Bash list, PowerShell script blocks (`& { ... }`),
  `pushd`/`popd`/`Set-Location` and their aliases, and PowerShell `cd`. Also
  covered: a sourced or evaluated script that changes the caller's directory,
  `find -execdir`/`-okdir` and `-exec {}`, `Start-Process` and `Invoke-Command`.
  Options that redirect execution fail as well: `pwsh -WorkingDirectory`,
  `-EncodedCommand` and `-CommandWithArgs`, `uv --directory`/`-C`, unknown `uv`
  options, `uv --project` recipe-root selection, wrapper options and task-runner
  options. The one exception is a leading `env` whose only options unset
  workflow command file variables, described under
  [Test boundary](#test-boundary). Bash `--rcfile` and `--init-file` startup
  sources fail explicitly.
  An interpreter behind an unknown consumer still establishes execution
  positions: `xvfb-run python "$TARGET"` fails. An unknown consumer also cannot
  certify a computed operand as nonexecuting data, so `xvfb-run "$COMMAND"`
  fails. Ordinary quoted data under recognized data commands such as `echo`
  and `printf` stays data. An execution-bearing inline
  literal over the 4,096-character discovery limit fails visibly, including
  `-c` programs in literal sequences behind unrecognized Python consumers.
- An interpreter fed from stdin or a heredoc outside the closed, quoted Python
  form, such as `bash <<EOF`, `python - <<EOF`, `pwsh -Command -`,
  `bash -s`, `python -` or `cat x.py | python`.
- `PYTHONPATH`, `PYTHONHOME`, `PYTHONSAFEPATH`, `PYTHONUSERBASE` or `UV_ENV_FILE`,
  or the name-based lookup paths `PSModulePath` and `CDPATH`, set by any means:
  - a shell assignment, including `+=`, or `export`/`declare`;
  - a composite step `env` entry, or a non-mapping step `env`;
  - PowerShell `$env:` (including compound assignments and increment/decrement)
    or `Set-Item env:`;
  - Python `os.environ` or `os.environb` (a computed or resolution key, or
    replacing or merging into the mapping with `=` or `|=`), `os.putenv` or a
    subprocess `env`;
  - an env file through `uv --env-file` or python-dotenv's `load_dotenv`;
  - a `$GITHUB_ENV` write.

  A computed environment name in `export`/`declare` fails too, as does shell
  `read` assigning a resolution-affecting or computed variable name, including
  indexed destinations such as `PATH[0]`.
- A `PATH` value, or a `$GITHUB_PATH` write, that adds a relative, workspace or
  action-path directory, or any computed component other than `$PATH` and
  `$HOME`. Absolute literal directories and `$HOME/...` pass. Python `PATH`
  writes and subprocess `PATH` overrides always fail. Path-file writes use the
  same bounded literal-producer checks as environment-file writes: only the
  actual destination is exempt, and every emitted path line is checked.
  Path-file records split on CRLF, lone CR and LF, matching the runner's path
  reader. Source line numbers and Linux environment-file parsing keep LF semantics.
  A word containing `GITHUB_PATH` cannot conceal computed emitted output.
  The unset operands of a leading `env`, as described under
  [Test boundary](#test-boundary), only name these variables; every other
  word of that command still counts.
- A `$GITHUB_ENV` write with a computed key or unmodeled computed emitted output.
  Only an exact understood redirection target is a destination. A word such as
  `$CONFIG$GITHUB_ENV` or `GITHUB_ENV$CONFIG` remains computed emitted output.
  Every output argument is checked: a harmless literal `MODE=fast` does not
  certify a second computed argument or a command's heredoc body. The scanner
  accepts literal `echo`/`Write-Output` writes and a bounded `printf` subset
  (`%s`, `%%`, and newline/tab/carriage-return/backslash format escapes). It
  validates the complete derived output. PowerShell `Write-Output` and its
  `echo` alias emit one line per argument; Bash `echo` joins its arguments.
  Other producers, `%b`, octal/hex
  escapes and unmodeled formatting fail; no module command runs to derive
  output. Fully understood harmless writes pass. Python code that names `GITHUB_ENV` or
  `GITHUB_PATH` fails too. Two literal uses only remove the variable and pass:
  an unset operand in the leading `env` prefix of a list or tuple passed
  straight to a call, and a removal key whose value is discarded from a local
  name bound once to an `os.environ` copy, as described under
  [Test boundary](#test-boundary).
- Reflective use of a process or import API. That means storing it in an
  attribute, a class body, a tuple or a container; passing it as an argument;
  using it as a default, a return value or a walrus target; or fetching it with
  `getattr`. A plain name alias is followed instead, and type annotations,
  comparisons and `isinstance`-style inspection are not uses. The following
  fail too:
  - reflective `builtins`/`__builtins__` namespace access, such as
    `builtins.__dict__['__import__']`, and reflective use of a process/import
    namespace returned by `__import__` or `importlib.import_module`, such as
    `getattr(__import__('subprocess'), 'run')` or
    `builtins.__dict__.get('__import__')`. Direct supported calls through a
    literal imported namespace or `sys.modules['subprocess']` use the same
    operand validation as ordinary calls; computed targets still fail;
  - `eval`, `exec`, `compile` and the file-location import loaders;
  - `os.exec*`, `os.spawn*`, `os.posix_spawn*`, `asyncio.create_subprocess_*` and
    `pty.spawn`;
  - star imports of process/import modules, and `functools.partial` of one of
    these APIs;
  - Python search-path mutations (`sys.path`, its aliases, import hooks and
    `site.addsitedir`) and working-directory mutations (`os.chdir`,
    `contextlib.chdir`).
- A task runner whose recipes are tracked module files:
  - `make`/`gmake` with a tracked Makefile;
  - `just`, `task`, `invoke`, `nox`, `tox`, `poe`, `rake` or `pre-commit` with
    its tracked recipe file, also as `python -m tox` or `python -m pre_commit`;
  - `pytest`, `py.test`, `python -m pytest`, `python -m nose2` or another
    `python -m unittest` form when the module tracks `conftest.py` or a file
    named `test*.py` or `*_test.py`;
  - unmodeled `npm` execution forms, or `pnpm`, `yarn` or `bun` with a tracked
    `package.json`, unless the subcommand runs no scripts. Supported literal npm
    recipes are described below. `--ignore-scripts` disables lifecycle hooks for
    dependency installation, but never exempts explicitly named `run` scripts;
  - `uv`, `poetry`, `pipenv`, `pdm` or `hatch run` of a script name defined in a
    tracked `pyproject.toml`, `Pipfile` or `hatch.toml`, including installed
    module forms such as `python -m poetry run lint`;
  - other project operations with tracked project configuration, such as
    `uv build`, because they can execute a local build backend. The scanner
    also rejects `run` preparation when `pyproject.toml` declares a build system,
    including a standard backend executing tracked `setup.py`, even if the
    visible child is harmless. An actual uv
    `--no-project` or `--no-sync` option before the child disables that
    project preparation check; the child's arguments cannot do so. Explicit
    local dependency sources, such as `uv run --no-project --with .`, still
    require preparation and fail before those exemptions. Public-package
    `--with` operands remain supported. The scanner never imports or executes
    a backend.

  An explicit recipe file or directory option fails before its value can be
  mistaken for a safe subcommand. This includes leading selectors in module
  forms such as `python -m poetry --directory tools run lint`. Plain
  nonexecuting npm info/version/audit and runner version probes remain supported.

### Test boundary

A test source is a module that a reached unittest selection names: a file
matching a discovery pattern or the module of a literal test name, whose file
name also matches `test*.py` exactly. Other files that a broader pattern or a
literal test name selects keep full rules. Package
initializers are not test sources, and a file name alone never makes one. A test
source keeps full rules when anything else reaches it, such as an action or
script that runs it, a launch, a literal reference or an import from other
code, including any import that [the import index](#import-index) matches to
it. Only imports between test sources keep the boundary.

A test source also keeps the boundary only when every reached unittest
invocation that selects it provably starts without `GITHUB_ENV`,
`GITHUB_PATH`, `GITHUB_OUTPUT`, `GITHUB_STATE` and `GITHUB_STEP_SUMMARY`.
Two proofs are accepted, and they combine:

- A literal `env` prefix whose only options unset these names exactly, as
  `-u NAME`, `-uNAME`, `--unset NAME` or `--unset=NAME`, followed directly by
  the Python interpreter running `-m unittest`. In a shell command, `env` is the first
  command word after reserved words and assignments, and no assignment, other
  wrapper or runner follows its options. In a Python list or tuple, the prefix
  starts the argv and `sys.executable` follows it. The proof is carried through
  a direct process call, a proved forwarded wrapper, and the literal
  `[sys.executable, '-m', 'unittest', 'discover', ...]` recognition for an argv
  that another call receives; that last form needs the argv passed straight to
  the call, not bound to a name. Any other `env` option, such as `-i`, `-`,
  `-C`, `-S` or `--`, a computed or other name, or an `env` that is not first
  keeps the ordinary wrapper rules. A tracked file named `env`, `env.exe`,
  `env.cmd`, `env.bat` or `env.com` voids the prefix proof.
- A subprocess `env` that is a proved `os.environ` copy bound once to a local
  name, from which these names are removed by statements in the binding's own
  block, after the binding and before the statement holding the call:
  `ENV.pop(NAME)` or `ENV.pop(NAME, DEFAULT)` statements, `del ENV[NAME]`, a
  loop over literal names whose only statement is one of these, or the prefix
  loop over `tuple(ENV)` or `list(ENV)`. The argv is a list or tuple run
  without `shell=True`. Every addition to a proved copy uses a literal key, so
  no string literal or keyword name in the source may spell one of these
  variables, case-insensitively, except such a removal key or an `env` unset
  operand.

In a shell command, a word outside the `env` options that names one of these
variables, such as a redirection target, refuses the proof. Without the proof,
every boundary site in that test source stays an error ending `no test
boundary: a unittest invocation can start it with the GitHub workflow command
file variables`. A wrapper or copy proof that only its imports reach stays an
error too. A test source that a proved and an unproved invocation both select
keeps these errors.

In a test source that only unittest selection and other test sources reach,
rule 2 diagnostics at process launches, execution literals and dynamic loads are
boundary observations instead. These sites are calls to `subprocess`,
`os.system`, `os.popen`, `runpy`, `os.exec*`, `os.spawn*`, `os.posix_spawn*`,
`asyncio.create_subprocess_*` and `pty.spawn`; `exec`, `eval` and `compile`;
the file-location import loaders; computed
`importlib.import_module` and `__import__` targets; and Python literal
sequences over the execution-literal limit. Every diagnostic such a call
produces counts, including those in the inline program or command line it
starts. The module's report row records each observation's file, line and
reason, and observations never fail the row. The test source stays selected and
duplicate-scanned. Its resolvable launches, literal references and static
imports are still followed, and what they reach keeps full rules. A test source
still fails for its other rule 2 forms, such as environment, search-path or
working-directory changes, `GITHUB_ENV` or `GITHUB_PATH` access and reflective
use of a process or import API. When a module exceeds its file, byte or
traversal limit, every observation fails again.

A test source that keeps the boundary still keeps its boundary sites as errors
when its literal text names a GitHub workflow command file or form, including
in an `env` unset prefix of its own: `GITHUB_ENV`, `GITHUB_PATH`,
`GITHUB_OUTPUT`, `GITHUB_STATE`, `GITHUB_STEP_SUMMARY`, `::set-env`,
`::add-path`, `::set-output` or `::save-state`, compared case-insensitively
in every string or bytes constant. That text includes each command line,
argument and inline program the source spells, wherever it is bound, so any
site in that source could launch it. These errors end with `no test boundary:
the source names a GitHub workflow command file`.

Wrapper and environment-copy proofs see only their own source. When every
importer that can reach a wrapper's name, or every importer of a source with
a copy, is a test source that keeps the boundary, those proofs are
observations at the proof site, because the calls those test sources make
through them are boundary sites too. A product importer, an importer that
names a workflow command file, an import that names no module outside such a
test source, or a coverage limit keeps the error.

### Import index

Rules that depend on which code imports a source use a name-based index, not
the import roots that discovery follows. Any code can change `sys.path` at run
time, and a module that one source inserts a directory for can be imported by
name from any other source in the same process. Every import in every selected
Python source counts, at any nesting, including inline programs and heredocs,
which count for the file that holds them:

- `import` and `from` statements, including relative imports;
- literal `importlib.import_module` and `__import__` names, also through
  static aliases;
- literal `sys.modules[...]` and `sys.modules.get(...)` lookups, where
  `sys.modules[__name__]` is the source itself;
- `runpy` calls whose returned module namespace is used, and reviewed loader
  calls that load one exact source.

An import of a dotted name counts as an import of every selected module with
that name under any directory used as an import root. For every directory
prefix `ROOT`, both `ROOT/a/b.py` and `ROOT/a/b/__init__.py` are named `a.b`.
Names compare case-insensitively. The parent packages count too, and so does
every submodule of the module that the import binds. An unaliased `import a.b`
binds `a`. `import a.b as x` and `from a import b` bind `a.b`, and the from-import
also reads names from `a`. A relative import counts the package's own
initializer and its names below the package. So
a same-named module in another directory counts as imported, and the proof in
it fails too. Give such modules distinct names, or keep the call in the
proved source. Membership tests on `sys.modules` and text that only mentions
an import are not imports.

Some imports name no module:

- computed `importlib.import_module` or `__import__` targets;
- file-location loaders, `exec`, `eval` and `compile`;
- `importlib.util.find_spec`, `importlib.util.spec_from_loader`, `pydoc.locate`
  and calls into `importlib.machinery`, `pkgutil` or `zipimport`;
- any other use of `sys.modules`, also when reached through another module
  (`os.sys.modules`) or a dynamic import of `sys`;
- a used `runpy` namespace with a computed target;
- an import API handed to other code;
- a star import from a package whose own name is unknown;
- a source that cannot be parsed or exceeds a discovery limit.

A source holding one counts as an importer of every selected source. So does
a source that reads a function's or frame's globals (`__globals__`,
`f_globals` or `f_locals`, also by a literal `getattr` or
`operator.attrgetter` name) or calls `inspect.getmodule`,
`inspect.getmembers`, `gc.get_objects`, `gc.get_referrers` or
`gc.get_referents`, which reach a module's names without importing it.
Their own diagnostics, and the observations of those in test sources, are
unchanged. The index decides importers only: it never selects a file, and it
does not change how imports resolve for traversal.

A module-level copy or instance attribute fails for any importer of its
source. A module-level wrapper fails only for an importer that can reach the
wrapper's name. Each binding an import makes is followed through every use of
that name in the importing source, at any scope. A literal dynamic import
counts its own expression, or the one name it is assigned to. An importer
reaches the name when it:

- binds the name: `from M import name`, under any alias, or a star import;
- uses it: `M.name`, also through a package (`pkg.M.name`);
- reads a namespace dunder of the module, such as `__dict__`, by attribute
  or from-import (`__name__`, `__file__`, `__doc__` and `__version__` are
  plain reads);
- stores into the module or into any object it holds (`M.other = value`,
  `M.table[key] = value`);
- hands the module, or a package holding it, to other code: passing it,
  returning it, assigning it to another name or attribute, calling `getattr`,
  `setattr` or `vars` on it, or any use other than an attribute access, a
  call, a comparison, a truth test, a discarded value or the inspecting
  builtins `isinstance`, `type`, `repr`, `str`, `print`, `len`, `id`,
  `bool`, `callable`, `hasattr`, `dir` and `issubclass`;
- binds it in a class body, or calls `globals()`, `locals()` or `vars()`
  without arguments anywhere in its source (such a call in the wrapper's own
  source fails the proof too);
- holds it through a `runpy` namespace, a reviewed loader,
  `sys.modules[__name__]` or an `__import__` call with a `fromlist` or other
  arguments;
- names no module, as above.

A binding in an importer's module namespace re-exports the module, so the
importers of that source are examined in turn through that binding, also
through import cycles. A source that the index matches without an import record
it can follow counts as reaching the name. Importers that use only other
names, such as `from M import other` or `M.other()`, do not count.

Each observation is a coverage loss. Discovery does not follow the process,
inline program or module that the site starts. Code reached only that way is
neither selected nor duplicate-scanned, and changes such a child makes to its
own or the job's environment are unchecked. The workflow command check reads
only the test source's own literal text. A fully computed child, such as a
script path, command line or program read from a file, assembled from
fragments, imported from another module or produced at run time, and a product
function that a test source calls with computed arguments, start without the
workflow command file variables, but they are not otherwise confined:

- they can still find the runner's command files through the runner temporary
  directory, which `RUNNER_TEMP` names, and append to them without a diagnostic;
- they can print stdout workflow commands, such as `::set-output` or
  `::save-state`, which the runner reads from the job log;
- a file that the launcher itself hands to the invocation, such as a Python
  `stdout` argument, is the launcher's own write, and only the launcher's
  rules check it;
- a literal argv that a call receives is trusted to run unchanged; the code
  that launches it keeps its own diagnostic or reviewed gap.

### Lines, comments and data

Shell and PowerShell sources split only on LF, and a trailing CR is dropped.
Other separators, such as U+2028, form feed or a lone CR, stay inside the line.
The continuation character is a backslash in shell and a backtick in PowerShell,
and nothing else. A logical line keeps its first physical line number in
diagnostics. A comment starts only at a word boundary, so `$#` and `a#b` are
words. PowerShell `<# ... #>` comments are removed wherever they occur outside
quoted strings, without changing line numbers. Quoted `<#` and `#>` are data.
A UTF-8 byte-order mark is ignored for parsing.

Heredoc bodies fed to any command other than an interpreter are scanned for
literal references and never parsed as commands. A heredoc writing an environment
file fails when its full output producer is unmodeled. An unquoted shell heredoc
additionally performs expansions: backslash-newline continuations are removed
before checking command substitutions and backticks, which fail coverage with
physical source positions. The complete delimiter word undergoes quote removal,
so `E'OF'` terminates at `EOF`; unsupported delimiter syntax fails visibly.
Quoting any part of the delimiter suppresses body expansion. PowerShell
double-quoted here-strings also expand, and their unmodeled subexpressions fail;
single-quoted here-strings remain literal-reference data. Ordinary quoted data
stays data, including text that resembles the failing forms above.

### Conservative failures and limits

Some ordinary constructs that call no local script still fail, because their
structure is unmodeled: Bash `$(date)` and parenthesized `case` patterns,
PowerShell method calls, and computed operands of unknown commands. PowerShell
`param(...)`, variable assignments, arrays, hashtables, functions, `if (...)`
and `foreach (...)` are parsed as syntax rather than executable command names.
Direct, literal `&` and dot-source calls inside those constructs are followed.
Property/index assignment targets and writes affecting PowerShell command
resolution, including alias mutation, remain unsupported. Make
such a call statically identifiable, or extend central discovery and its
fixtures before onboarding a module whose actions rely on them. Never hide a
call through a module-specific exclusion. The scanner does not prove that
differently written implementations share no logic.

## Detector and reports

CiCd owns `.jscpd.json` and `tools/jscpd/package{,-lock}.json`. The exact detector
version is **jscpd 5.4.3**, including package integrity pins. Installation uses
`npm ci --ignore-scripts`, then `npm audit signatures`, and checks the actual
version before scanning. Installation, signature, version, detector and output
validation failures are scan failures. The locked Python entry point requires
Python 3.12 or later. Dependency installation, module object stores, selected
source copies and raw detector output live in private disposable scratch.

The committed policy is weak mode, **10 lines / 50 tokens**, with the `yaml`,
`bash`, `powershell`, `python`, `javascript` and `typescript` formats, one root per module, `skipLocal`,
absolute report paths and Git ignores disabled. The wrapper authenticates every
reported endpoint against its own selected-file manifest and the original line
range. It gates only fragments involving distinct modules, independently of
jscpd's percentages. Same-module repetition alone passes. Unsupported,
incomplete or malformed reports and paths outside the selected roots fail.

The durable output directory contains:

- `report.json`: schema `hexalith.duplicate-scan.v1`, `result` (`pass` or `fail`),
  detector and policy observations, top-level errors, module names, full source
  revisions, selected original paths, per-module errors and test boundary
  `observations` (`path`, `line` and `reason`), and findings with format,
  lines, tokens, fragment and both original module/path/line endpoints. Readers
  that ignore `observations` keep their verdict: an observation is never an error.
  `errorSources` has one entry per row error, in order. A discovery error that
  names one selected source as `path:line: diagnostic` has its `path`, `line`,
  `diagnostic`, `span` and `lineSha256`, plus `callers`. `span` is the first and
  last line of the innermost Python statement holding the reported line, or only
  a compound statement's header when the line is there. `lineSha256` is the
  SHA-256 of those LF-split lines' exact bytes, joined by LF. Each `line N` in
  the diagnostic is a caller in the same source, listed in `callers` with its
  own `line`, `span` and `sha256`. `lineSha256` is null outside Python sources,
  because shell, PowerShell and action files can hold embedded code with another
  line split. It is also null for a whole-file diagnostic, such as invalid
  Python source or a failed discovery, and for any coverage-limit diagnostic.
  The same holds when a site or caller has no statement, or the source has a
  lone CR, U+0085, U+2028 or U+2029. Every other error, and every error of a row
  whose discovery hit a coverage limit, a pinned-source failure or a failure
  outside discovery, has a null entry. Non-executing speculative probes that
  fail to acquire a pin still add a row error (`pinned-source probe failed` or
  `pinned-source acquisition failed`). Only acquisition failures recorded in
  `pin_errors` (authorized submodule failures, or an executing/import reference
  into an unconfigured gitlink) blank every `errorSources` entry; probe-only
  failures leave other located errors intact.
- `summary.md`: the readable verdict, source coverage, diagnostics, boundary
  observations and copied fragments with the original locations of code to move
  into Builds. Each fragment is a top-level fenced block longer than any backtick
  run it contains, so module text stays inert Markdown. Fragment lines follow
  the detector's LF-only line numbering.

The scan job seeds both files before checkout, writes the Markdown to the
Actions summary and attempts to upload the two files even after an ordinary
failure. Cancellation or runner loss can interrupt finalization. Successful
uploads are retained for 90 days as `hexalith-nightly-scan-<attempt>`. An
unavailable controller or tooling leaves the failed seed in place. Reports
contain no scan credentials. Selected scope and findings are deterministic for
unchanged source revisions and policy. Observation metadata and future live
main revisions may differ.

For a module's release acceptance, the read-only acceptance tool checks the
scan row for its exact dispatch commit. It uses the same attempt's artifact for
historical Nightly runs with a scan job. To qualify a newer Nightly on demand,
start the scan after the current Nightly attempt starts while the live module
heads still match its dispatch SHAs; a Nightly rerun needs a new scan. The
reader evaluates a single listing of at most 100 completed independent scans on
`main` since the current Nightly attempt started. It uses the current attempt
of the first qualifying run, ordered by creation time and run ID, with a row
for the exact dispatch commit, and skips a run whose attempt changes while its
report is read. A failed row or duplicate involving the module still fails
acceptance if a later scan passes. Record the deciding scan run and attempt,
artifact name, ID and SHA-256 digest, and dispatch SHA alongside the compact
receipt. See [Testing on demand](nightly.md#testing-on-demand).

For a standalone local scan, use an existing checkout and toolchain and retain
outputs outside disposable scratch. `UV_NO_CACHE=1` puts uv's temporary cache and
environments under the wrapper's scratch and propagates to child uv processes:

```sh
SCAN_DIRECTORY="$PWD/../cicd-duplicate-scan-observations" run-with-temp env UV_NO_CACHE=1 uv run --locked --script --python 3.12 tools/scan.py
```

Use the [Linux bootstrap](../README.md#linux-maintainer-quickstart) for uv 0.13.7,
Python 3.12 and adjacent script locks. Use Node 24 with npm, plus PowerShell 7
(tested: 7.6.2; `pwsh`) when PowerShell
sources are reachable. A fixed parser helper reads source on stdin through
the native parser's `ModuleAnalysis` mode, avoiding host module lookup and type
resolution. It never evaluates, imports or dot-sources module text. The internal
analysis API must be present; incompatible PowerShell versions fail explicitly.
An unavailable parser, timeout, parse error or malformed parser output fails
coverage explicitly. Profiles are disabled. Run from a checkout containing the committed
policy and live [registrations](../setup/), including those awaiting adoption;
local synthetic registrations belong in temporary test repositories. npm needs
HTTPS access to `https://registry.npmjs.org` for the integrity-locked jscpd 5.4.3
and TypeScript 6.0.3 packages
and access to signature/provenance verification services. `npm audit signatures`
is mandatory: a refusal or failed audit fails the scan, including zero-scope
scans. Production scans additionally need anonymous GitHub Git access.

The focused integration case installs and verifies the real pinned detector,
then measures substantial copied examples in all six configured
formats. It requires compatible PowerShell 7 with the native `ModuleAnalysis`
API (tested: 7.6.2) even when no live registered module has PowerShell sources;
its fixtures include that format. For a fresh bootstrap, insert the focused
command below inside `BOOTSTRAP`, after the offline suite and before the final
assertions and cleanup. Omit its `run-with-temp` prefix because the outer wrapper
already owns scratch; the bootstrap deletes its checkout and uv on exit.
Standalone use requires an existing parent checkout and toolchain. Run from the
parent root with Node 24/npm and `pwsh` on `PATH`:

```sh
run-with-temp env UV_NO_CACHE=1 uv run --locked --script --python 3.12 tools/tests/test_scan.py \
  ScanTests.test_all_six_languages_use_actual_pinned_detector -v
```

This case uses local synthetic Git sources rather than live module origins.
Registry or signature access failures leave detector integration unproven;
offline controller success does not qualify it.

## Reviewed coverage gaps

A reviewed coverage gap is a discovery diagnostic that a recorded human decision
accepts. The scan still fails and reports it: the row stays `fail`, and
`report.json`, `summary.md` and the scan workflow keep the error. Only module
acceptance in `tools/nightly_acceptance.py` accepts such a row. Every error must
match an entry recorded for that module in
[`tools/scan-coverage-gaps.json`](../tools/scan-coverage-gaps.json) at the scan's
controller revision. The scan itself never reads that file.

An entry names the module, path and diagnostic, the reported statement's or
line's `line_sha256` and the `caller_sha256` of each caller statement in order.
Python sources digest the full AST statement span; non-Python sources without
ambiguous line breaks digest the exact reported LF line. It
also has `occurrences`, the most matching errors it covers, and its `decision`.
Line numbers never identify a gap. Embedded numbers are written `line N`, so a
moved statement with unchanged text still matches. Acceptance fails as before
on a changed statement or caller, an unlisted or extra error, or a missing
digest. It also fails on a revision mismatch, a run-level error, a finding
involving the module, or an incomplete row. A malformed record fails every row
that needs it: unknown keys, duplicates, bad digests and invalid module names
are malformed. An entry for another module never affects the judged one.
`tools/check_global.py` requires every recorded module to have a
`setup/*.yml` registration. The digests cover the reported and caller
statements only, not other code that the diagnostic depends on.

Each entry needs a recorded human decision. Its `decision` names the story
whose spec change log records that decision, and the entry's date. To propose
entries from a report, run
`python3 -I tools/scan_gap_candidates.py <report.json> --module <Repo> --story <key> --date <YYYY-MM-DD>`.
It prints candidate entries and lists errors that acceptance can never match. It
never writes the record. Commit only the entries that the decision covers. The
acceptance report lists each accepted gap and every unused entry or occurrence.
The receipt records their counts with the record's revision and blob ID. The
acceptance scan detail and receipt also count the row's test boundary
observations, omitted when there are none.

## Calibration and retuning

The retained [detector investigation](../_bmad-output/implementation-artifacts/story-9-detector-investigation.md)
records actual pinned-detector runs on 2026-11-15. Weak-mode exact-copy corpora
gave these measurements:

| Format | Substantial copied corpus | Measured tokens | At 10 lines / 100 tokens |
| --- | --- | --- | --- |
| Python | 18 print statements | 144 | Detected |
| Bash | 18 printf statements | 72 | Missed |
| PowerShell | 18 Write-Output statements | 72 | Missed |
| YAML | 12 two-line named steps | 180 | Detected |

The 50-token floor preserves the substantial shell and PowerShell blocks; the
10-line floor removes short scaffolding. Detector fence behavior is empirical:
an exactly five-line Python block with 90 tokens produced no clone at a
five-line minimum. Test examples must exceed both floors comfortably instead of
assuming inclusive boundaries from option names.

The 2026-11-15 scanner fixtures additionally measured the final 10/50 policy
through the production controller and real Git snapshots: YAML 36 lines / 216
tokens, Bash 18 / 54, PowerShell 18 / 72, and Python 18 / 144 all failed with
actionable cross-module findings. Three-statement fragments in each format
passed; same-module copies passed. These are historical four-format observations.
The current `ScanTests.test_all_six_languages_use_actual_pinned_detector` case
also covers JavaScript and TypeScript and prints its measured calibration
results; the focused command above reproduces the current case.

The anonymous live-source measurements were:

| Module | Captured full main revision | Tracked action files | Optional broader Python tooling diagnostic |
| --- | --- | --- | --- |
| Hexalith.Memories | `2c2e9b58990638ededf22e8e67ff5c12de75b434` | 0 | 75 files |
| Hexalith.Tenants | `d89f234c4f020373aaabe0e3699ecdb5097b1079` | 0 | 22 files |

Their production action scope was empty. A separate diagnostic over all 97 Python
tooling files found zero cross-module copies at weak-mode 5/50 and 10/100. Those
files were outside production scope and are not added merely to manufacture
noise. These observations do not establish future noise rates for nonempty
action corpora and justify no module or language exclusions.

To retune, retain full live source identities and scope counts, run the real
pinned detector against substantial and short boilerplate examples in all six
formats, and compare findings before changing the central policy. Classify
false positives by the copied code and line ranges, then rerun the same corpus
with the candidate thresholds. Commit the measured tradeoff and keep the
substantial-clone, same-module, suppression and zero-scope checks enabled:

```sh
run-with-temp env UV_NO_CACHE=1 uv run --locked --script --python 3.12 tools/tests/test_scan.py -v
run-with-temp env UV_NO_CACHE=1 uv run --locked --script --python 3.12 tools/tests/test_nightly_workflow.py -v
```

Record one-line results and log digests; keep raw logs in disposable scratch or
the producing Actions run. No test
may silently skip detector integration. Moving shared code into Builds and
deleting module copies is a separate authorized change after inspecting the
reported fragments.


## Literal npm and JavaScript/TypeScript reachability

Story 18 adds JavaScript and TypeScript without changing the 10-line/50-token
threshold, bounds, suppression rejection or cross-module-only failure policy.
A literal `npm --prefix <directory> run <script>` or declared literal npm
workspace follows its named recipe and applicable lifecycle recipes. Each
distinct operand set on the main recipe is discovered separately, up to 32 sets
per directory and recipe name; lifecycle `pre`/`post` recipes stay one-shot.
The selected workspace must have regular committed `package.json` and
`package-lock.json` inputs. A tracked `.npmrc` may only contain the exact
`engine-strict=true` setting. All tracked JavaScript/TypeScript in that workspace
is selected, including Playwright configuration, global setup and reporters.
Fixed installed Playwright CLI invocations use this same scope. The scanner follows every literal server command in a static conditional
configuration, supports `node --test` and `node --experimental-strip-types
--test` with explicit tracked files, and follows `cross-env` with literal
non-resolution `NAME=VALUE` assignments. It never calls npx or evaluates a
module's configuration to determine files.

The controller's integrity-locked TypeScript 6.0.3 parser reads source through
stdin and emits syntax facts. Relative imports (including verified relative
imports into `references/Hexalith.Builds/Tools/` via the module's committed
`.gitmodules` Builds gitlink, which are audited as shared runtime code without
creating cross-module duplicates between modules that both reference Builds),
literal tsconfig baseUrl/path aliases, `createRequire(new URL('./.../package.json', import.meta.url))`
verified against that target workspace's `package-lock.json` and `.npmrc`,
`spawn`/`execFile` with `process.execPath` and `fileURLToPath(new URL('./...', import.meta.url))`,
`page.evaluate` data-URL imports sourced directly from `readFile(new URL('./...', import.meta.url))`,
single-bound `resolve(dirname(fileURLToPath(import.meta.url)), ...)` + literal-call
`execFileSync('git', args, { cwd: root })` helpers, and supported cross-language process
literals extend closure beyond the workspace. Bare package imports must be in
its lock; Node builtins are external.
Computed imports, process commands, process resolution changes, indirect
TypeScript configuration and computed setup/configuration paths fail with source
diagnostics. A conservative whole-workspace selection does not excuse an unsafe
path or unresolved execution. Unmodeled package managers and recipe forms remain
fail-closed. The parser and detector are installed and signature-verified in
controller scratch before discovery, including zero-scope scans.
