"""One house, a whole day in half hours: the tank sensor is silent 10 to 16, the home is empty 12 to 20 by its presence entity. A row is printed when its text changes."""
import re
lines = open("mine.py").read().split("\n")
exec(compile("\n".join(lines[:max(i for i, l in enumerate(lines) if "ASKED" in l)]), "mine.py", "exec"), globals())
conf = {**SW, **SEPARATE, C.CONF_AWAY_ENABLED: True, C.CONF_AWAY_PRESENCE_ENTITY: "input_boolean.away", C.CONF_AWAY_TEMPERATURE: 16.0}
base = {**SWS, **TANK_STATE, "input_boolean.away": ("off", None)}
c = make(conf, base)
hass, clock, seen = c.hass, c.probe_clock, {}
async def run():
    global clock
    for _ in range(48):
        clock = clock + timedelta(minutes=30); dt_util.freeze(clock)
        for e, (v, u, *_r) in base.items():
            if e in TANK_STATE and 10 <= clock.hour < 16: v = "unavailable"
            if e.endswith(".away"): v = "on" if 12 <= clock.hour < 20 else "off"
            hass.states.set(e, FakeState(str(v), last_updated=clock, unit=u))
        await c.async_refresh()
        out = {}
        for s in "abcdefghijklm":
            try: page = await help_page.troubleshoot(c, s, "en", False)
            except Exception: continue
            for r in page["rows"]: out[r["id"]] = f"{r['result']:<14} {' '.join(r['text'])}"
        plain = {k: re.sub(r"[\d.]+", "#", v) for k, v in out.items()}
        new = [k for k in out if plain[k] not in (seen.get(k),)]
        seen.update(plain)
        if new:
            age = c._plan_age_minutes()
            print(f"{clock:%a %H:%M} update ok {c.last_update_success}, own age {age}, stale {c._plan_is_stale()}, {c.data.get('optimization_status')}", flush=True)
            for k in new: print(f"   {k:<11} {out[k][:190]}", flush=True)
print("starts", clock)
with at(clock): asyncio.run(run())
