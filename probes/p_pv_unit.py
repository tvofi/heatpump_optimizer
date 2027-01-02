"""A solar forecast sensor whose rows are watts under an entity that says kilowatts: what does the plan buy, at a given tree?

Args: the tree. The house is p_table's with panels, no peak power set (the form's default) and no live solar meter. The same rows are read three ways:
labelled W (right), labelled kW (wrong) and not at all. A real 24 h solve of each; the price, the weather and the house are the same.
"""
import asyncio
import math
import os
import sys
from datetime import timedelta
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import p_solves as s  # noqa: E402

t, c = s.t, s.c
E = "sensor.pv_today"
DAYS = {"a winter day, 800 W at noon": (800.0, 9, 15), "a spring day, 3000 W at noon": (3000.0, 7, 18), "a summer day, 5000 W at noon": (5000.0, 5, 21)}


def rows(peak, first, last):
    start = t.NOW.replace(minute=0, second=0, microsecond=0)
    out = []
    for i in range(48):
        a = start + timedelta(hours=i)
        h = a.hour + 0.5
        w = peak * math.sin(math.pi * (h - first) / (last - first)) if first < h < last else 0.0
        out.append({"start": a.isoformat(), "end": (a + timedelta(hours=1)).isoformat(), "value": round(w, 1)})
    return out


def given(forecast, unit):
    s.storage._reset_store_disk()
    t.inp_reset()
    off = {c.CONF_PV_PRODUCTION_ENTITY}
    keep = {k: v for k, v in t.K.items() if k not in off}
    options = {**t.FEATURES, **{k: row[0] for k, row in keep.items()}, "pv_enabled": True}
    options |= {c.CONF_TWO_ZONE_MODE: "off", c.CONF_MIXING_VALVE_MODE: "none", "wood_furnace_enabled": False, c.CONF_HYBRID_SOURCE_ENABLED: False}
    if forecast is not None:
        options[c.CONF_PV_FORECAST_ENTITIES] = [E]
    entry = s.FakeEntry(data=dict(s.rig.BASE_DATA), options=options, entry_id="solve")
    states = {row[0]: s.FakeState(row[1], attributes=t.attrs(row[0], row[2]), last_updated=t.NOW - timedelta(minutes=1)) for row in keep.values()}
    for eid, temp in (("climate.r1", 21.0), ("climate.r2", 20.5)):
        states[eid] = s.FakeState("heat", attributes={"current_temperature": temp, "temperature": 21.0, "hvac_action": "idle"}, last_updated=t.NOW)
    if forecast is not None:
        states[E] = s.FakeState("1.0", attributes={"unit_of_measurement": unit, "forecast": forecast}, last_updated=t.NOW - timedelta(minutes=1))
    s.KEPT.clear()
    with mock.patch.object(s.rig, "BASE_STATES", {}):
        _hass, coord = s.rig.build_coord(entry, states)
    with mock.patch.object(s.cm, "_await_optimize", s.take):
        try:
            asyncio.run(coord._async_update_data())
        except Exception as err:  # noqa: BLE001 - the cycle is stopped where the solve would start
            if "it" not in s.KEPT:
                raise RuntimeError(f"no solve: {type(err).__name__} {str(err)[:200]}") from err
    named = [(p["input"], p["problem"]) for p in coord._input_health.details()]
    return s.KEPT["it"], named, dict(coord._pv_summary or {})


def solar(inputs):
    for f in vars(inputs) if hasattr(inputs, "__dict__") else inputs._fields:
        v = getattr(inputs, f)
        for g in ("pv_surplus", "pv_surplus_kw"):
            if hasattr(v, g):
                return getattr(v, g)
        if f.startswith("pv_surplus"):
            return v
    return None


def show(name, got):
    (opt, inputs), named, summary = got
    solved = t.optimize_in_process(s.copy.deepcopy(opt), s.copy.deepcopy(inputs))
    power = np.asarray(solved.power_schedule, dtype=float)
    pv = solar(inputs)
    pv = np.zeros(1) if pv is None else np.asarray(pv, dtype=float)
    keys = {k: summary.get(k) for k in ("forecast_status", "reason", "forecast_reason", "peak_kw", "forecast_production_kwh", "status") if k in summary}
    print(f"   {name}: surplus in the plan up to {pv.max():.1f} kW, {int((pv > 50).sum())} steps over 50 kW; planned {power.sum():.1f} kW-steps = {power.sum() * 0.25:.1f} kWh; "
          f"predicted cost {round(float(getattr(solved, 'total_cost', 0.0) or 0.0), 2)}, {[(k, round(float(getattr(solved, k)), 2)) for k in ('predicted_cost', 'optimized_cost', 'baseline_cost') if getattr(solved, k, None) is not None]}; "
          f"named {named}; {keys}", flush=True)


print("clock", t.NOW)
show("no forecast", given(None, None))
for day, shape in DAYS.items():
    print(day, flush=True)
    for name, unit in (("labelled W", "W"), ("labelled kW", "kW")):
        show(name, given(rows(*shape), unit))
