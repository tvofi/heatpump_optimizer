"""Row 1, reviewer's own harness. Run from a checkout root: python3 row1.py cases|skill|solve > out.json
cases: what the plan's weather is for each kind of forecast and thermometer. skill: the error of the planned heat demand
against a made-up true weather, over many expiry ages and hours of day. solve: one real solve per set-up."""
import asyncio, json, logging, os, sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from zoneinfo import ZoneInfo
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests/hastub", "tests", "custom_components")]
logging.disable(logging.CRITICAL)
import numpy as np
import setup_outcomes as so
from heatpump_optimizer import const as C, coordinator as cm, thermal_model as tm
from homeassistant.util import dt as dt_util
H = timedelta(hours=1); U = {"unit_of_measurement": "°C"}; N = 96

def build(thermo):
    cfg = {C.CONF_TIBBER_TOKEN: "t", C.CONF_WEATHER_ENTITY: "weather.home", C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_DHW_TEMP_ENTITY: "sensor.dhw"}
    if thermo != "none":
        cfg[C.CONF_OUTDOOR_TEMP_ENTITY] = "sensor.outdoor"
    hass, coord, _ = so.make_hass_and_coord(cfg)
    return hass, coord

def put(hass, ent, value, at):
    hass.states.set(ent, NS(entity_id=ent, state=str(value), attributes=dict(U), last_updated=at, last_reported=at, last_changed=at, context=None))

def cycle(hass, coord, now, out, thermo, dead_at=None):
    dt_util.freeze(now)
    put(hass, "sensor.indoor", 21.0, now); put(hass, "sensor.dhw", 50.0, now)
    if thermo == "live": put(hass, "sensor.outdoor", out, now)
    if thermo == "old": put(hass, "sensor.outdoor", out, dead_at or now - 30 * H)
    if thermo == "gone": put(hass, "sensor.outdoor", "unavailable", now)
    asyncio.run(coord._update_current_state())

