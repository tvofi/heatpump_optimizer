"""The thermostat's house carried from cycle to cycle (design R13-SAVING-HOUSE): the state and its one step."""
from dataclasses import replace
import math
import numpy as np
from .optimizer import _NO_WOOD_TANK_C
from .thermal_model import WeatherSeries

ROOMS = ("room_temperature", "slab_temperature", "upper_floor_temperature", "lower_floor_temperature",
         "upper_slab_temperature", "zone_temperatures", "zone_slab_temperatures", "buffer_tank_temperature")


def _plus(a, b, sign=1.0):
    if a is None or b is None:
        return None
    return tuple(x + sign * y for x, y in zip(a, b)) if isinstance(a, tuple) else a + sign * b


def beside(real, kept):
    """The thermostat's house: the real one plus the kept gap, no wood."""
    if kept is None:
        house = real
    else:
        house = replace(real, **{f: _plus(getattr(real, f), g) for f, g in kept.items() if g is not None})
    return house if real.wood_tank_temperature is None else replace(house, wood_tank_temperature=_NO_WOOD_TANK_C)


def settle(opt, kept, opening, closing, power, wx, dt, target, humidity=None, extra_kw=0.0, shared=True):
    """One settled interval: (kept', thermostat's room kW, change of the real house's heat beyond the thermostat's, kWh).

    wx: outdoor, wind, rain, sun of the interval. What the model did not foresee happened to both houses
    (``shared``; not while an unmetered fire heats the real one)."""
    n = max(1, math.ceil(dt / 0.25 - 1e-9))
    start = beside(opening, kept)
    series = WeatherSeries(**dict(zip(("outdoor_temps", "wind_speeds", "precipitation", "solar_radiation"), (np.full(n, float(v)) for v in wx))), **({} if humidity is None else {"humidity": np.full(n, humidity)}))
    targets = None if target is None else (
        [np.full(n, t) for t in target] if isinstance(target, tuple) else np.full(n, target))
    kw, end = opt._compute_baseline_power(series, start, dt / n, targets, start=start)
    want = opening
    for _ in range(n):
        want = opt.model.simulate_step(want, power, *wx, dt / n, humidity=humidity, external_heat_kw=extra_kw)
    against = want if shared else closing
    gap = {f: _plus(getattr(end, f), getattr(against, f), -1.0) for f in ROOMS}
    now = gap
    heat = lambda s: opt._stored_thermal_energy(replace(s, wood_tank_temperature=None))
    stored = heat(closing) - heat(opening) - (heat(beside(closing, now)) - heat(start))
    return now, float(np.mean(kw)), stored


def settle_cycle(*a):
    try:
        _settle_cycle(*a)
    except Exception:
        import traceback, sys; traceback.print_exc(file=sys.stderr); raise


def _settle_cycle(coord, pending, elapsed):
    """Prototype wiring: ``pending``'s two reference readings restated from the carried house."""
    diag, target = pending.get("diag"), pending.get("reference_target")
    if diag is None or target is None:
        return
    house = coord.__dict__.setdefault("_saving_house", {"kept": None, "at": None})
    if house["at"] is None or (pending["when"] - house["at"]).total_seconds() > 7200.0:
        house["kept"] = None
    ctx, plan = getattr(coord, "_ctx", coord), diag["planned"]
    from .optimizer import HeatPumpOptimizer
    opt = HeatPumpOptimizer(coord._thermal_model, ctx._opt_config)
    wood = pending.get("wood_heated") is True
    fuel = sum(float(v[0]) for v in (pending.get("fuel") or {}).values() if v and v[0] is not None)
    was = pending.get("baseline_kw"), pending.get("stored_kw_th")
    house["kept"], kw, stored = settle(
        opt, house["kept"], diag["state"], ctx._current_state, plan["electrical_power"],
        (plan["outdoor_temp"], plan["wind_speed"], 0.0, plan["solar_radiation"]), elapsed, target,
        humidity=plan["humidity"], extra_kw=fuel, shared=not wood)
    from datetime import timedelta
    house["at"] = pending["when"] + timedelta(hours=elapsed)
    pending["baseline_kw"] = kw + float(pending.get("reference_dhw_kw") or 0.0)
    pending["stored_kw_th"] = stored / elapsed
    house.setdefault("log", []).append((was, pending["baseline_kw"], pending["stored_kw_th"], house["kept"]))
