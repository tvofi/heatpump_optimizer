"""Second reviewer: one real solve per drawn weather, the plan then run in the true weather for 24 h without a new plan (harsher than a house, which replans).
python3 rooms.py live|none <draws> > out.json, from a checkout root. One and two zones, hot water on in all. Same seeds on both trees. Ages 3, 9, 15 and 21 h: the forecast's last row falls on four hours evenly round the day (rooms.py's 1, 6, 12, 24 do not).
low = lowest room in the true weather; under = degree hours below the plan's own lower limit; kw = mean space power."""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import row1 as r1, numpy as np
from heatpump_optimizer import const as C, coordinator as cm, thermal_model as tm
H, so = r1.H, r1.so; thermo, draws = sys.argv[1], int(sys.argv[2])
SITE = {"usual": (4.0, 3.5, 4.5, 72.0), "cold front, stays": (4.0, 3.5, 3.0, 72.0), "mild hours, over": (4.0, 3.5, 3.0, 72.0)}
now = so.NOW; out = {}
for zones in (1, 2):
    for site, (wm, amp, sd, tau) in SITE.items():
        cell = []
        for d in range(draws):
            rng = np.random.default_rng(int(os.environ.get('SEED', 500)) + d); age = int((3, 9, 15, 21)[d % 4]); first = now.replace(minute=0) - (47 + age) * H
            t, w, r = r1.weather(rng, 48 + age + 26, wm, amp, sd, tau, first.astimezone(now.tzinfo).hour); t = t + 2.0
            if site == "cold front, stays": t[42:] -= 8
            if site == "mild hours, over": t[42:48] += 8
            cfg = {C.CONF_TIBBER_TOKEN: "t", C.CONF_WEATHER_ENTITY: "weather.home", C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_DHW_TEMP_ENTITY: "sensor.dhw", C.CONF_TWO_ZONE_MODE: "on" if zones == 2 else "off", **({C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"} if thermo == "live" else {})}
            hass, coord, _ = so.make_hass_and_coord(cfg)
            coord._weather_forecast = r1.rows(first, list(zip(t[:48], w[:48], r[:48]))); coord._solar_radiation_forecast = []
            day = now.replace(hour=0, minute=0); coord._prices = [{"starts_at": (day + h * H).isoformat(), "total": 1.0 + 0.5 * (h % 24 in (7, 8, 17, 18, 19))} for h in range(48)]
            r1.cycle(hass, coord, first + 47 * H, t[47], thermo); r1.cycle(hass, coord, now, t[47 + age], thermo)
            coord._weather_fetch_failed("down"); asyncio.run(coord.async_run_optimization()); res = coord._optimization_result
            p = np.array(res.power_schedule, float); start = cm.plan_step_start(now)
            at = [min(len(t) - 1, int((start + i * H / 4 - first).total_seconds() // 3600)) for i in range(len(p))]
            tr = coord._thermal_model.simulate_trajectory(coord._current_state, p, tm.WeatherSeries(outdoor_temps=t[at], wind_speeds=w[at], precipitation=r[at]))
            room = np.array(tr["room"] if isinstance(tr, dict) else tr[0], float)[:97]
            lim = np.array([coord._opt_config.get_temp_bounds((start + i * H / 4).hour + (start + i * H / 4).minute / 60, when=start + i * H / 4)[0] for i in range(97)], float)[:len(room)]
            cell.append({"age": age, "low": float(room.min()), "under": float(np.maximum(0, lim - room).sum() / 4), "kw": float(p[:96].mean()), "limit": [float(lim.min()), float(lim.max())]})
        out[f"{zones} zone | {thermo} | {site}"] = cell
print(json.dumps(out))
