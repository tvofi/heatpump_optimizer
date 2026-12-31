#!/usr/bin/env python3
"""Compare the two solve paths of two trees, every result field by ``repr`` (R12-MOVE-M6-SOLVE-FRAME).

    python3 dev/audit/harnesses/r12_solve_frame_ab.py solve ROOT OUT.pkl K/N   # one shard, ROOT's own package
    python3 dev/audit/harnesses/r12_solve_frame_ab.py compare DIR_A DIR_B      # the shards of two trees

``solve`` runs every golden scenario, the installs the goldens leave out, and installs with a learned
approach, where the draw as shipped and the draw as received differ: only there does a path that bills
the wrong one of the two read different. ``compare`` prints one line per differing install and
    RESULT installs=<n> fields=<n> logs=<n> differing=<n>
"""
from __future__ import annotations

import dataclasses
import importlib
import logging
import os
import pickle
import sys
from pathlib import Path
from unittest import mock

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

SMART = {"mixing_valve_mode": "smart_write", "valve_write_configured": True, "buffer_tank_volume": 504.0}
COMBI = {**SMART, "dhw_enabled": True, "buffer_tank_volume": 272.0, "dhw_tank_volume": 272.0, "one_store": True,
         "dhw_effectiveness": 0.85, "combi_potable_volume_l": 40.0}


def installs(golden, optimizer) -> dict[str, dict]:
    """The goldens, and beside them the setups they leave out; ``solve`` reads the name's prefix."""
    groups = importlib.import_module(f"{optimizer.__name__.rsplit('.', 1)[0]}.zone_groups")

    def zoned(n: int) -> dict:
        rows = groups.serialize_zone_groups(tuple(
            groups.ZoneGroupSpec(f"g{i}", f"g{i}", thermal_mass_kwh_per_k=3.0, comfort_day_c=21.0 - i,
                                 comfort_night_c=20.0 - i, comfort_min_c=18.0 - i, emitter_kind="slab",
                                 slab_mass_kwh_per_k=4.0, slab_transfer_kw_per_k=0.4) for i in range(n)))
        config = optimizer.OptimizationConfig.from_mapping({"zone_groups": rows})
        over = {k: getattr(config, k) for k in ("zones", "zone_bands") if hasattr(config, k)}
        return {"config_overrides": {"zone_groups": rows}, "opt_overrides": over, "hours": 6}

    clamp = {"clamp_planned_levels": True}
    out = {f"golden_{k}": dict(v) for k, v in golden.SCENARIOS.items()}
    for two in (False, True):
        for dhw in (False, True):
            tag, spec = f"{'two' if two else 'one'}_{'dhw' if dhw else 'space'}", {"two_zone": two, "dhw": dhw, "hours": 24}
            out |= {f"source_{tag}": spec, f"fail_{tag}": spec, f"clamp_{tag}": {**spec, "opt_overrides": clamp},
                    f"duty_{tag}": {**spec, "opt_overrides": {
                        **clamp, "duty_switch_stop_probability": (0.6, 0.6), "cycling_cost": 0.5}},
                    f"approach_{tag}": spec}
        out |= {f"combi_{two}": {"two_zone": two, "dhw": True, "param_overrides": COMBI},
                f"combi_source_{two}": {"two_zone": two, "dhw": True, "param_overrides": COMBI},
                f"coldwin_{two}": {"two_zone": two, "dhw": True, "hours": 7, "state_overrides": {"dhw_temperature": 15.0}},
                f"fuel_{two}": {"two_zone": two, "dhw": two},
                f"combi_groups_{two}": {"dhw": True, "param_overrides": COMBI, **zoned(3 if two else 1)}}
    for n in (1, 3):
        for dhw in (False, True):
            out[f"groups{n}_{dhw}"] = {"dhw": dhw, **zoned(n)}
    for dhw in (False, True):
        out[f"approach_shoulder_{dhw}"] = {**golden.SCENARIOS["shoulder"], "dhw": dhw}
    return out


