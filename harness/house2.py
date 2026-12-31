"""Round 2 reviewer's closed loop, with events, built on round 1's: an absence ending at a stated return, any kind of house, one tree.

30-minute (`dt` quarters) real coordinator cycles (options flow, real solve). The plant is the plan's own next quarters, with the tank's rise
scaled by `eff` (a pump that charges slower than the model thinks). Reads back only the published plan, never away.py's arithmetic.
Run from a tree's root: PYTHONPATH=tests/hastub:custom_components:tests python3 house.py <case>
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import FakeState, asyncio, const, coordinator, datetime, freeze, new_entry, new_hass, save, solve, timedelta, timezone  # noqa
from cases2 import CASES  # noqa
name = sys.argv[1]
c = {"room": 22.0, "out": 15.0, "tank": 22.0, "lead": 8.0, "after": 3.0, "eff": 1.0, "data": {}, "price": "saw", "hour": 17, "dt": 2, **CASES[name]}
RET = datetime(2026, 5, 14, c["hour"], 0, tzinfo=timezone.utc); START = RET - timedelta(hours=c["lead"])
def cal(t):
    """What the calendar states at t: on until home, its end time possibly wrong until it is moved."""
    if t >= RET + timedelta(hours=c.get("late", 0)): return FakeState("off", attributes={})
    end = RET
    if "moved_from" in c and t < RET - timedelta(hours=c["moved_at"]): end = RET + timedelta(hours=c["moved_from"])
    at = {} if c.get("no_return") else {"start_time": (START - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S"), "end_time": end.strftime("%Y-%m-%d %H:%M:%S")}
    return FakeState("off" if c.get("present") else "on", attributes=at)
def price(h):  # h: hours from START
    left = c["lead"] - h
    if c["price"] == "dear": return 3.0 if 1.0 < left <= 4.0 else 0.5  # dear just where the reheat wants to run
    if c["price"] == "flat": return 1.0
    return round(0.6 + 0.5 * ((h + 2) % 12) / 12.0, 4)
freeze(START); hass = new_hass({"calendar.away": cal(START)})
S = {"indoor": c["room"], "tank": c["tank"], "buffer": c.get("buffer", 25.0), "wood": c.get("wood", 30.0), "lower": c["room"]}
def put():
    for k, v in S.items():
        if k[0] != '_': hass.states.set(f"sensor.{k}", FakeState(f"{v:.3f}"))
    hass.states.set("sensor.outdoor", FakeState(f"{c['out']}"))
put()
data = {const.CONF_DHW_ENABLED: True, const.CONF_DHW_TEMP_ENTITY: "sensor.tank", **c["data"]}
entry = new_entry(hass, data=data, entry_id="rv")
assert save(hass, entry, "away", {const.CONF_AWAY_PRESENCE_ENTITY: "calendar.away", const.CONF_AWAY_TEMPERATURE: 16.0}, after_save=const.AFTER_SAVE_CLOSE).get("type") == "create_entry"
co = coordinator(hass, entry, START)
co._prices = [{"total": price(h), "starts_at": (START + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(-2, 80)]
co._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": c["out"], "wind_speed": 3.0, "precipitation": 0.0, "humidity": 70.0} for h in range(80)]
if "legionella_days_ago" in c: co._legionella.last_cycle = START - timedelta(days=c["legionella_days_ago"])
if "hold_off_h" in c:
    from heatpump_optimizer.manual_plan import build_override
    asyncio.run(co.async_apply_manual_plan(build_override(dhw_slots=[], space_slots=None, expires_at=START + timedelta(hours=c["hold_off_h"]), now=START)))
p = co._ctx._thermal_params
EV = sorted(c.get("ev", []), reverse=True)
def make():
    n = coordinator(hass, entry, START); n._prices, n._weather_forecast = co._prices, co._weather_forecast; return n
OFF = False
def fire(what, val):
    global co, OFF, p
    if what == "return": asyncio.run(co.async_set_away(True, (RET + timedelta(hours=val)).isoformat(), refresh=False))
    elif what == "clear": asyncio.run(co.async_set_away(True, None, refresh=False))
    elif what == "home": asyncio.run(co.async_set_away(False, refresh=False))
    elif what == "restart": co = make(); p = co._ctx._thermal_params
    elif what == "offline": OFF = val
    elif what == "sensor_out": hass.states.set("sensor.tank", FakeState("unavailable")); S["_mute"] = 1
    elif what == "glitch": S["_glitch"] = val
rows, cost, kwh, starts, prev, dear, at, minroom, hot = [], 0.0, 0.0, 0, 0.0, 0.0, None, 99.0, 0.0
for i in range(int((c["lead"] + c["after"]) * 4 / c["dt"])):
    t = START + timedelta(minutes=15 * c["dt"] * i); left = (RET - t).total_seconds() / 3600; freeze(t); hass.states.set("calendar.away", cal(t)); put()
    while EV and left <= EV[0][0]: fire(*EV.pop(0)[1:])
    if "_glitch" in S: hass.states.set("sensor.tank", FakeState(str(S.pop("_glitch"))))
    if S.get("_mute"): hass.states.set("sensor.tank", FakeState("unavailable"))
    if left == 0: at = (S["tank"], S["indoor"])
    if not c.get('fixed_cal', 1): hass.states.set('calendar.away', FakeState('off', attributes={}))
    solve(co); r, st = co._optimization_result, co._away_state
    dh = list(r.dhw_power_schedule or [0, 0])[:c["dt"]]; sp = list(r.power_schedule)[:c["dt"]]
    for q in range(c["dt"]):
        pr = price(int(i * c["dt"] / 4)); e = (dh[q] + sp[q]) / 4; cost += e * pr; kwh += e; dear += dh[q] / 4 * (pr > 2)
        starts += dh[q] > 0.05 and prev <= 0.05; prev = dh[q]
    if left > 0: minroom = min(minroom, S["indoor"])
    rows.append([left, round(S["tank"], 1), round(S["indoor"], 1), round(sum(dh) / c["dt"], 2), round(sum(sp) / c["dt"], 2), int(bool(getattr(st, "dhw_recovery_active", 0))), int(st.recovery_active)])
    n = lambda k, d: float(k[c["dt"]]) if k and len(k) > 2 else d
    if r.dhw_temp_trajectory:
        nt = n(r.dhw_temp_trajectory, S["tank"]); S["tank"] += (min(nt, S['tank'] - .1) if OFF else nt) - S['tank'] if c['eff'] == 1.0 else (nt - S['tank']) * (c['eff'] if nt > S['tank'] else 1.0)
    S["indoor"] = S["lower"] = n(r.room_temp_trajectory, S["indoor"]); S["buffer"] = n(getattr(r, "buffer_temp_trajectory", None), S["buffer"]); S["wood"] = n(getattr(r, "wood_temp_trajectory", None), S["wood"])
    hot = max(hot, S["tank"])
at = at or (S["tank"], S["indoor"])
flips = sum(a[5] != b[5] for a, b in zip(rows, rows[1:]) if b[0] > 0)
print("RESULT " + json.dumps({"case": name, "need": round(p.dhw_store.store_temp_for_tap(p.dhw_min_temp), 1) if p.dhw_enabled else None, "tank": round(at[0], 1), "room": round(at[1], 2), "minroom": round(minroom, 2),
  "cost": round(cost, 2), "kwh": round(kwh, 2), "end_tank": round(S["tank"], 1), "starts": starts, "dear_kwh": round(dear, 2), "flips": flips, "hottest": round(hot, 1), "store": [p.one_store, round(p.dhw_charge_below, 2), p.dhw_tank_volume, round(p.max_electrical_power, 2)]}))
for w in rows: print("ROW", name, *w)
