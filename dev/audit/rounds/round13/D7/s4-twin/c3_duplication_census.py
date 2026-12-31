#!/usr/bin/env python3
"""Measure C3 gapped_clones duplication_copies vs adjacent-window tests/structure.py census.

Metric: duplication_copies counted by archscore.counters.gapped_clones (gap=None vs gap=0) and effect of removing dead held_limits in zone_physics._step_valved_fast.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4-twin/c3_duplication_census.py
Expected: gapped_copies=3 count (exact), adjacent_copies=0 count (exact), gapped_to_zero_dS=17.8556 score
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, Python 3.14.7
"""
from __future__ import annotations

import os

for _pin in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_pin, "1")

import ast
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tools" / "audit"))

from archscore import counters as K, score, vector  # noqa: E402
from archscore.metrics import common as C  # noqa: E402


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _copies(groups: list[list[tuple[str, str, int]]]) -> int:
    return sum(len(g) - 1 for g in groups)


def _measure(root: Path, gap: int | None) -> list[list[tuple[str, str, int]]]:
    S = vector.load_structure(root)
    trees = [(p, C.parsed(p, root)) for p in sorted(S.PACKAGE_DIR.rglob("*.py"))]
    return K.gapped_clones(S, trees, gap=gap)


def _held_limits_is_dead(root: Path) -> bool:
    p = root / K.PKG / "zone_physics.py"
    tree = ast.parse(p.read_text())
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name == "_step_valved_fast":
            stores = [x for x in ast.walk(n) if isinstance(x, ast.Name) and x.id == "held_limits" and isinstance(x.ctx, ast.Store)]
            loads = [x for x in ast.walk(n) if isinstance(x, ast.Name) and x.id == "held_limits" and isinstance(x.ctx, ast.Load)]
            return len(stores) == 1 and len(loads) == 0
    return False


def main() -> int:
    p0, t0 = time.process_time(), time.thread_time()
    sw0 = _swapins()

    gapped = _measure(ROOT, gap=None)
    adjacent = _measure(ROOT, gap=0)
    gapped_n = _copies(gapped)
    adjacent_n = _copies(adjacent)
    dead_hl = _held_limits_is_dead(ROOT)

    for g in gapped:
        print(f"CLASS size={len(g)} copies={len(g) - 1} {g}")

    # Perturbation: remove the unused `held_limits` line in `_step_valved_fast` in a temp copy.
    dead_line = "    held_limits = (limits or plant.direct_limits(dt_hours)) if step.measured_kw is None else None\n"
    with tempfile.TemporaryDirectory(prefix="d7-s4-c3-") as tmp:
        copy_root = Path(tmp)
        shutil.copytree(ROOT / K.PKG, copy_root / K.PKG, ignore=shutil.ignore_patterns("__pycache__"))
        zp = copy_root / K.PKG / "zone_physics.py"
        lines = zp.read_text().splitlines(keepends=True)
        # Only drop the occurrence inside _step_valved_fast (line 961).
        target_idx = next(
            i for i, ln in enumerate(lines)
            if i >= 950 and ln == dead_line
        )
        del lines[target_idx]
        zp.write_text("".join(lines))
        C.reset_caches()
        after_rm_dead = _measure(copy_root, gap=None)
    after_rm_dead_n = _copies(after_rm_dead)

    w = score.weights()
    ds_all = score.term(w["duplication_copies"], gapped_n, 0)
    ds_dead_rm = score.term(w["duplication_copies"], gapped_n, after_rm_dead_n)

    print(f"RESULT gapped_classes={len(gapped)} count")
    print(f"RESULT gapped_copies={gapped_n} count")
    print(f"RESULT adjacent_copies={adjacent_n} count")
    print(f"RESULT zone_physics_held_limits_dead={1 if dead_hl else 0} count")
    print(f"RESULT after_removing_dead_held_limits_copies={after_rm_dead_n} count")
    print(f"RESULT after_removing_dead_held_limits_dS={ds_dead_rm:.4f} score")
    print(f"RESULT gapped_to_zero_dS={ds_all:.4f} score")

    dp, dt = time.process_time() - p0, time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
