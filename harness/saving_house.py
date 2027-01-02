"""The product's step (`heatpump_optimizer.saving_house`) as `month.py` and `independent.py` call it; kept is (gap, taught)."""
from heatpump_optimizer import saving_house as P

_NO_WOOD_TANK_C = P._NO_WOOD_C


def beside(real, kept):
    return P.beside(real, kept[0] if kept else {})


def settle(opt, kept, opening, closing, power, wx, dt, target, humidity=None, extra_kw=0.0, shared=True):
    gap, taught = kept or ({}, None)
    plan = dict(zip(("outdoor_temp", "wind_speed", "precipitation", "solar_radiation"), wx), electrical_power=power, humidity=humidity, external_heat_kw=extra_kw)
    now = P.step(opt, gap, opening, closing, plan, dt, target, fire=not shared, taught=taught)
    return (now.gap, now.taught), now.kw, now.stored_kwh

