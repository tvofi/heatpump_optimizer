#!/usr/bin/env python3
"""Solve time and solver evaluations of two trees on the replayed houses.

    python3 tools/replay/release_speed.py OLD NEW [--fixture F] [--rounds 3]
    python3 tools/replay/release_speed.py --plant-check
    python3 tools/replay/release_speed.py --self-test

OLD and NEW are git refs. Each is checked out in a temporary worktree and
replayed by its own ``tests/replay.py`` (the only replay path), over this
checkout's fixtures, one process at a time. A round runs OLD, NEW and OLD a
second time (the null), in an order that rotates between rounds. In each round
the null replay takes the same house with one continuous parameter changed in
its last digits, a different change per round, so the null measures both clock
noise and the solver's path sensitivity without adding a threshold. Per house
it prints each arm's median and spread of the solve CPU time summed over the
replay, the reference solve beside each time (``stress.reference_solve``,
sampled around every solve), and the scipy evaluations.

RED (rc 1) only beyond the command's own null: NEW/OLD of the time over the
reference exceeds the widest OLD/OLD reading (either direction), or NEW's
evaluations exceed OLD's by more than the null moved them. rc 2 means it could
not measure. ``--plant F`` slows NEW's solves by the factor F.

Caveats:
- Evaluations are ``nfev + njev``. Where a release moves runs from scipy's own
  gradient to the batched one, one count stands for a whole batch of
  evaluations, so the figure falls or rises without the work doing so; releases
  on both sides of such a change cannot be compared by it.
- With equal trees and three rounds, normal noise on the time arm gives a false
  RED in about 5 of 100 runs per house (simulated, 200000 draws), so about 1 in
  10 over two houses.
- Because OLD and NEW each run once deterministically while the null draws R
  perturbed paths, the worst-case false-RED chance on evaluations for one house
  is 1/(R + 1) (about half that when OLD sits near the middle): 3 rounds give
  up to 25% (~12.5% centered); use ``--rounds 9`` for <= 10% (~5% centered) or
  ``--rounds 19`` for <= 5% (~2.5% centered).

``--plant-check`` replays HEAD against itself with and without a planted 1.5x
slowdown (minutes, the full replay dependencies). ``--self-test`` checks the
verdict and fixture perturbation in the standard library, in CI.
"""
from __future__ import annotations

import argparse
import contextlib
import copy
import io
import json
import math
import os
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "tests" / "replay"
MARK = "RELEASE_SPEED "
ARMS = ("old", "new", "null")
#: The counts of work a replay's solves are compared on.
WORK = ("evals", "dhw_steps")

_SOLVER_FLOAT_KEYS = (
    "buffer_tank_volume",
    "comfort_temp_day",
    "dhw_tank_volume",
    "house_heat_loss_coefficient",
    "house_thermal_mass",
    "comfort_temp_night",
    "dhw_daily_consumption",
    "dhw_setpoint",
    "comfort_weight",
    "price_weight",
    "heat_pump_cop_nominal",
    "heat_pump_max_power",
    "lower_floor_heat_loss",
    "lower_floor_thermal_mass",
    "upper_floor_heat_loss",
    "upper_floor_thermal_mass",
    "slab_heat_transfer",
    "slab_thermal_mass",
)
_DISCRETE_SUFFIXES = (
    "_hour", "_days", "_minutes", "_qos", "_phases",
    "_amperes", "_starts", "_interval", "_averaged",
)


