"""M4 alias scan: does the SolveRecord handed to the executor share any
mutable object with the coordinator's own attribute graph?

Run: cd <tree> && PYTHONPATH=tests/hastub python3 <this file> [scenario]
Prints RESULT shared_mutable=<n> and one SHARED line per aliased object.
"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
import dataclasses, types
import numpy as np
from datetime import timedelta
import golden
from harness import FakeEntry, FakeHass
from homeassistant.util import dt as dt_util
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, plan_step_start

IMMUTABLE = (int, float, complex, str, bytes, bool, type(None), frozenset, range,
             types.FunctionType, types.BuiltinFunctionType, type, types.ModuleType)

def walk(root, label, limit=200000, skip_ids=()):
    seen = {}
    stack = [(root, label)]
    while stack and len(seen) < limit:
        obj, path = stack.pop()
        oid = id(obj)
        if oid in seen or oid in skip_ids:
            continue
        if isinstance(obj, IMMUTABLE) or isinstance(obj, (np.generic,)):
            continue
        seen[oid] = (obj, path)
        if isinstance(obj, np.ndarray):
            if obj.base is not None:
                stack.append((obj.base, path + ".base"))
            continue
        if isinstance(obj, dict):
            for k, v in list(obj.items()):
                stack.append((v, f"{path}[{k!r}]"))
        elif isinstance(obj, (list, tuple, set, frozenset)):
            for i, v in enumerate(list(obj)):
                stack.append((v, f"{path}[{i}]"))
        elif hasattr(obj, "__dict__") or hasattr(type(obj), "__slots__"):
            d = getattr(obj, "__dict__", {}) or {}
            for k, v in list(d.items()):
                stack.append((v, f"{path}.{k}"))
            for cls in type(obj).__mro__:
                for s in getattr(cls, "__slots__", ()) or ():
                    if isinstance(s, str) and hasattr(obj, s):
                        try:
                            stack.append((getattr(obj, s), f"{path}.{s}"))
                        except Exception:
                            pass
    return seen

def mutable(obj):
    if isinstance(obj, np.ndarray):
        return obj.flags.writeable
    if isinstance(obj, tuple):
        return False
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return not type(obj).__dataclass_params__.frozen
    return isinstance(obj, (list, dict, set, bytearray)) or hasattr(obj, "__dict__")

def max_cfg():
    import re
    base = dict(golden.coordinator_scenarios()["coord_all_features"])
    src = open("custom_components/heatpump_optimizer/const.py").read()
    for key in re.findall(r'^CONF_\w*ENABLED: Final = "(\w+)"', src, re.M):
        base[key] = True
    base.update(dhw_tank_volume=200.0, dhw_windows="06:00-08:30, 17:00-22:00",
                indoor_humidity_entity="sensor.rh", house_power_entity="sensor.house")
    return base

def build(name):
    cfg = dict(max_cfg() if name == "max" else golden.coordinator_scenarios()[name])
    cfg.update(fuse_guard_enabled=True, main_fuse_amps=16)
    hass = FakeHass()
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    S = golden.START
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
                      "starts_at": (S + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
    coord._weather_forecast = [{"datetime": (S + timedelta(hours=h)).isoformat(),
                                "temperature": -5.0 + 3.0 * (h % 24) / 24.0, "wind_speed": 3.0,
                                "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    coord._solar_radiation_forecast = [max(0.0, 200.0 * (1 - abs(12 - (h % 24)) / 12.0)) for h in range(48)]
    if name == "max":
        from harness import FakeState
        hass.states.set("sensor.rh", FakeState("70", last_updated=dt_util.utcnow()))
        coord._measured_house_power = 3.0
        coord._measured_power = 1.0
        for k in range(-6, 4):
            coord._capacity_envelope[k] = [2.0, 500.0]
        from heatpump_optimizer import manual_plan
        now = dt_util.now()
        coord._manual_override = manual_plan.build_override(
            dhw_slots=[{"start": (now + timedelta(hours=1)).isoformat(), "end": (now + timedelta(hours=2)).isoformat(), "level": 1.0}],
            space_slots=[{"start": (now + timedelta(hours=1)).isoformat(), "end": (now + timedelta(hours=3)).isoformat(), "level": 1.5}],
            expires_at=now + timedelta(hours=6), now=now) if MANUAL else None
        coord._mode = "economy"
        from heatpump_optimizer import duty_switch
        duty_switch.record_for(coord)
    return hass, coord

MANUAL = True

def main():
    names = sys.argv[1:] or [*golden.coordinator_scenarios(), "max"]
    total = 0
    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE
    dt_util.freeze(golden.START)
    try:
        for name in names:
            hass, coord = build(name)
            now = dt_util.now()
            horizon = coord._forecast_arrays(now)
            record = coord._solve_record(plan_step_start(now), horizon)
            opt = record.optimizer()
            lim = record.inputs.limits; fc = record.inputs.forecast
            live = [f.name for f in dataclasses.fields(lim) if getattr(lim, f.name) is not None and getattr(lim, f.name) is not False]
            live += ["fc." + f.name for f in dataclasses.fields(fc) if getattr(fc, f.name) is not None]
            print(f"LIVE {name} " + ",".join(live) + f" approach={record.inputs.approach is not None} peak_guard={record.inputs.state.peak_guard_active}")
            # the executor receives (optimize_in_process, optimizer, inputs)
            rec = walk((opt, record.inputs), "job")
            # the coordinator's attribute graph, plus every package module's
            # globals (per-coordinator registries such as duty_switch._RECORDS
            # and rooms._LIFTS live there), minus classes/functions.
            roots = {"coord": coord}
            for mname, mod in list(sys.modules.items()):
                if mname.startswith("heatpump_optimizer") and mod is not None:
                    for k, v in vars(mod).items():
                        if not k.startswith("__") and not isinstance(v, IMMUTABLE):
                            roots[f"{mname}.{k}"] = v
            co = walk(roots, "G", skip_ids={id(hass)})
            # also anything reachable via hass.data (module-level state) is shared too
            hits = [(rec[i][1], co[i][1], type(rec[i][0]).__name__) for i in rec
                    if i in co and mutable(rec[i][0])]
            # the horizon is built on the loop per solve and not kept: count separately
            for rp, cp, t in sorted(hits):
                print(f"SHARED {name} {t} job:{rp} == {cp}")
            print(f"RESULT shared_mutable_{name}={len(hits)}")
            total += len(hits)
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved
    print(f"RESULT shared_mutable={total}")

main()
