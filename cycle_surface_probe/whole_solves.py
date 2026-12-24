"""cs1null.py: whole scheduled solves on 0, 1, 2, 3 and 6 zone groups and two old floors, digested field by field; run in each tree."""
import asyncio, hashlib, json, sys
from datetime import datetime, timezone
from dataclasses import replace
import numpy as np
from homeassistant.util import dt
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import coordinator as cm, zone_groups as zg
T0 = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc); N = 48


def groups(k):
    if k == 1:
        plain = cm.HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(entry_id="l", data={"tibber_token": "x"}))
        return [replace(zg.legacy_zone_groups(plain._thermal_params)[0], rooms=("climate.r0",), sensor_entity="sensor.g0")]
    own = [{}, {"comfort_day_c": 19.5, "comfort_night_c": 18.5, "comfort_min_c": 17.0, "comfort_max_c": 22.0},
           {"emitter_share": 0.0, "comfort_day_c": 14.0, "comfort_night_c": 14.0, "comfort_min_c": 5.0, "comfort_max_c": 20.0}]
    return [zg.ZoneGroupSpec(f"g{i}", f"G{i}", thermal_mass_kwh_per_k=8.0 / k, sensor_entity=f"sensor.g{i}", rooms=(f"climate.r{i}",),
                             **(own[i] if i < 3 and k > 2 else {})) for i in range(k)]


def solve(k, floors=False, lift=False, dhw=True):
    dt.freeze(T0)
    gs = groups(k) if k else []
    data = {"tibber_token": "x", "weather_entity": "weather.h", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
            "target_temperature": 21.0, "min_temperature": 19.0, "dhw_enabled": dhw, "room_lift_enabled": lift,
            "room_temperature_entities": [f"climate.r{i}" for i in range(max(k, 2))],
            **({"zone_groups": zg.serialize_zone_groups(gs)} if k else {}), **({"two_zone_mode": "on"} if floors else {})}
    c = cm.HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(entry_id=f"n{k}{floors}{lift}", data=data))
    c.hass.states._states.update({**{n: FakeState(v, unit="°C") for n, v in (("sensor.indoor", "20.6"), ("sensor.outdoor", "-3.0"),
                                     *((f"sensor.g{i}", str(20.6 - (0.5 * i if i != 2 else 6.0))) for i in range(6)))},
                                  **{f"climate.r{i}": FakeState("heat", attributes={"current_temperature": 20.6 - i, "temperature": 21.0}) for i in range(6)}})
    asyncio.run(c._update_current_state())
    i = np.arange(N)
    h = cm.ForecastArrays(1.0 + 0.6 * np.sin(i / 7.0), -3.0 + 2.0 * np.sin(i / 11.0), np.full(N, 2.0), np.zeros(N), np.zeros(N), np.ones(N, dtype=bool), np.zeros(N))
    rec = c._solve_record(T0, h)
    return rec.optimizer().optimize(inputs=rec.inputs) if callable(rec.optimizer) else rec.optimizer.optimize(inputs=rec.inputs)


def flat(r):
    skip = {"solve_time", "solve_seconds", "computed_at", "wall_s"}
    return {f: repr(getattr(r, f)) for f in r.__dataclass_fields__ if f not in skip}


out = {}
for name, args in {"none": (0,), "floors": (0, True), "k1": (1,), "k2": (2,), "k3": (3,), "k6": (6,), "k3 lift": (3, False, True),
                   **{f"{n} dry": (k, f, False, False) for n, k, f in (("none", 0, False), ("floors", 0, True), ("k1", 1, False), ("k2", 2, False), ("k3", 3, False), ("k6", 6, False))}}.items():
    out[name] = flat(r := solve(*args))
    print(name, hashlib.sha256(json.dumps(out[name], sort_keys=True).encode()).hexdigest()[:16], round(r.predicted_cost, 4), round(sum(r.power_schedule), 4), "dhw", round(sum(r.dhw_power_schedule or [0.0]), 4), flush=True)
for dhw in (True, False):
    a, b = solve(0, dhw=dhw), solve(1, dhw=dhw)
    gap = {f: round(float(np.max(np.abs(np.array(getattr(a, f)) - np.array(getattr(b, f))))), 4) for f in ("power_schedule", "dhw_power_schedule", "room_temp_trajectory", "slab_temp_trajectory")
           if getattr(a, f) and len(getattr(a, f)) == len(getattr(b, f) or ())}
    print("k1 against none, dhw", dhw, "cost", round(a.predicted_cost, 4), round(b.predicted_cost, 4), "energy", round(sum(a.power_schedule), 3), round(sum(b.power_schedule), 3), "objective", a.objective_value, b.objective_value, gap,
          "end slab", round(a.slab_temp_trajectory[-1], 3), round(b.slab_temp_trajectory[-1], 3))
json.dump(out, open(sys.argv[1], "w"))
