"""The delta reviewer's: going back to v12.0.0 from a hold.
back12.py --make (in the new tree) > f.json : Off first or not, its first call to each entity raising or not, a restart behind Off or not
back12.py f.json (in v12.0.0's tree): it sets up on those stores, runs on or not, then Off or a disable."""
import os, sys
MAKE = sys.argv[1] == "--make"; J = sys.argv[1]; sys.argv = [sys.argv[0], "none", "0/1"]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "own.py")).read().split("\nif sys.argv[1] ==")[0]; exec(compile(src, "own", "exec"))


async def make(night, kind, plan, offs, drop, again):
    hass, entry = plant(night, **U.KINDS[kind]); base = read(hass, U.ENTITIES); c = await start(hass, entry, plan[0] * 8, plan[0] != "-")
    for i, d in enumerate(plan[1:]): await run_pass(c, d * 8, 17 + 15 * i, d != "-"); P._r11ar_settle(hass)
    if offs:
        back = flaky(hass, U.ENTITIES) if drop else lambda: None
        await c.async_set_mode(MODE_OFF, refresh=False); P._r11ar_settle(hass)
        if again: hass, entry = await reboot(hass, entry, night, "full", kind); c = entry.runtime_data; c._mode = MODE_OFF
        await P._r11ar_cycle(c, 47, post=True); P._r11ar_settle(hass); back()   # the one update
    disk = U.small(storage._DISK, entry.entry_id)
    return {"base": base, "held": read(hass, U.ENTITIES), "disk": disk, "versions": {k: storage._VERSIONS[k] for k in disk}, "id": entry.entry_id, "off": offs}


async def back12(rec, cell, more, exit_):
    night, kind, plan, *_ = cell; U.put_back(rec["disk"], rec["versions"]); hass, entry, _c = await U.process(rec["id"], rec["held"], night, "full", kind); c = entry.runtime_data
    if more:
        for i, d in enumerate("sd-b"): await run_pass(c, d * 8, 5 + 13 * i, d != "-"); P._r11ar_settle(hass)
    if exit_ == "off": await off(hass, entry)
    else: entry.disabled_by = "user"; await ha_unload_entry(integ, hass, entry); P._r11ar_settle(hass)
    return [(e, rec["base"][e], hass.states.get(e).state) for e in U.ENTITIES if norm(hass.states.get(e).state) != norm(rec["base"][e])]

if MAKE:
    print(json.dumps([[c, run(make(*c))] for c in itertools.product((None, "switch", "modbus"), U.KINDS, ("s", "d", "-", "sd", "bd"), (False, True), (False, True), (False, True)) if c[3] or not (c[4] or c[5])]))
else:
    got = json.load(open(J))
    for name, want in (("no Off first", (False, False, False)), ("Off first", (True, False, False)), ("Off first, restart", (True, False, True)), ("Off first, each first restore raises", (True, True, False)), ("Off first, raises, restart", (True, True, True))):
        go_(f"back to v12: {name}", [((*c, m, x), back12(r, c, m, x)) for c, r in got if tuple(c[3:]) == want for m in (False, True) for x in ("off", "disable")])
