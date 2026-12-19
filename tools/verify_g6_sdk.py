"""Independent, read-only verification of the frozen Projects workflow correction."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

PROPOSAL = "docs/proposals/projects-g6-sdk-887e17f4"
PROPOSAL_SHA = "c6c92bf9007858f243b994de643b00a828641a1f906d74f347218b02b072b63b"
REFERENCES = "580468f83a8e928618da61b07ba46b81f7e8968c"
WORKFLOW = ".github/workflows/ci.yml"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def reviewed(raw, patch):
    # The digest locks the original proposal, including its scope and object modes.
    require(hashlib.sha256(raw).hexdigest() == PROPOSAL_SHA, "proposal differs from owner review")
    value = json.loads(raw)
    require(hashlib.sha256(patch).hexdigest() == value["patch_sha256"], "workflow patch changed")
    return value


def check(git, raw, patch, tree):
    """Check the canonical diff and every tree entry without using the writer's index."""
    value = reviewed(raw, patch)
    base = value["base_commit"]
    require(git.resolve(base + "^{tree}") == value["base_tree"] and tree == value["result_tree"],
            "unreviewed Projects tree")
    before, after = git.items(base), git.items(tree)
    for revision, entries, key in ((base, before, "before"), (tree, after, "after")):
        require(entries.get(WORKFLOW) == tuple(value[key][WORKFLOW]), "workflow blob or mode changed")
        require(git.resolve(revision + ":references") == REFERENCES and
                sum(item[0] == "160000" for item in entries.values()) == 14, "frozen gitlinks changed")
        require(not any(p.casefold() == ".github/hexalith-ci.json" for p in entries), "Projects adopted")
    require(before.keys() == after.keys() and
            [p for p in before if before[p] != after[p]] == [WORKFLOW], "unexpected changed paths")
    require(git.run("diff-tree", "--no-commit-id", "-r", "--binary", "--full-index", "--no-renames",
                    base, tree) == patch, "noncanonical workflow change")


def local(projects):
    """Reconstruct from the exact base with a private bare clone. No network or checkout."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("sdk_runtime", Path(__file__).with_name("delivery_runtime.py"))
    rt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rt)
    folder = Path(__file__).resolve().parents[1] / PROPOSAL
    raw, patch = (folder / "proposal.json").read_bytes(), (folder / "projects.patch").read_bytes()
    value = reviewed(raw, patch)
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch)
        git = rt.Git(root / "review.git")
        subprocess.run(["git", "-c", "protocol.file.allow=always", "clone", "--local", "--bare", "--shared", "--no-recurse-submodules",
                        "--template=", "--quiet", str(projects.resolve()), str(git.root)],
                       env=git.env, check=True, timeout=120)
        require(git.resolve("HEAD") == value["base_commit"], "unexpected Projects checkout")
        # Replace just the leaf by rebuilding its ancestor trees. No index or commit.
        work = root / "files"
        file = work / WORKFLOW
        file.parent.mkdir(parents=True)
        file.write_bytes(git.blob(value["base_commit"], WORKFLOW))
        subprocess.run(["git", "apply", "--whitespace=error", "-"], cwd=work, input=patch,
                       env=git.env, check=True, timeout=30)
        replacement = git.run("hash-object", "-w", "--stdin", data=file.read_bytes()).strip()
        for directory, name in ((".github/workflows", "ci.yml"), (".github", "workflows"), ("", ".github")):
            tree = value["base_commit"] + (":" + directory if directory else "")
            records = git.run("ls-tree", "-z", tree).split(b"\0")
            for i, record in enumerate(records):
                if record.endswith(b"\t" + name.encode()):
                    records[i] = record.split(b"\t")[0].rsplit(b" ", 1)[0] + b" " + replacement + b"\t" + name.encode()
            replacement = git.run("mktree", "--missing", "-z", data=b"\0".join(records)).strip()
        check(git, raw, patch, replacement.decode())
        print("Verified sole regular workflow change and 14 frozen gitlinks", replacement.decode())


if __name__ == "__main__":
    local(Path(sys.argv[1]))
