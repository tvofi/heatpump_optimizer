#!/usr/bin/env python3
"""R11-REINTAKE-dhw-seeds (D0-s1-01): the DHW path's space seed set, swept over every DHW cell of round 11's D0-s1.

WHY IT EXISTS. ``HeatPumpOptimizer._solve_space`` anchors the DHW path's
first space multi-start on the smooth price guess, where the space-only path
anchors on the reference thermostat's demand. Every candidate seed set of
PR #4174 (variants B, A, C, D, m-q) was measured with this sweep and none
both closed the finder's cells and stayed inside main's five-start work, so
main's set stands. A later change to that seed set runs it at its checkout
and at its merge base and diffs the two.

  cells    every cell of dev/audit/rounds/round11/D0/s1/cells.py whose arm
           solves with hot water (dhw-6h, dhw-24h, dhw-48h, twozone-dhw-24h,
           pinned-dhw-24h, wood-coil, coord_dhw, coord_all_features: 64 cells).
           Per cell, one ROW line gives ncand0 (candidates of the first
           ``optimizer:_multi_start_minimize`` call) and f0 (that call's
           objective at the x it returns). It adds gap0, meaning f0 less
           race.py's recorded best feasible challenger for that call
           (out/<cell>.json, baseline 92d38ecb, equal at main 0718b3c629 to
           every printed digit for the finder's cells). Last come obj (the
           shipped OptimizationResult.objective_value) and cpu (the process
           seconds of the cell's solve; provisional: shared box).

  fixtures the golden fixtures env_drift.py names as moved, each solved by
           tests/golden.py's capture: one OBJ line, the objective_value of
           every optimize() call the capture makes.

Count key: the shipped objective_value and the first call's objective at the
x production returns, never an input attribute. Compare two runs with
``cmp`` (prints per-cell deltas and the up/down/same counts; a delta under
1e-6 counts as same).

Run:

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py cells [substring] > head.txt
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py fixtures away_setback,horizon_48h
    python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py cmp base.txt head.txt

Null control: the same command at the merge base (git worktree), whose rows
the head's are diffed against; a DHW-off cell is not in the sweep because
the DHW-off path's starts are byte-identical (env_drift.py --all).
Writes nothing.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import sys
import time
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
D0S1 = ROOT / "dev/audit/rounds/round11/D0/s1"
DHW_ARMS = ("dhw-6h", "dhw-24h", "dhw-48h", "twozone-dhw-24h", "pinned-dhw-24h", "wood-coil",
            "coord_dhw", "coord_all_features")


def cells(flt: str) -> None:
    sys.path[:0] = [str(D0S1)]
    import cells as cellmod
    import race

    for cell in cellmod.cells():
        if cell.split("/")[2] not in DHW_ARMS or flt not in cell:
            continue
        rec = json.loads((D0S1 / "out" / (cell.replace("/", "__") + ".json")).read_text())["calls"][0]
        t = time.process_time()
        cap, _, res = race.capture_cell(cell)
        cpu = time.process_time() - t
        call = cap.calls[0]
        f0 = race.fval(call, call["x"])
        gap = f0 - rec["f_best"] if "f_best" in rec else float("nan")
        print(f"ROW {cell} ncand0={len(call['candidates'])} f0={f0:.6f} gap0={gap:.6f} "
              f"obj={res.objective_value:.6f} cpu={cpu:.1f}", flush=True)


def fixtures(names: str) -> None:
    sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "custom_components")]
    import golden
    from heatpump_optimizer import optimizer as om

    seen = []
    orig = om.HeatPumpOptimizer.optimize

    def rec(self, *a, **k):
        r = orig(self, *a, **k)
        seen.append(r)
        return r

    om.HeatPumpOptimizer.optimize = rec
    for name in names.split(","):
        seen.clear()
        golden.capture(name, golden.SCENARIOS[name])
        print(f"OBJ {name} " + " ".join(f"{r.objective_value:.6f}" for r in seen), flush=True)


def load(path: str) -> dict[str, dict[str, str]]:
    out = {}
    for line in Path(path).read_text().splitlines():
        if line.startswith("ROW "):
            parts = line.split()
            out[parts[1]] = dict(x.split("=", 1) for x in parts[2:])
    return out


def cmp(base: str, head: str) -> None:
    a, b = load(base), load(head)
    rows = [(k, float(a[k]["obj"]), float(b[k]["obj"]), float(a[k]["cpu"]), float(b[k]["cpu"]))
            for k in a if k in b]
    for k, o0, o1, _, _ in rows:
        print(f"{k:55s} n {a[k]['ncand0']}->{b[k]['ncand0']} gap0 {float(a[k]['gap0']):+.4f}->"
              f"{float(b[k]['gap0']):+.4f} obj {o0:.4f}->{o1:.4f} d={o1 - o0:+.4f}")
    d = [o1 - o0 for _, o0, o1, _, _ in rows]
    print(f"RESULT cells={len(d)} count")
    print(f"RESULT obj_down={sum(x < -1e-6 for x in d)} count")
    print(f"RESULT obj_up={sum(x > 1e-6 for x in d)} count")
    print(f"RESULT obj_same={sum(abs(x) <= 1e-6 for x in d)} count")
    print(f"RESULT sum_dobj={sum(d):+.4f} objective")
    print(f"RESULT cpu_base={sum(r[3] for r in rows):.1f} s provisional")
    print(f"RESULT cpu_head={sum(r[4] for r in rows):.1f} s provisional")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "cells"
    if mode == "cells":
        cells(sys.argv[2] if len(sys.argv) > 2 else "")
    elif mode == "fixtures":
        fixtures(sys.argv[2])
    elif mode == "cmp":
        cmp(sys.argv[2], sys.argv[3])
    else:
        sys.exit(f"unknown mode {mode}")
