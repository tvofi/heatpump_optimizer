"""The weather service dead for two days and more: every kind of house, hour by hour, without a solve.
Per case: planned outdoor mean over the next 24 h less the truth's, the state's own error, hours stale, notice."""
from rig2 import *
import math
from homeassistant.exceptions import HomeAssistantError
T0 = NOW
def truth(h): return -2.0 - 0.3 * h + 3.0 * math.sin(2 * math.pi * (h - 3) / 24)
def notices(hass):
    from homeassistant.helpers import issue_registry as ir
    reg = getattr(ir, "_ISSUES", None) or getattr(hass, "issues", None) or {}
    return reg
class Watch:
    """Every notice set and cleared, whichever helper does it."""
    def __init__(s):
        from homeassistant.helpers import issue_registry as ir
        s.now = {}; c, d = ir.async_create_issue, ir.async_delete_issue
        def create(hass, domain, issue_id, **k): s.now[issue_id] = (k.get("translation_key") or issue_id, k.get("translation_placeholders")); return c(hass, domain, issue_id, **k)
        def delete(hass, domain, issue_id): s.now.pop(issue_id, None); return d(hass, domain, issue_id)
        ir.async_create_issue, ir.async_delete_issue = create, delete
W = Watch()
def series(co, now):
    mid = now.replace(hour=0, minute=0, second=0, microsecond=0); off = int((now - mid).total_seconds() // 900)
    return co._weather_series(192, mid, off)[0]
DEAD = {"raises": lambda h: HomeAssistantError("service down"), "empty": lambda h: {"weather.home": {"forecast": []}}, "None": lambda h: None,
        "no temperatures": lambda h: {"weather.home": {"forecast": [{**r, "temperature": None} for r in rows_of(T0 + timedelta(hours=h), 0.0)]}},
        "frozen": lambda h: {"weather.home": {"forecast": FIRST}}}
FIRST = rows_of(T0, lambda h: truth(h), hours=48, start=0)
async def case(thermo, entity, how, back):
    W.now.clear()
    cfg = dict(BASE, **({"outdoor_temp_entity": "sensor.outdoor"} if thermo else {}))
    hass, entry = LoopHass({}), FakeEntry(data=cfg); co = None; out, worst = [], 0.0; begun = ended = None; five = False
    logs = Logs(); logging.getLogger().addHandler(logs)
    for h in list(range(0, 73)):
        now = T0 + timedelta(hours=h); dt_util.freeze(now); sensors(hass, now, round(truth(h), 1) if thermo else None)
        alive = h < 1 or h >= back
        ans = {"weather.home": {"forecast": rows_of(now, lambda k: truth(h + k), hours=48, start=0)}} if alive else DEAD[how](h)
        shown = entity if not alive else "live"
        weather(hass, now, round(truth(h), 1), ans, available=shown != "unavailable")
        if shown in ("no temperature",): hass.states.set("weather.home", FakeState("cloudy", attributes={"temperature_unit": "°C"}, last_updated=now))
        if co is None: co = make(hass, entry, now)
        await co._update_current_state(); await co._fetch_weather_forecast(); await settle(hass)
        plan = series(co, now); five = five or any(abs(x - 5.0) < 1e-9 for x in plan[:96]) or abs(co._ctx._current_state.outdoor_temperature - 5.0) < 1e-9
        err = sum(plan[:96]) / 96 - sum(truth(h + k / 4) for k in range(96)) / 96
        on = "weather_feed_stale" in "".join(W.now)
        if on and begun is None: begun = h
        if begun is not None and not on and ended is None: ended = h
        if h in (1, 24, 47, 49, 60, 69, 71): out.append(f"{h}h:{err:+.1f}/{co._ctx._current_state.outdoor_temperature - truth(h):+.1f}")
    logging.getLogger().removeHandler(logs)
    warn = [r[2][:60] for r in logs.rows if "orecast" in r[2] or "eather" in r[2]]
    print(f"{'thermometer' if thermo else 'no thermometer':15s} {entity:14s} {how:16s} {' '.join(out)} | 5.0 seen {five} | notice {begun}-{ended} | warnings {len(warn)}", flush=True)
async def main():
    print("TREE", "head" if HEAD else "base", "(planned 24 h mean error / state error, K)")
    for thermo in (False, True):
        for entity in ("live", "unavailable", "no temperature"):
            for how in DEAD: await case(thermo, entity, how, 70)
asyncio.run(main())
