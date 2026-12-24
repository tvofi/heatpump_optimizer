#!/usr/bin/env python3
"""#4645 companion: dead-control enumerator for agy_cloud_admin_merge.py (D11-k3-8).

Replaces each `raise SystemExit(` above `def run_self_test(` in a temporary copy
of tools/audit/seat/agy_cloud_admin_merge.py (never modifying the working tree)
with `print(` and runs `--self-test`. Exit code 0 counts as a dead control.

Metrics:
  RESULT refusal_lines=<n>
  RESULT dead=<d>
  RESULT live=<l>

Command:
  python3 -I dev/audit/harnesses/r12_4645_deadctl.py [--target <path>]
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", type=Path, default=ROOT / "tools" / "audit" / "seat" / "agy_cloud_admin_merge.py")
    args = ap.parse_args()
    target = args.target.resolve()
    orig = target.read_text(encoding="utf-8")
    lines = orig.splitlines(True)
    cutoff = next(i for i, ln in enumerate(lines) if ln.startswith("def run_self_test("))
    dead: list[int] = []
    live: list[int] = []

    with tempfile.TemporaryDirectory() as td:
        work = Path(td) / "tree"
        # Copy minimal sibling tree so _load() resolves proof_watch, dependabot_merge, budget_raise_gate.
        for rel in ("tools/audit/seat", "tools/pr", "tools/policy", "tests"):
            src = ROOT / rel
            if src.is_dir():
                shutil.copytree(src, work / rel, ignore=shutil.ignore_patterns("__pycache__"))
        copy_target = work / "tools" / "audit" / "seat" / "agy_cloud_admin_merge.py"
        for i in range(cutoff):
            if "raise SystemExit(" not in lines[i]:
                continue
            mut = list(lines)
            mut[i] = mut[i].replace("raise SystemExit(", "print(", 1)
            copy_target.write_text("".join(mut), encoding="utf-8")
            p = subprocess.run([sys.executable, "-I", str(copy_target), "--self-test"], capture_output=True, text=True)
            if p.returncode == 0:
                dead.append(i + 1)
                print(f"DEAD line {i + 1}: {lines[i].strip()}")
            else:
                live.append(i + 1)

    print(f"RESULT refusal_lines={len(dead) + len(live)}")
    print(f"RESULT dead={len(dead)}")
    print(f"RESULT live={len(live)}")
    return 0 if not dead else 1


if __name__ == "__main__":
    sys.exit(main())
