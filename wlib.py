"""Shared parts of the what-if study: nine houses, one job per setting, one row per plan.

Every job is built by the integration's own coordinator from stored settings (tests/plants.py's
rig), so a setting reaches the solver only the way a user's setting does. REPO names the tree.
"""
import asyncio, copy, logging, os, pickle, sys, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
REPO = os.environ["REPO"]
sys.path[:0] = [f"{REPO}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)
from datetime import datetime, timedelta, timezone
import numpy as np
from homeassistant.util import dt as dt_util
from harness import FakeState
from heatpump_optimizer import comfort_band, coordinator as cm
from heatpump_optimizer.optimizer import optimize_in_process
from plants import _r9f13_make as make
from profiles import house, prices, weather
from heatpump_optimizer.presets import derive
import stress_presets_shim as shim

DAY = datetime(2026, 1, 15, tzinfo=timezone.utc)
VALVE = {"buffer_tank_volume": 750.0, "buffer_max_temperature": 65.0, "mixing_valve_mode": "smart_write",
         "mixing_valve_write_entity": "number.valve", "buffer_tank_temp_entity": "sensor.buffer"}
WOOD = {"wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0}
METER = {"power_consumption_entity": "sensor.hp_power"}


def _h(two, dhw, price, wx, building=None, **extra):
    cfg = house(two_zone=two, dhw=dhw)
    cfg["min_temperature"] = 19.0          # the integration's default, not the fixture's 17
    if building:
        cfg.update(shim.building(building, two))
    if dhw:
        cfg["dhw_temp_entity"] = "sensor.dhw"
    else:
        cfg = {k: v for k, v in cfg.items() if not k.startswith("dhw_")} | {"dhw_enabled": False}
    return dict(cfg={**cfg, **extra}, price=price, wx=wx)


HOUSES = {
    "A 1z heat only, mild": _h(False, False, "winter_typical", "winter_mild"),
    "B 1z+water slab, cold": _h(False, True, "winter_typical", "winter_cold", "typical_slab"),
    "C 1z+water light, cold dear": _h(False, True, "winter_extreme", "winter_cold", "light_new"),
    "D 2z+water, cold": _h(True, True, "winter_typical", "winter_cold"),
    "E 2z+water+buffer, cold dear": _h(True, True, "winter_extreme", "winter_cold", **VALVE),
    # F's wood probe is ignored: the integration models a wood tank only with two zones (house I)
    "F 1z+water+buffer+wood, cold": _h(False, True, "winter_typical", "winter_cold", **VALVE, **WOOD),
    "G 2z heat only, spring": _h(True, False, "shoulder", "shoulder"),
    "H 1z+water, flat price": _h(False, True, "flat", "winter_cold"),
    "I 2z+water+buffer+wood, cold": _h(True, True, "winter_typical", "winter_cold", **VALVE, **WOOD, topology_layout="two_tank_4way"),
}


class Got(BaseException):
    pass


def series(coord, spec, hours_known=48):
    p = prices(spec["price"], datetime(2026, 1, 15))[::4]
    t, w, r, s = (np.asarray(a, float)[::4] for a in weather(spec["wx"], datetime(2026, 1, 15)))
    coord._prices = [{"total": float(p[h % 24]), "starts_at": (DAY + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
                     for h in range(hours_known)]
    coord._weather_forecast = [{"datetime": (DAY + timedelta(hours=h)).isoformat(), "temperature": float(t[h % 24]),
                                "wind_speed": float(w[h % 24]), "precipitation": float(r[h % 24]), "humidity": 85.0,
                                "solar_irradiance": float(s[h % 24])} for h in range(60)]


_n = 0


def coordinator(name, changes=None, at=6, hours_known=48, states=None):
    global _n
    _n += 1
    spec = HOUSES[name]
    dt_util.freeze(DAY + timedelta(hours=at))
    cfg = {**spec["cfg"], **(changes or {})}
    hass, entry, coord = make(f"w{_n}", cfg)
    for eid, val in {"sensor.indoor": "21.0", "sensor.dhw": "48.0", "sensor.buffer": "38.0", "sensor.wood_top": "55.0",
                     "number.valve": "21.0", "sensor.outdoor": "-3.0", **(states or {})}.items():
        hass.states.set(eid, FakeState(val))
    series(coord, spec, hours_known)
    if "sensor.outdoor" not in (states or {}):
        hass.states.set("sensor.outdoor", FakeState(str(round(coord._weather_forecast[int(at)]["temperature"], 1))))
    return coord


def job(name, changes=None, **kw):
    """(optimizer, inputs) exactly as the coordinator hands them to the solver."""
    coord, box = coordinator(name, changes, **kw), []

    async def grab(_hass, optimizer, inputs, *a, **k):
        box.append(pickle.dumps((optimizer, inputs)))
        raise RuntimeError("grabbed")

    real, cm._await_optimize = cm._await_optimize, grab
    async def go():
        await coord._update_current_state()
        await coord.async_run_optimization()

    try:
        asyncio.run(go())
    except RuntimeError:
        pass
    finally:
        cm._await_optimize = real
    if not box:
        raise LookupError("no solve was asked for")
    return pickle.loads(box[0])


def refused(name, changes):
    """The rule a save of ``changes`` would break, or None: the integration's own cross-field rules."""
    stored = HOUSES[name]["cfg"]
    v = comfort_band.violations(changes, stored)
    if v:
        return v[0].code
    if any(k in changes for k in ("dhw_min_temperature", "dhw_setpoint")):
        want, _s, top = comfort_band.dhw_deadband(changes, stored)
        if want > top:
            return "dhw_deadband"
    return None


# pickle here only copies objects this process made itself, as the integration does for its worker
def solve(j, prev=None, budget=None):
    from dataclasses import replace
    o, i = pickle.loads(pickle.dumps(j))
    if prev is not None:
        o._prev_shipped_plan = np.asarray(prev, float).copy()
    if budget is not None:
        i = replace(i, limits=replace(i.limits, work_budget=float(budget)))
    c = time.process_time()
    r = optimize_in_process(o, i)
    return r, time.process_time() - c


def facts(r, dt=0.25):
    sp, dw = np.asarray(r.power_schedule, float), np.asarray(r.dhw_power_schedule or [0.0] * len(r.power_schedule), float)
    rooms = [x for x in (r.upper_temp_trajectory, r.lower_temp_trajectory) if len(x)] or [r.room_temp_trajectory]
    low, high = min(min(x) for x in rooms), max(max(x) for x in rooms)
    t = list(r.dhw_temp_trajectory or [])
    return dict(cost=float(r.predicted_cost), settled=float(r.predicted_cost + r.deferred_energy_cost), obj=float(r.objective_value),
                kwh=float((sp + dw).sum() * dt), skwh=float(sp.sum() * dt), wkwh=float(dw.sum() * dt),
                hours=float(((sp + dw) > 0.05).sum() * dt), starts=r.compressor_starts, low=float(low), high=float(high),
                mean=float(np.mean(r.room_temp_trajectory)), tank_lo=min(t) if t else None, tank_hi=max(t) if t else None, tank2=t[2] if t else None,
                space=[round(float(x), 4) for x in sp], water=[round(float(x), 4) for x in dw],
                room=[round(float(x), 3) for x in r.room_temp_trajectory], work=float(r.work_spent), status=r.status,
                breach=float(r.dhw_breach_cost))


def moved(a, b, dt=0.25):
    """kWh that sit in another hour: half the hourly differences left after the change in the total."""
    d = [np.asarray(x["space"]) + np.asarray(x["water"]) for x in (a, b)]
    h = (d[1] - d[0]).reshape(-1, 4).sum(axis=1) * dt
    return float((np.abs(h).sum() - abs(h.sum())) / 2), float(np.abs(h).sum())