def perturb_doc(doc: dict, round_index: int) -> tuple[dict, str, float]:
    """Return a copy of ``doc`` with one continuous parameter nudged in its
    last digits, a distinct change for each ``round_index``."""
    entry = doc["entry"]
    data = entry.get("data", {})
    options = entry.get("options", {})
    cfg = {**data, **options}
    keys = [
        k for k in _SOLVER_FLOAT_KEYS
        if isinstance(cfg.get(k), (int, float))
        and not isinstance(cfg.get(k), bool)
        and cfg[k] != 0
    ]
    if not keys:
        keys = [
            k for k in sorted(cfg)
            if type(cfg[k]) is float and cfg[k] != 0.0
            and not k.endswith(_DISCRETE_SUFFIXES)
        ]
    if not keys:
        keys = [
            k for k in sorted(cfg)
            if type(cfg[k]) is float and cfg[k] != 0.0
            and k != "optimization_interval"
        ]
    if not keys:
        raise ValueError("fixture has no nonzero continuous parameter to perturb")

    key = keys[(round_index // 2) % len(keys)]
    sign = 1.0 if round_index % 2 == 0 else -1.0
    step = 1 + (round_index // (2 * len(keys)))
    delta = sign * step * 1e-10
    factor = 1.0 + delta

    out = copy.deepcopy(doc)
    target = out["entry"]["options"] if key in options else out["entry"]["data"]
    target[key] = float(cfg[key]) * factor
    return out, key, delta


def perturb_fixture(src: Path, dst_dir: Path, round_index: int) -> tuple[Path, str, float]:
    """Write a per-round perturbed copy of ``src`` keeping its filename."""
    doc = json.loads(src.read_text())
    perturbed, key, delta = perturb_doc(doc, round_index)
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / src.name
    dst.write_text(json.dumps(perturbed))
    return dst, key, delta


def child(tree: Path, fixture: Path, plant: float) -> dict:
    """One replay of ``fixture`` by ``tree``'s harness, timing its solves."""
    os.chdir(tree)
    sys.path[:0] = [str(tree / p) for p in ("tests", "custom_components", "tests/hastub")]
    import stress  # first: it pins BLAS threads before numpy loads
    import tracemalloc

    import replay
    from heatpump_optimizer import optimizer as om
    from heatpump_optimizer.thermal_model import ThermalModel

    # The replay traces memory on alternate cycles; a traced solve is slower.
    tracemalloc.start = tracemalloc.stop = lambda *a, **k: None
    tracemalloc.get_traced_memory = lambda: (0, 0)

    solves: list[tuple[float, float]] = []  # (solve CPU ms, reference CPU ms)
    evals = [0]
    steps = [0]
    minimize, optimize = om._scoped_minimize, om.HeatPumpOptimizer.optimize
    dhw_step = ThermalModel.simulate_dhw_step

    def stepping(*a, **k):
        steps[0] += 1
        return dhw_step(*a, **k)

    def counting(*a, **k):
        res = minimize(*a, **k)
        evals[0] += int(getattr(res, "nfev", 0) or 0) + int(getattr(res, "njev", 0) or 0)
        return res

    def timed(*a, **k):
        before = stress.reference_solve()[1]
        began = time.process_time()
        out = optimize(*a, **k)
        took = time.process_time() - began
        if plant > 1.0:
            end = time.process_time() + took * (plant - 1.0)
            while time.process_time() < end:
                pass
            took *= plant
        solves.append((took * 1000.0, (before + stress.reference_solve()[1]) / 2.0))
        return out

    om._scoped_minimize = counting
    ThermalModel.simulate_dhw_step = stepping
    om.HeatPumpOptimizer.optimize = timed
    stress.reference_solve()  # scipy's first-call costs
    out = replay.run_fixture(fixture, None)
    if not solves:
        raise SystemExit(f"no solve was seen on {fixture.name}: nothing measured")
    if not (evals[0] or steps[0]):
        raise SystemExit(f"the solves of {fixture.name} did no counted work: nothing to compare")
    return {"solve_ms": sum(s for s, _ in solves),
            "ref_ms": statistics.median(r for _, r in solves),
            "evals": evals[0], "dhw_steps": steps[0], "solves": len(solves), "cycles": out["cycles"]}


def measure(tree: Path, fixture: Path, plant: float) -> dict:
    try:
        zone = json.loads(fixture.read_text()).get("time_zone") or "UTC"
    except (OSError, json.JSONDecodeError) as exc:
        print(f"cannot measure {fixture.name}: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
    env = {**os.environ, "HASTUB_TZ": zone}
    env.pop("PYTHONPATH", None)
    for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        env[var] = "1"
    proc = subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), "--one", str(tree),
         str(fixture), str(plant)], capture_output=True, text=True, env=env)
    line = next((ln for ln in proc.stdout.splitlines() if ln.startswith(MARK)), None)
    if line is None:
        print(f"cannot measure {fixture.name}: {proc.stderr.strip()[-800:]}", file=sys.stderr)
        raise SystemExit(2)
    return json.loads(line[len(MARK):])


def judge(rows: dict[str, list[dict]]) -> tuple[bool, dict[str, float]]:
    """Red only beyond the null: paired per round, on time over the reference and on each
    count of work: SciPy's evaluations and the hot-water planner's steps. A house without
    space heating is planned by that planner alone and makes no evaluation."""
    ratio = lambda a, b: (a["solve_ms"] / a["ref_ms"]) / (b["solve_ms"] / b["ref_ms"])
    time_new = statistics.median(map(ratio, rows["new"], rows["old"]))
    time_null = max(max(r, 1.0 / r) for r in map(ratio, rows["null"], rows["old"]))
    figures = {"time": time_new, "time_null": time_null}
    for key in WORK:
        def share(a, b, key=key):
            """``a``'s count over ``b``'s: 1 where neither did any, unbounded where only ``a`` did."""
            return a[key] / b[key] if b[key] else (math.inf if a[key] else 1.0)
        figures[key] = statistics.median(map(share, rows["new"], rows["old"]))
        figures[f"{key}_null"] = max(max(share(z, o), share(o, z)) for z, o in zip(rows["null"], rows["old"]))
    return any(figures[key] > figures[f"{key}_null"] for key in ("time", *WORK)), figures


def report(fixture: str, rows: dict[str, list[dict]]) -> bool:
    print(f"\n{fixture}: {rows['old'][0]['cycles']} cycles, {len(rows['old'])} rounds")
    for arm in ARMS:
        ms = [r["solve_ms"] for r in rows[arm]]
        ref = [r["ref_ms"] for r in rows[arm]]
        work = ", ".join(f"{key} " + "/".join(map(str, sorted({r[key] for r in rows[arm]}))) for key in WORK)
        print(f"  {arm:5s} solve CPU ms median {statistics.median(ms):9.1f} "
              f"[{min(ms):.1f}..{max(ms):.1f}]  ref ms median {statistics.median(ref):.2f} "
              f"[{min(ref):.2f}..{max(ref):.2f}]  {work} "
              f"in {rows[arm][0]['solves']} solves")
        print("        each (ms/ref): " + "  ".join(
            f"{r['solve_ms']:.0f}/{r['ref_ms']:.2f}" for r in rows[arm]))
    red, f = judge(rows)
    print(f"  new/old time over reference {f['time']:.3f} (null up to {f['time_null']:.3f}); "
          + "; ".join(f"{key} {f[key]:.4f} (null up to {f[f'{key}_null']:.4f})" for key in WORK) + " -> "
          f"{'RED' if red else 'green'}")
    return red


def compare(trees: dict[str, Path], fixtures: list[Path], rounds: int,
            plant: float) -> bool:
    red = False
    with tempfile.TemporaryDirectory() as null_tmp:
        for fixture in fixtures:
            rows: dict[str, list[dict]] = {a: [] for a in ARMS}
            for i in range(rounds):
                for arm in ARMS[i % 3:] + ARMS[:i % 3]:
                    note = ""
                    target = fixture
                    if arm == "null":
                        target, key, delta = perturb_fixture(
                            fixture, Path(null_tmp) / f"r{i}", i)
                        note = f" [{key}{delta:+.0e}]"
                    rows[arm].append(measure(
                        trees["new" if arm == "new" else "old"],
                        target, plant if arm == "new" else 1.0))
                    print(f"  {fixture.name} round {i + 1} {arm}{note}: "
                          f"{rows[arm][-1]['solve_ms']:.0f} ms, "
                          f"evals {rows[arm][-1]['evals']}",
                          file=sys.stderr, flush=True)
            red |= report(fixture.name, rows)
    return red


def checkout(refs: dict[str, str], into: Path) -> dict[str, Path]:
    trees = {}
    for name, ref in refs.items():
        trees[name] = into / name
        proc = subprocess.run(["git", "-C", str(ROOT), "worktree", "add", "-q",
                               "--detach", str(trees[name]), ref],
                              capture_output=True, text=True)
        if proc.returncode:
            print(f"cannot check out {ref}: {proc.stderr.strip()}", file=sys.stderr)
            raise SystemExit(2)
    return trees


def run(old: str, new: str, fixtures: list[Path], rounds: int, plant: float) -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        try:
            trees = checkout({"old": old, "new": new}, Path(tmp))
            return compare(trees, fixtures, rounds, plant)
        finally:
            for name in ("old", "new"):
                subprocess.run(["git", "-C", str(ROOT), "worktree", "remove", "--force",
                                str(Path(tmp) / name)], capture_output=True)


def plant_check(rounds: int) -> int:
    """A planted 1.5x slowdown must redden; HEAD against HEAD must stay green."""
    fixtures = [FIXTURES / "synthetic-dhw-only.json"]
    planted = run("HEAD", "HEAD", fixtures, rounds, 1.5)
    null = run("HEAD", "HEAD", fixtures, rounds, 1.0)
    ok = planted and not null
    print(f"\nplant check: planted 1.5x {'RED' if planted else 'green'}, "
          f"null {'RED' if null else 'green'} -> {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def self_test() -> int:
    """Verdict and perturbation checks on synthetic rows and fixtures."""
    def mk(specs: list[tuple[float, float, int]], steps: int = 50) -> list[dict]:
        return [{"solve_ms": ms, "ref_ms": ref, "evals": ev, "dhw_steps": steps} for ms, ref, ev in specs]

    def rows(new: float, null: float, evals: int = 100) -> dict:
        return {
            "old": mk([(1000.0, 10.0, 100)] * 3),
            "new": mk([(new, 10.0, evals)] * 3),
            "null": mk([(null, 10.0, 100)] * 3),
        }

    cases: list[tuple[str, bool]] = [
        ("a planted 1.5x slowdown is red", judge(rows(1500.0, 1030.0))[0]),
        ("a slowdown inside the null is green", not judge(rows(1020.0, 970.0))[0]),
        ("more evaluations than the null moved are red",
         judge(rows(1000.0, 1000.0, evals=105))[0]),
        ("an evaluation rise inside the null (including a downward null drop) is green",
         not judge({
             "old": mk([(1000.0, 10.0, 100)] * 3),
             "new": mk([(1000.0, 10.0, 103)] * 3),
             "null": mk([(1000.0, 10.0, 101), (1000.0, 10.0, 94), (1000.0, 10.0, 102)]),
         })[0]),
        ("slower raw solve matched by slower reference is green",
         not judge({
             "old": mk([(1000.0, 10.0, 100)] * 3),
             "new": mk([(1500.0, 15.0, 100)] * 3),
             "null": mk([(1020.0, 10.0, 100)] * 3),
         })[0]),
        ("equal raw solve on faster reference is red",
         judge({
             "old": mk([(1000.0, 20.0, 100)] * 3),
             "new": mk([(1000.0, 10.0, 100)] * 3),
             "null": mk([(1020.0, 20.0, 100)] * 3),
         })[0]),
        ("time null takes the widest round, not the smallest",
         not judge({
             "old": mk([(1000.0, 10.0, 100)] * 3),
             "new": mk([(1050.0, 10.0, 100)] * 3),
             "null": mk([(1010.0, 10.0, 100), (1100.0, 10.0, 100), (1020.0, 10.0, 100)]),
         })[0]),
        ("one noisy slow round in new stays green via median",
         not judge({
             "old": mk([(1000.0, 10.0, 100)] * 3),
             "new": mk([(1000.0, 10.0, 100), (1010.0, 10.0, 100), (1500.0, 10.0, 100)]),
             "null": mk([(1050.0, 10.0, 100)] * 3),
         })[0]),
        ("one fast round in new does not hide two slow rounds via median",
         judge({
             "old": mk([(1000.0, 10.0, 100)] * 3),
             "new": mk([(1000.0, 10.0, 100), (1500.0, 10.0, 100), (1500.0, 10.0, 100)]),
             "null": mk([(1050.0, 10.0, 100)] * 3),
         })[0]),
        ("evals median ignores one outlier and catches two elevated rounds",
         not judge({
             "old": mk([(1000.0, 10.0, 100)] * 3),
             "new": mk([(1000.0, 10.0, 100), (1000.0, 10.0, 101), (1000.0, 10.0, 120)]),
             "null": mk([(1000.0, 10.0, 105)] * 3),
         })[0] and judge({
             "old": mk([(1000.0, 10.0, 100)] * 3),
             "new": mk([(1000.0, 10.0, 100), (1000.0, 10.0, 120), (1000.0, 10.0, 120)]),
             "null": mk([(1000.0, 10.0, 105)] * 3),
         })[0]),
    ]

    # A house without space heating: its solves make no evaluation, only planner steps.
    def tank(new: int, null: int = 50, evals: int = 0) -> bool:
        row = (1000.0, 10.0, 0)
        return judge({"old": mk([row] * 3), "new": mk([(1000.0, 10.0, evals)] * 3, new),
                      "null": mk([row] * 3, null)})[0]

    cases += [
        ("a house with no evaluation on any arm is judged, and green at equal steps", not tank(50)),
        ("more hot-water steps than the null moved are red, fewer or as many are not",
         tank(60, 55) and not tank(55, 60) and not tank(40, 55)),
        ("evaluations where the old release made none are red", tank(50, evals=1)),
    ]

    # Perturbation checks: distinct change per round, options override data, filename kept.
    doc_opts = {
        "entry": {
            "data": {"buffer_tank_volume": 750.0, "comfort_temp_day": 21.0},
            "options": {"buffer_tank_volume": 500.0, "comfort_temp_day": 19.5,
                        "optimization_interval": 15},
        }
    }
    seen_opts = []
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "install-away.json"
        src.write_text(json.dumps(doc_opts))
        for r in range(4):
            dst, key, delta = perturb_fixture(src, Path(td) / f"r{r}", r)
            got = json.loads(dst.read_text())
            seen_opts.append((key, delta, dst.name, got["entry"]["options"][key],
                              got["entry"]["data"]["buffer_tank_volume"],
                              got["entry"]["options"]["optimization_interval"]))
    opts_ok = (
        len({(k, d) for k, d, *_ in seen_opts}) == 4
        and all(name == "install-away.json" and opt_i == 15 and data_btv == 750.0
                and 0.0 < abs(d) <= 1e-9
                for _, d, name, _, data_btv, opt_i in seen_opts)
    )
    cases.append(("perturb_fixture makes a distinct last-digit option change per round", opts_ok))

    doc_data_only = {
        "entry": {
            "data": {"dhw_tank_volume": 180.0},
            "options": {"optimization_interval": 30},
        }
    }
    seen_data = [perturb_doc(doc_data_only, r) for r in range(3)]
    data_ok = (
        len({(k, f) for _, k, f in seen_data}) == 3
        and all(k == "dhw_tank_volume" and d["entry"]["options"]["optimization_interval"] == 30
                and d["entry"]["data"]["dhw_tank_volume"] != 180.0
                for d, k, _ in seen_data)
    )
    cases.append(("perturb_doc falls back to data float when options holds none", data_ok))

    with contextlib.redirect_stderr(io.StringIO()):
        missing_rc = main(["HEAD", "HEAD", "--fixture", "/nonexistent/missing_fixture.json"])
    cases.append(("missing fixture exits with rc 2 (could not measure), not 1 (RED)",
                  missing_rc == 2))

    for name, ok in cases:
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
    failed = sum(not ok for _, ok in cases)
    print(f"release_speed self-test: {len(cases) - failed} passed, {failed} failed")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("old", nargs="?")
    ap.add_argument("new", nargs="?")
    ap.add_argument("--fixture", action="append", type=Path)
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--plant", type=float, default=1.0)
    ap.add_argument("--plant-check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--one", nargs=3, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if args.one:
        tree, fixture, plant = args.one
        print(MARK + json.dumps(child(Path(tree), Path(fixture), float(plant))))
        return 0
    if args.self_test:
        return self_test()
    if args.rounds < 3:
        ap.error("--rounds is at least 3")
    try:
        if args.plant_check:
            return plant_check(args.rounds)
        if not (args.old and args.new):
            ap.error("two refs (OLD NEW), --plant-check or --self-test")
        fixtures = [f.resolve() for f in args.fixture or sorted(FIXTURES.glob("*.json"))]
        for fixture in fixtures:
            if not fixture.is_file():
                print(f"cannot measure {fixture.name}: no such fixture {fixture}",
                      file=sys.stderr)
                return 2
        return 1 if run(args.old, args.new, fixtures, args.rounds, args.plant) else 0
    except SystemExit:
        raise
    except Exception as exc:
        print(f"cannot measure: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