def inputs_for(name: str, inputs, optimizer, np):
    """``inputs`` with the loads no golden scenario can spell."""
    n, pkg = len(inputs.forecast.prices), optimizer.__name__.rsplit(".", 1)[0]
    if "source" in name or name.startswith("fuel"):
        second = importlib.import_module(f"{pkg}.valve_store").SecondSource(capacity_kw=np.full(n, 2.0), design_spread_k=5.0)
        beside = ({"source_cost": np.full(n, 0.9)} if "source" in name else {
            "source_cost": np.full(n, 0.02), "external_heat_kw": np.full(n, 1.0), "fuel_sek_per_kwh": {"wood": 0.4}})
        inputs = dataclasses.replace(inputs, forecast=dataclasses.replace(inputs.forecast, second_source=second, **beside))
    if name.startswith("coldwin"):
        inputs = dataclasses.replace(inputs, limits=dataclasses.replace(inputs.limits, dhw_blocked=True))
    if name.startswith("approach"):
        inputs = dataclasses.replace(inputs, approach=optimizer.runs.Approach(
            entry=np.full(8, 3.0), ramp=np.zeros(0), age_h=0.0, bin_h=0.25))
    return inputs


def solve(root: str, out: str, shard: str) -> int:
    k, n = map(int, shard.split("/"))
    out = str(Path(out).resolve())
    os.chdir(root)
    sys.path[:0] = [f"{Path.cwd()}/tests/hastub", f"{Path.cwd()}/tests", str(Path.cwd())]
    import numpy as np

    import golden
    optimizer = sys.modules[golden.HeatPumpOptimizer.__module__]
    assert Path(optimizer.__file__).resolve().is_relative_to(Path.cwd()), optimizer.__file__
    lines: list[str] = []

    class Keep(logging.Handler):
        def emit(self, record):
            text = record.getMessage()
            if "completed in" in text:
                lines.append(text.split("completed in")[0] + text.split("ms:", 1)[1])

    optimizer._LOGGER.addHandler(Keep())
    optimizer._LOGGER.setLevel(logging.INFO)
    optimizer._LOGGER.propagate = False
    solved, real, make = [], optimizer.HeatPumpOptimizer.optimize, golden.solve_inputs

    def optimize(self, **kw):
        solved.append(real(self, **kw))
        return solved[-1]

    def raises(*_a, **_k):
        raise RuntimeError("planted solver failure")

    got = {}
    optimizer.HeatPumpOptimizer.optimize = optimize
    for i, (name, spec) in enumerate(installs(golden, optimizer).items()):
        if i % n != k:
            continue
        solved.clear(), lines.clear()
        solver = raises if name.startswith("fail") else optimizer._multi_start_minimize
        with mock.patch.object(golden, "solve_inputs", lambda **kw: inputs_for(name, make(**kw), optimizer, np)), \
                mock.patch.object(optimizer, "_multi_start_minimize", solver), \
                mock.patch.object(golden, "assert_invariants", lambda *_a, **_k: None):
            golden.capture(name, dict(spec))
        assert solved and lines, name
        got[name] = ([{f.name: repr(getattr(r, f.name)) for f in dataclasses.fields(r) if f.name != "solve_time_ms"}
                      for r in solved], list(lines))
    Path(out).write_bytes(pickle.dumps(got))
    return 0


def compare(a_dir: str, b_dir: str) -> int:
    a, b = ({k: v for p in sorted(Path(d).glob("*.pkl")) for k, v in pickle.loads(p.read_bytes()).items()} for d in (a_dir, b_dir))
    if not a or a.keys() != b.keys():
        raise SystemExit(f"REFUSE: the two sides solved different installs: {sorted(a.keys() ^ b.keys())}")
    fields = differing = 0
    for name in a:
        for x, y in zip(a[name][0], b[name][0], strict=True):
            fields += len(x)
            off = sorted(f for f in x.keys() | y.keys() if x.get(f) != y.get(f))
            if off:
                differing += 1
                print(f"DIFF {name} {off}")
        if a[name][1] != b[name][1]:
            differing += 1
            print(f"LOG {name} {a[name][1]} {b[name][1]}")
    print(f"RESULT installs={len(a)} fields={fields} logs={sum(len(v[1]) for v in a.values())} differing={differing}")
    return int(differing > 0)


if __name__ == "__main__":
    sys.exit(solve(*sys.argv[2:]) if sys.argv[1] == "solve" else compare(*sys.argv[2:]))
