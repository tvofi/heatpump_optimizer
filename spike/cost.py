"""Event-loop cost of a read-only troubleshooting page, in reference units.

Run from the source tree root: python3 <note>/spike/cost.py
"""
import os
import sys

sys.dont_write_bytecode = True  # the source tree is read-only for this spike
HERE = os.path.dirname(os.path.abspath(__file__))
for part in ("custom_components", os.path.join("tests", "hastub"), "tests"):
    sys.path.insert(0, os.path.abspath(part))
sys.path.append(HERE)

import asyncio
import copy
import json
import statistics
import time
from collections import Counter, defaultdict

import stress  # first: it pins the BLAS threads before numpy loads
import golden
from rows import ROWS

from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as coordinator_module
from heatpump_optimizer import diagnostics

N = 200
F = 5


def build():
    """golden.capture_coordinator for coord_all_features, keeping the object, then a real solve."""
    cls = coordinator_module.HeatPumpOptimizerCoordinator
    seen, original = [], cls.__init__

    def keep(self, *a, **k):
        seen.append(self)
        original(self, *a, **k)

    cls.__init__ = keep
    try:
        golden.capture_coordinator(golden.coordinator_scenarios()["coord_all_features"])
    finally:
        cls.__init__ = original
    return seen[-1]


def solve(coord):
    async def run():
        await coord._update_current_state()
        reason = await coord.async_run_optimization()
        data = coord._build_data_dict()
        coord.data = await coordinator_module._with_sensor_advisor(coord, dict(data))
        return reason

    return asyncio.run(run())


def read(data, path):
    for part in path.split("."):
        data = data.get(part) if isinstance(data, dict) else None
    return data


def page(coord):
    out = []
    for _id, _symptoms, name, reads, fine, look, cannot, not_here in ROWS:
        values = {p[2:]: read(coord.data, p[2:]) for p in reads if p.startswith("D:")}
        mapping = {k.rsplit(".", 1)[-1]: v for k, v in values.items()}
        first = next(iter(values.values()), None)
        filled = defaultdict(lambda: first, mapping)
        out.append(" ".join([name] + [t.lstrip("=").format_map(filled) for t in (fine, look, cannot, not_here) if t]))
    return "\n".join(out)


def measure(label, fn, host_ms):
    try:
        fn()  # one uncounted warm-up
        samples = []
        for _ in range(N):
            start = time.perf_counter()
            fn()
            samples.append((time.perf_counter() - start) * 1000.0)
    except Exception as err:  # report, never hide
        print(f"{label}: FAILED {type(err).__name__}: {err}")
        return
    samples.sort()
    med, p95, top = statistics.median(samples), samples[int(0.95 * N) - 1], samples[-1]
    print(f"{label}: median={med:.4f} p95={p95:.4f} max={top:.4f} ms | "
          f"pi_ms median={med * F:.4f} p95={p95 * F:.4f} max={top * F:.4f} | "
          f"ref_units median={med / host_ms:.6f} p95={p95 / host_ms:.6f}")


def main():
    stress.reference_solve()  # first-call costs, discarded as stress.py's warm_up does
    refs = [stress.reference_solve() for _ in range(5)]
    host_ms = statistics.median(r[0] for r in refs)
    print(f"reference_solve: wall median of 5={host_ms:.2f} ms (min={min(r[0] for r in refs):.2f} "
          f"max={max(r[0] for r in refs):.2f}); cpu median={statistics.median(r[1] for r in refs):.2f} ms; "
          f"pi_ms={host_ms * F:.2f}")

    coord = build()
    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE
    dt_util.freeze(golden.START)
    try:
        try:
            reason = solve(coord)
        except Exception as err:
            reason = f"RAISED {type(err).__name__}: {err}"
        data = coord.data
        print(f"solve: async_run_optimization returned {reason!r}; optimization_status={data.get('optimization_status')!r}; "
              f"space slots={len((data.get('space_plan') or {}).get('slots') or [])} "
              f"dhw slots={len((data.get('dhw_plan') or {}).get('slots') or [])}; data keys={len(data)}")
        run_all(coord, host_ms)
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved


def run_all(coord, host_ms):
    paths = [p[2:] for row in ROWS for p in row[3] if p.startswith("D:")]
    text = page(coord)
    sources = [dict(coord.entry.data), dict(coord.entry.options)]
    print(f"rows={len(ROWS)} D: reads={len(paths)} non-None={sum(read(coord.data, p) is not None for p in paths)} "
          f"text chars={len(text)} searched private values={len(diagnostics._private_values(sources))}")

    measure("(a) rows: D reads + format_map", lambda: page(coord), host_ms)

    views = list(diagnostics._VIEWS) + [("diagnostics_state", lambda c: c.diagnostics_state())]
    working = []
    for key, view in views:
        try:
            result = view(coord)
        except Exception as err:
            print(f"(b) {key}: FAILED {type(err).__name__}: {err}")
            continue
        working.append(view)
        measure(f"(b) {key}{' [returns None]' if result is None else ''}", lambda: view(coord), host_ms)
    measure(f"(b) all {len(working)} views in one call", lambda: [v(coord) for v in working], host_ms)

    measure("(c) redacted(joined text)", lambda: diagnostics.redacted({"text": text}, sources), host_ms)

    size = len(json.dumps(coord.data, default=str))
    print(f"(d) coord.data json chars={size}")
    measure("(d) control: json.dumps(data) + deepcopy(data)",
            lambda: (json.dumps(coord.data, default=str), copy.deepcopy(coord.data)), host_ms)

    funcs = Counter(p[2:] for row in ROWS for p in row[3] if p.startswith("F:"))
    covered = {"pump_arbiter", "early_cutoff", "fault_hold", "frost_hold", "fault_log"}
    skipped = sorted(f for f in funcs
                     if not (f.endswith(".diagnostics_view") and f.split(".")[0] in covered)
                     and f != "coordinator.CoordinatorDiagnostics")
    print("F: names in rows.py not timed (not a coordinator-only view in diagnostics._VIEWS): " + ", ".join(skipped))


main()
