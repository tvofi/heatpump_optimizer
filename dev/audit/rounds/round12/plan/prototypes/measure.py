"""Read the seven M3 prototypes with the frozen scorer: each patch alone, then all of them.

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/plan/prototypes/measure.py TREE [--together] PATCH...

TREE is a checkout; its package and tests are copied to a temporary directory and only the copy is
patched. The patches are harnesses/a6/m7_p*.patch of r12pre/find/D7-k1 at 288181b434; P1 has the
context of one hunk re-cut for main 7aaeca63f4, no changed line different. One line per reading: the
metrics that moved, the rises (an empty list is admissible) and the dS that `score.delta` gives at the
frozen weights. The null control is the unpatched copy, read twice.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKIP = shutil.ignore_patterns("__pycache__", "golden", "mutation_ledger")


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--together"]
    root, patches = Path(args[0]).resolve(), [Path(p).resolve() for p in args[1:]]
    sys.path.insert(0, str(root / "tools" / "audit"))
    from archscore import score, vector

    def read(use: list[Path]) -> dict:
        with tempfile.TemporaryDirectory(prefix="m3-") as tmp:
            for part in ("custom_components", "tests"):
                shutil.copytree(root / part, Path(tmp) / part, ignore=SKIP)
            for p in use:
                subprocess.run(["patch", "-p1", "-s", "--forward", "-d", tmp, "-i", str(p)], check=True)
            return vector.measure(Path(tmp))

    base = read([])
    alone = [] if "--together" in sys.argv else [(p.name, [p]) for p in patches]
    for name, use in [("null control", []), *alone, ("together", patches)]:
        cur = read(use)
        d = score.delta(base, cur)
        print(name, "dS", d["dS"], "admissible", d["admissible"], "rises", d["rises"],
              {k: [base[k], cur[k]] for k in base if cur.get(k) != base[k]}, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
