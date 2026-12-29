#!/usr/bin/env python3
"""The copy guard across import aliases (group R11-ARBITER-PLANT, phase 2; features_freeze.py condition 4).

Metric: the `copy:` refusals `features_freeze.tree_refusals` prints for the tree at --at, by the guard as it
stands at --guard. With --plant-alias, it also prints those of the same tree with tests/plants.py's `_t2_coord` appended
to tests/features_plan.py through three seam aliases (control A, as #3907's head wrote it).

Run:      python3 dev/audit/harnesses/r11_arbiter_plant_alias.py --at SHA --guard SHA [--plant-alias]
          (from the repository root; each SHA is read by `git archive`, the working tree is not read).

Expected: guard at this group's head, tree at its merge base: _dhw_ctx and _hsr_opt refused; tree at the head:
          none; control A at the head: _t2_coord refused.

Null:     the guard at the merge base, on the same trees, refuses none of them (the text rule the group replaces).
Baseline: the merge base of the pull request that lands this file.
"""
import argparse
import importlib.util
import io
import json
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

GUARD = "dev/audit/harnesses/features_freeze.py"
ALIASES = ("\n\nfrom harness import FakeEntry as _FfzEntry\n"
           "from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _FfzCoord\n"
           "from plants import _T2_DATA as _FFZ_T2\n\n\n")


def tree(sha: str, dest: Path) -> None:
    """The files the guard reads, at `sha`, under `dest`."""
    blob = subprocess.run(["git", "archive", sha, "tests", "custom_components/heatpump_optimizer/manifest.json"],
                          check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(blob)) as tar:
        tar.extractall(dest, filter="data")


def guard(sha: str, root: Path):
    """features_freeze.py as it stands at `sha`, loaded over the tree at `root`."""
    path = root / GUARD
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(subprocess.run(["git", "show", f"{sha}:{GUARD}"], check=True, capture_output=True,
                                   text=True).stdout)
    spec = importlib.util.spec_from_file_location(f"ffz_{sha}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def planted(mod, root: Path) -> list[str]:
    """Control A: `_t2_coord` re-spelled through seam aliases, appended to the plan seam script."""
    import ast
    plants = (root / mod.PLANTS).read_text()
    (node,) = [n for n in ast.parse(plants).body if isinstance(n, ast.FunctionDef) and n.name == "_t2_coord"]
    src = "".join(plants.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
    text = ALIASES + (src.replace("HeatPumpOptimizerCoordinator(", "_FfzCoord(").replace("FakeEntry(", "_FfzEntry(")
                      .replace("_T2_DATA", "_FFZ_T2"))
    seams = {str(p.relative_to(root)): p.read_text() for p in sorted((root / "tests").glob("features_*.py"))}
    seams["tests/features_plan.py"] += text
    return mod.refusals((root / mod.FROZEN_SCRIPT).read_text(), json.loads((root / mod.MANIFEST).read_text()),
                        seams, plants_source=plants)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--at", required=True)
    ap.add_argument("--guard", required=True)
    ap.add_argument("--plant-alias", action="store_true")
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        tree(a.at, root)
        mod = guard(a.guard, root)
        out = planted(mod, root) if a.plant_alias else mod.tree_refusals(root)
    copies = sorted(r.split(",")[0].split(" binds ")[1] for r in out if r.startswith("copy:"))
    print(f"RESULT at={a.at[:10]} guard={a.guard[:10]} plant_alias={int(a.plant_alias)} "
          f"copies={len(copies)} names={','.join(copies) or '-'} other_refusals={len(out) - len(copies)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
