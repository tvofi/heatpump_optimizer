"""Companion to the reviewer's row1.py (same folder; its build/cycle/series/rows are used). From a checkout root:
python3 more.py plans|null > out.json. plans: one and two zones, with hot water, with and without a thermometer, calm, 4 and 8 m/s, steady
weather and a day with a swing and sun; one real solve each, the room then simulated with that plan in the weather going on as it was.
null: the same set-ups on a forecast that has not ended: a hash of every plan input and every series of the plan."""
import asyncio, hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import row1 as r1
import numpy as np
from datetime import datetime
from heatpump_optimizer import const as C, coordinator as cm, thermal_model as tm
H, so = r1.H, r1.so

def shape(kind, wind):
    if kind == "steady": return lambda h: (4.0, wind, 0.0, 0.0)
    return lambda h: (4.0 + 5.0 * float(np.cos(2 * np.pi * (h - 15) / 24)), wind, 0.0, 400.0 * max(0.0, float(np.sin(np.pi * (h - 8) / 8))) if 8 <= h <= 16 else 0.0)

def one(zones, thermo, kind, wind, end_h):
    f = shape(kind, wind); now = so.NOW
    cfg = {C.CONF_TIBBER_TOKEN: "t", C.CONF_WEATHER_ENTITY: "weather.home", C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
           C.CONF_TWO_ZONE_MODE: "on" if zones == 2 else "off", **({C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"} if thermo == "live" else {})}
    hass, coord, _ = so.make_hass_and_coord(cfg)
    first = now.replace(minute=0) - (48 + end_h) * H
    hour = lambda at: at.astimezone(now.tzinfo).hour
    fc = r1.rows(first, [f(hour(first + i * H))[:3] for i in range(48)])
    for i, row in enumerate(fc): row["solar_irradiance"] = f(hour(first + i * H))[3]
    coord._weather_forecast = fc; coord._solar_radiation_forecast = []
    day = now.replace(hour=0, minute=0)
    coord._prices = [{"starts_at": (day + h * H).isoformat(), "total": 1.0 + 0.5 * (h % 24 in (7, 8, 17, 18, 19))} for h in range(48)]
    if end_h > 0: r1.cycle(hass, coord, first + 47 * H, f(hour(first + 47 * H))[0], thermo)
    r1.cycle(hass, coord, now, f(hour(now))[0], thermo)
    coord._weather_fetch_failed("down"); arrays = coord._forecast_arrays(now)
    asyncio.run(coord.async_run_optimization()); res = coord._optimization_result
    p = np.array(res.power_schedule, float); n = len(p)
    start = cm.plan_step_start(now); at = [f(hour(start + i * H / 4)) for i in range(n)]
    true = tm.WeatherSeries(outdoor_temps=np.array([a[0] for a in at]), wind_speeds=np.array([a[1] for a in at]), solar_radiation=np.array([a[3] for a in at]))
    tr = coord._thermal_model.simulate_trajectory(coord._current_state, p, true)
    series = tr if isinstance(tr, dict) else {str(i): x for i, x in enumerate(tr)}
    rooms = {k: round(float(np.min(v)), 2) for k, v in series.items() if k in ("room", "0", "upper", "lower", "upper_floor", "lower_floor")}
    dhw = {k: round(float(np.sum(np.array(v, float))) / 4, 2) for k, v in vars(res).items() if "dhw" in k and "power" in k and isinstance(v, (list, np.ndarray)) and len(v) == n}
    blob = {k: np.array(v, float).tobytes().hex() for k, v in list((arrays._asdict() if hasattr(arrays, '_asdict') else {k: getattr(arrays, k) for k in arrays.__slots__} if hasattr(arrays, '__slots__') else vars(arrays)).items()) + list(vars(res).items())
            if isinstance(v, (list, np.ndarray)) and len(v) and isinstance(np.array(v).flat[0], (float, np.floating))}
    return {"space_kw": round(float(p.mean()), 3), "min_planned": round(float(min(res.room_temp_trajectory)), 2), "min_in_true_weather": rooms, "dhw_kwh": dhw, "two_zones": bool(coord._thermal_params.two_zone_enabled),
            "series": len(blob), "hash": hashlib.sha256(json.dumps(blob, sort_keys=True).encode()).hexdigest()[:16]}

if __name__ == "__main__":
    end = 13 if sys.argv[1] == "plans" else -24
    out = {}
    for z in (1, 2):
        for t in ("none", "live"):
            for k, ws in (("steady", (0.0, 4.0, 8.0)), ("swing and sun", (4.0,))):
                for w in ws: out[f"{z} zone | {t} | {k} | {w:g} m/s"] = one(z, t, k, w, end)
    if sys.argv[1] == "null":
        for v in ((1, "live", "steady", 4.0, 0), (1, "live", "steady", 4.0, -1)): out[f"ends {-v[4]} h after now's hour begins"] = one(*v)
    print(json.dumps(out, indent=0))
