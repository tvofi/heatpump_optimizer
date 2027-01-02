"""The delta reviewer's: an update from v12.0.0 whose old devices are dead, and other devices, unknown to the registry, in their place.
swap12.py <old.v12.json>: values sent outside the new device's range, and what each new device ends at after Off."""
import os, sys
J = sys.argv[1]; sys.argv = [sys.argv[0], "none", "0/1"]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "own.py")).read().split("\nif sys.argv[1] ==")[0]; exec(compile(src, "own", "exec"))


async def swap(rec, cell, registry):
    night, options, kind, plan, _e = cell; U.put_back(rec["disk"], rec["versions"]); hass, made = plant(night, **U.KINDS[kind])
    for e, v in rec["held"].items(): hass.states.get(e).state = v
    for e in OTHER: hass.states.get(e).state = "unavailable"
    reg = er.async_get(hass)
    if registry:
        for e in OTHER: row(reg, e, e)
    entry = FakeEntry(data=dict(made.data), entry_id=rec["id"]); await ha_setup_entry(integ, hass, entry); P._r11ar_settle(hass)
    await ha_unload_entry(integ, hass, entry); P._r11ar_settle(hass); new = {}
    for key, e in NAMED.items():
        if e not in OTHER or entry.data.get(key) != e: continue
        v, attrs, unit = OTHER[e]; hass.states._states.pop(e); new[e] = e + "_2"; entry.data[key] = new[e]
        hass.states.set(new[e], FakeState(v, attributes=attrs, unit=unit) if unit else FakeState(v, attributes=attrs))
        if registry: reg.entities.pop(e); row(reg, new[e], new[e])
    await ha_setup_entry(integ, hass, entry); calls = P._r11ar_settle(hass); c = entry.runtime_data; await c._legionella.async_load()
    await c.async_set_mode(MODE_OFF, refresh=False); calls += P._r11ar_settle(hass)
    for m in (47, 59): await P._r11ar_cycle(c, m, post=True); calls += P._r11ar_settle(hass)
    out = []
    for e, ne in new.items():
        v, attrs, _u = OTHER[e]
        for _x, _s, d in calls:
            if (d or {}).get("entity_id") != ne: continue
            x = d.get("value", d.get("temperature", d.get("option")))
            if "min" in attrs and x is not None and not attrs["min"] <= float(x) <= attrs["max"] or "options" in attrs and x is not None and x not in attrs["options"]: out.append(("OUT OF RANGE " + e, x))
        if norm(hass.states.get(ne).state) != norm(v): out.append((e, f"own {v}", hass.states.get(ne).state))
    return out

cells = [(n.split("|"), r) for n, r in json.load(open(J))["cells"].items() if "|crash" in n and "|full|" in n]
for c, _ in cells: c[0] = None if c[0] == "None" else c[0]
for registry in (False, True): go_(f"swap12 registry={registry}", [((*c, registry), swap(r, c, registry)) for c, r in cells])