def grid(now):
    mid = now.replace(hour=0, minute=0, second=0, microsecond=0)
    return mid, int((now.astimezone(timezone.utc) - mid.astimezone(timezone.utc)).total_seconds() // 900)

def series(coord, now, n=N):
    mid, off = grid(now)
    return coord._weather_series(n, mid, off)

def rows(start, vals, step=H, naive=False, undated=False):
    out = []
    for i, (t, w, r) in enumerate(vals):
        at = start.astimezone(timezone.utc) + i * step
        d = {"temperature": t, "wind_speed": w, "precipitation": r, "humidity": 80.0}
        if not undated: d["datetime"] = (at.replace(tzinfo=None) if naive else at).isoformat()
        out.append(d)
    return out

def brief(s):
    t, w, r, sun, rh = s
    pick = lambda x: [round(float(x[i]), 2) for i in (0, 24, 48, 95) if i < len(x)]
    return {"t": pick(t), "wind": pick(w), "rain": pick(r)}

def cases():
    now0 = datetime(2026, 1, 15, 14, 7, tzinfo=timezone.utc); se = ZoneInfo("Europe/Stockholm")
    F = lambda n, t=4.0, w=6.0, r=0.0: [(t, w, r)] * n
    ramp = [(4.0 - 0.1 * i, 6.0, 0.0) for i in range(48)]
    sh = now0.replace(minute=0)
    spec = {
        "covers the whole plan": (now0, rows(sh, ramp)),
        "ends in 6 h": (now0, rows(sh - 41 * H, ramp)),
        "last hour": (now0, rows(sh - 47 * H, ramp)),
        "ended 7 min ago": (now0, rows(sh - 48 * H, ramp)),
        "ended 60 h ago": (now0, rows(sh - 108 * H, ramp)),
        "gap in the middle, now in it": (now0, rows(sh - 9 * H, ramp[:6]) + rows(sh + 6 * H, ramp[:30])),
        "starts next hour": (now0, rows(sh + H, ramp)),
        "one row, this hour": (now0, rows(sh, ramp[:1])),
        "one row, last hour": (now0, rows(sh - H, ramp[:1])),
        "6-hour rows, in the last": (now0, rows(sh - 47 * H, ramp[:9], step=6 * H)),
        "no timestamps": (now0, rows(sh, ramp, undated=True)),
        "naive timestamps, covers": (now0, rows(sh, ramp, naive=True)),
        "naive timestamps, ended": (now0, rows(sh - 60 * H, ramp, naive=True)),
        "clock back, first 02:30, ends second 02 h": (datetime(2026, 10, 25, 2, 30, fold=0, tzinfo=se), rows(datetime(2026, 10, 25, 1, 0, tzinfo=timezone.utc) - 47 * H, ramp)),
        "clock back, second 02:30, in last row": (datetime(2026, 10, 25, 2, 30, fold=1, tzinfo=se), rows(datetime(2026, 10, 25, 1, 0, tzinfo=timezone.utc) - 47 * H, ramp)),
        "clock back, 03:15, ended": (datetime(2026, 10, 25, 3, 15, tzinfo=se), rows(datetime(2026, 10, 25, 1, 0, tzinfo=timezone.utc) - 47 * H, ramp)),
        "clock on, 03:15, in last row": (datetime(2026, 3, 29, 3, 15, tzinfo=se), rows(datetime(2026, 3, 29, 1, 0, tzinfo=timezone.utc) - 47 * H, ramp)),
        "clock on, 04:15, ended": (datetime(2026, 3, 29, 4, 15, tzinfo=se), rows(datetime(2026, 3, 29, 1, 0, tzinfo=timezone.utc) - 47 * H, ramp)),
        "empty": (now0, []),
    }
    out = {}
    for name, (now, fc) in spec.items():
        for thermo in ("live", "none", "gone", "old"):
            hass, coord = build(thermo)
            coord._weather_forecast = [dict(r) for r in fc]; coord._solar_radiation_forecast = [0.0] * len(fc)
            # an earlier cycle while the forecast still covered, so that the state holds what a running house would hold
            ends = max((datetime.fromisoformat(r["datetime"]) for r in fc if r.get("datetime")), default=None)
            if ends is not None:
                ends = ends if ends.tzinfo else ends.replace(tzinfo=timezone.utc)
                if ends < now: cycle(hass, coord, ends.astimezone(now.tzinfo), -12.0, "live" if thermo == "old" else thermo)
            cycle(hass, coord, now, -12.0, thermo, dead_at=now - 30 * H)
            out[f"{name} | {thermo}"] = brief(series(coord, now)); 
            out[f"{name} | {thermo}"]["no_steps"] = len(series(coord, now, 0)[0])
    # the feed comes back after an expiry
    hass, coord = build("live"); coord._weather_forecast = rows(sh - 108 * H, ramp); cycle(hass, coord, now0, -12.0, "live"); series(coord, now0)
    coord._weather_forecast = rows(sh, ramp); out["back after an expiry | live"] = brief(series(coord, now0))
    return out

def weather(rng, hours, wind_mean, amp, sd, tau, h0):
    ou = lambda s, ta: _ou(rng, hours, s, ta)
    t = -2.0 + amp * np.cos(2 * np.pi * (np.arange(hours) + h0 - 15) / 24) + ou(sd, tau)
    w = wind_mean * np.exp(ou(0.5, 12.0) - 0.125)
    r = np.where(ou(1.0, 4.0) > 1.3, 1.0, 0.0)
    return t, w, r

def _ou(rng, n, s, tau):
    a = np.exp(-1 / tau); x = np.empty(n); x[0] = rng.normal() * s
    e = rng.normal(size=n) * s * np.sqrt(1 - a * a)
    for i in range(1, n): x[i] = a * x[i - 1] + e[i]
    return x

def skill():
    """Planned heat demand, factor(wind, rain) * (20 - outdoor), mean over the plan, against the truth. The house's own loss formula, called."""
    out = {}
    for label, wm, amp, sd, tau in (("usual", 4.0, 3.5, 4.5, 72.0), ("calm site", 1.5, 3.5, 4.5, 72.0), ("windy site", 7.0, 2.0, 3.5, 72.0), ("big day swing", 3.0, 6.0, 3.0, 72.0)):
        for thermo in sys.argv[2:] or ("live", "none"):
            hass, coord = build(thermo); model = coord._thermal_model
            f = lambda w, r: model.effective_heat_loss_coefficient(1.0, float(w), float(r))
            for age in (1, 6, 12, 24, 72):
                rng = np.random.default_rng(1000 + age); terr, derr, bias, alt = [], [], [], []
                for k in range(400):
                    h0 = int(rng.integers(24)); start = datetime(2026, 1, 5, tzinfo=timezone.utc) + h0 * H
                    t, w, r = weather(rng, 48 + age + 26, wm, amp, sd, tau, h0)
                    coord._weather_forecast = rows(start, list(zip(t[:48], w[:48], r[:48]))); coord._solar_radiation_forecast = []
                    cycle(hass, coord, start + 47 * H, t[47], thermo)
                    now = start + (47 + age) * H; i0 = 47 + age
                    cycle(hass, coord, now, t[i0], thermo)
                    s = series(coord, now); hrs = [i0 + i // 4 for i in range(N)]
                    truth = np.array([f(w[h], r[h]) * (20 - t[h]) for h in hrs]); plan = np.array([f(a, b) * (20 - c) for c, a, b in zip(s[0], s[1], s[2])])
                    terr.append(np.mean(np.abs(np.array(s[0]) - t[hrs]))); derr.append(abs(plan.mean() - truth.mean()) / truth.mean()); bias.append((plan.mean() - truth.mean()) / truth.mean())
                    keep = np.array([f(w[47], 0.0) * (20 - c) for c in s[0]]); alt.append((keep.mean() - truth.mean()) / truth.mean())  # this tree's temperature with the last row's wind
                out[f"{label} | {thermo} | {age} h"] = {"temp_mae": round(float(np.mean(terr)), 3), "demand_err_pct": round(100 * float(np.mean(derr)), 2), "demand_bias_pct": round(100 * float(np.mean(bias)), 2), "last_wind_kept_err_pct": round(100 * float(np.mean(np.abs(alt))), 2), "last_wind_kept_bias_pct": round(100 * float(np.mean(alt)), 2)}
    return out

def solve():
    out = {}; now = so.NOW
    for thermo in ("none", "live"):
        for label, t, w, r in (("4 C, 8 m/s", 4.0, 8.0, 0.0), ("4 C, 4 m/s", 4.0, 4.0, 0.0), ("4 C, calm (null)", 4.0, 0.0, 0.0)):
            hass, coord = build(thermo)
            start = now.replace(minute=0) - 60 * H
            coord._weather_forecast = rows(start, [(t, w, r)] * 48); coord._solar_radiation_forecast = [0.0] * 48
            day = now.replace(hour=0, minute=0)
            coord._prices = [{"starts_at": (day + h * H).isoformat(), "total": 1.0 + 0.5 * (h % 24 in (7, 8, 17, 18, 19))} for h in range(48)]
            cycle(hass, coord, start + 47 * H, t, thermo); cycle(hass, coord, now, t, thermo)
            coord._weather_fetch_failed("down"); asyncio.run(coord.async_run_optimization())
            res = coord._optimization_result
            p = np.array(res.power_schedule if hasattr(res, "power_schedule") else res.space_power, float)
            out[f"{thermo} | {label}"] = {"mean_power_kw": round(float(p.mean()), 3), "min_room": round(float(min(res.room_temp_trajectory)), 2), "wind0": series(coord, now)[1][0]}
            true = tm.WeatherSeries(outdoor_temps=np.full(len(p), t), wind_speeds=np.full(len(p), w))  # the weather stays as the last row says
            tr = coord._thermal_model.simulate_trajectory(coord._current_state, p, true); room = tr["room"] if isinstance(tr, dict) else tr[0]
            out[f"{thermo} | {label}"]["room_in_true_wind"] = {"min": round(float(np.min(room)), 2), "end": round(float(room[-1]), 2)}
    return out

if __name__ == "__main__":
    print(json.dumps({"cases": cases, "skill": skill, "solve": solve}[sys.argv[1]](), indent=0))
