"""The test that fails first (tests/features_cycle.py): windows opened for ten minutes at 7 and 21 cool both houses alike; windows opened for warmth are the warmer house's own.
Run from a prototype's tree: PYTHONPATH=tests/hastub:tests:custom_components:<this folder> python3 test_airing.py
The house is the model itself, one zone and two, heated 2 K ahead in the cheap third and let down 1 K in the dear one, 12 January days, the first three not booked.
Red where the saving is off by more than 2 % of the bill, with windows opened for warmth 5 %, on two floors 15 % (the bound says so). Null: no window."""
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np
import kinds
from heatpump_optimizer import saving_house as SH
from heatpump_optimizer.thermal_model import ThermalState, WeatherSeries

ROOMS = ("room_temperature", "upper_floor_temperature", "lower_floor_temperature")


def month(two, window):
    opt, _c, _g = kinds.build({"two_zone": two, "dhw": False, "buffer_tank_volume": 0.0}, {})
    price = 1.1 + 0.6 * np.sin((np.arange(48) - 18) / 48 * 4 * np.pi); rank = np.argsort(np.argsort(price, kind="stable"), kind="stable")
    house, tot, cops = None, dict.fromkeys(("paid", "kwh", "twin", "shown", "dh", "stored"), 0.0), []
    s = t = ThermalState(room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0)
    heat, start, out = opt._stored_thermal_energy, datetime(2026, 1, 1, tzinfo=timezone.utc), -3.0
    weather = WeatherSeries(outdoor_temps=np.full(2, out), wind_speeds=np.full(2, 2.0), precipitation=np.zeros(2), solar_radiation=np.zeros(2))
    draw = lambda st, aim: float(np.mean(opt._compute_baseline_power(weather, st, 0.25, np.full(2, aim), start=st)[0]))

    def after(st, kw, q):
        for _ in range(2):
            st = opt.model.simulate_step(st, kw, out, 2.0, 0.0, 0.0, 0.25)
        def room(x):
            open_ = q in (14, 42) if window == "clock" else window == "warmth" and x > 22.0
            return x - (0.05 * (x - out) if open_ else 0.0)  # a twentieth of the air's warmth to outdoors: 1.2 K at 21 degrees
        return replace(st, **{n: room(getattr(st, n)) for n in ROOMS})
    for k in range(12 * 48):
        q = k % 48; kw = draw(s, 21.0 + (2.0 if rank[q] < 16 else -1.0 if rank[q] >= 32 else 0.0)); tkw = draw(t, 21.0); e, f = after(s, kw, q), after(t, tkw, q)
        plan = {"electrical_power": kw, "outdoor_temp": out, "wind_speed": 2.0, "precipitation": 0.0, "solar_radiation": 0.0, "external_heat_kw": 0.0, "humidity": None}
        done = SH.settled(house, opt, {"when": start + timedelta(minutes=30 * k), "diag": {"state": s, "rain": 0.0, "planned": plan}, "reference_target": 21.0, "reference_dhw_kw": 0.0}, e, 0.5, 2.0)
        house = done["reference_house"]
        if k >= 144:
            E = 0.5 * price[q]; cops.append(opt.model.compute_cop(out)); tot["paid"] += kw * E; tot["kwh"] += kw * 0.5; tot["twin"] += tkw * E; tot["shown"] += done["baseline_kw"] * E
            tot["dh"] += heat(e) - heat(s) - heat(f) + heat(t); tot["stored"] += done["stored_kw_th"] * 0.5
        s, t = e, f
    each = tot["paid"] / tot["kwh"] / np.mean(cops)
    return tot["paid"], tot["twin"] - tot["paid"] + tot["dh"] * each, tot["shown"] - tot["paid"] + tot["stored"] * each


if __name__ == "__main__":
    bad = 0
    for two in (False, True):
        for window in ("none", "clock", "warmth"):
            bill, true, shown = month(two, window); ok = abs(shown - true) <= (0.02 if window != "warmth" else 0.15 if two else 0.05) * bill; bad += not ok
            print(f"{'ok  ' if ok else 'FAIL'} {1 + two} zone, window by {window:6s}: bill {bill:6.1f} true {true:6.1f} shown {shown:6.1f} off {shown - true:+6.1f}")
    sys.exit(bool(bad))
