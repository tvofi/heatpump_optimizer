#!/usr/bin/env python3
"""The merge train's undefined-name collision read, replayed on main's history.

    python3 dev/audit/harnesses/merge_collision_names.py pair <base> <head>
    python3 dev/audit/harnesses/merge_collision_names.py corpus <N> [<ref>]

Subcommand `pair`: git's merge tree of <base> and <head>, then for each .py file both
sides changed since their merge base, the names tools/audit/seat/merge_train.py
`collision_names` reads as undefined in the merge and in neither side. It prints one
`<path> [names]` line, then `files changed on both sides: <n>`.
Subcommand `corpus`: the same read over the last <N> first-parent merges of <ref>
(default origin/main), each merge commit as the merge, its parents as the
sides; one `HIT <merge> <path> [names]` line per finding, then a summary line.

The production rule is imported, never re-implemented (tests/README.md).
Perturbation: `pair 1f7c59ebc4 333aba9074` (#3651's main and #3635's head,
the #3661 collision) prints `tools/audit/seat/orchestrator_tick.py
['SEAT_WINDOW_MIN']`; the same read with the hotfix's text is clean.
Exit 0 but on a usage error: an enumerator, not a gate.
"""
import importlib.util
import subprocess
import sys
from pathlib import Path



def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)
_spec = importlib.util.spec_from_file_location("merge_train", ROOT / "tools/audit/seat/merge_train.py")
mt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mt)


def git(*a: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *a], capture_output=True, text=True, cwd=ROOT)


def show(at: str, path: str) -> "str | None":
    r = git("show", f"{at}:{path}")
    return None if r.returncode else r.stdout


def both_py(base: str, head: str) -> "list[str]":
    mb = git("merge-base", base, head).stdout.strip()
    sides = [set(git("diff", "--no-renames", "--name-only", mb, x).stdout.split()) for x in (base, head)]
    return sorted(p for p in sides[0] & sides[1] if p.endswith(".py"))


def main(argv: "list[str]") -> int:
    if argv[:1] == ["pair"] and len(argv) == 3:
        base, head = argv[1:]
        tree = git("merge-tree", "--write-tree", base, head).stdout.split()[0]
        files = both_py(base, head)
        for p in files:
            print(p, mt.collision_names(show(tree, p), show(base, p), show(head, p)))
        print(f"files changed on both sides: {len(files)}")
        return 0
    if argv[:1] == ["corpus"] and len(argv) in (2, 3):
        ref = argv[2] if len(argv) == 3 else "origin/main"
        rows = git("log", "--first-parent", "--merges", f"-{int(argv[1])}", "--format=%H %P", ref).stdout.splitlines()
        files = hits = 0
        for r in rows:
            mc, b, h = r.split()[:3]
            for p in both_py(b, h):
                files += 1
                got = mt.collision_names(show(mc, p), show(b, p), show(h, p))
                if got:
                    hits += 1
                    print(f"HIT {mc[:10]} {p} {got}", flush=True)
        print(f"merges read: {len(rows)}; .py files changed on both sides: {files}; findings: {hits}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
