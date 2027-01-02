"""Reviewer's own probes. Run from a tree's root: mine.py <old.json> rename|down|two
rename: this tree sets up on the stores of an older release in the middle of a hold; the plan goes on unchanged for one
        pass; the person gives the held entities new names, picks them in the options (a reload); the plan goes on or not; exit.
down:   this tree sets up on another release's stores, the plan goes on through more steps, then the exit.
two:    two entries hold the same entities; both are turned Off, in either order."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
from collections import Counter
from rig import *
import p4_upgrade as U
from homeassistant.helpers import storage
from homeassistant.helpers import entity_registry as er

RENAMED = {k: e for k, e in WRITTEN.items() if k not in ("dhw_disinfection_switch_entity",)}


def register(hass, ids):
    reg = er.async_get(hass)
    for e in ids:
        row = reg.add(e, unique_id=e)
        try: row.id = "id " + e
        except Exception: pass
    return reg


async def leave(hass, entry, exit_):
    if exit_ == "off":
        await off(hass, entry)
    else:
        entry.disabled_by = "user" if exit_ == "disable" else None
        await ha_unload_entry(integ, hass, entry); P._r11ar_settle(hass)
        if exit_ == "remove":
            await integ.async_remove_entry(hass, entry); P._r11ar_settle(hass)


async def rename(rec, cell, kept, more, exit_):
    night, options, kind, plan, _end = cell
    U.put_back(rec["disk"], rec["versions"])
    hass, made = plant(night, **U.KINDS[kind]); U.narrow(hass, options)
    for e, v in rec["held"].items(): hass.states.get(e).state = v
    reg = register(hass, U.ENTITIES) if kept else None
    entry = FakeEntry(data=dict(made.data), entry_id=rec["id"])
    await ha_setup_entry(integ, hass, entry); P._r11ar_settle(hass)
    c = entry.runtime_data; await c._legionella.async_load()
    duty = plan[-1]
    other = "d" if duty != "d" else "s"
    await run_pass(c, other * 8, 50); P._r11ar_settle(hass); await run_pass(c, duty * 8, 58, duty != "-"); P._r11ar_settle(hass)
    held = read(hass, U.ENTITIES)
    await ha_unload_entry(integ, hass, entry); P._r11ar_settle(hass)
    new = {}
    for key, e in RENAMED.items():
        if entry.data.get(key) != e or e not in hass.states._states: continue
        new[e] = e + "_new"
        hass.states._states[new[e]] = hass.states._states.pop(e); entry.data[key] = new[e]
        if kept:
            reg.entities[new[e]] = row = reg.entities.pop(e); row.entity_id = new[e]
    await ha_setup_entry(integ, hass, entry); P._r11ar_settle(hass)
    c = entry.runtime_data; await c._legionella.async_load()
    if more:
        await run_pass(c, duty * 8, 53, duty != "-"); P._r11ar_settle(hass)
    await leave(hass, entry, exit_)
    now = {e: hass.states.get(new.get(e, e)).state for e in U.ENTITIES}
    return [(e, rec["base"][e], held[e], now[e]) for e in U.ENTITIES if norm(held[e]) != norm(rec["base"][e]) and norm(now[e]) != norm(rec["base"][e])]


async def down(rec, cell, steps, exit_):
    night, options, kind, plan, _end = cell
    U.put_back(rec["disk"], rec["versions"])
    hass, entry, _ = await U.process(rec["id"], rec["held"], night, options, kind)
    c = entry.runtime_data
    for i, duty in enumerate(steps):
        await run_pass(c, duty * 8, 5 + 15 * (i % 3), duty != "-"); P._r11ar_settle(hass)
    await leave(hass, entry, exit_)
    now = read(hass, U.ENTITIES)
    return [(e, rec["base"][e], rec["held"][e], now[e]) for e in U.ENTITIES if norm(now[e]) != norm(rec["base"][e])]


async def two(night, plan, first):
    hass, a = plant(night); base = read(hass, U.ENTITIES)
    b = FakeEntry(data=dict(a.data), entry_id=a.entry_id + "b")
    await start(hass, a, plan[0] * 8, plan[0] != "-"); await start(hass, b, plan[0] * 8, plan[0] != "-")
    for i, d in enumerate(plan[1:]):
        for x in (a, b):
            await run_pass(x.runtime_data, d * 8, 17 + 15 * i, d != "-"); P._r11ar_settle(hass)
    for x in ((a, b) if first == "a" else (b, a)):
        await off(hass, x)
    for x in (a, b):
        await P._r11ar_cycle(x.runtime_data, 55, post=True); P._r11ar_settle(hass)
    now = read(hass, U.ENTITIES)
    return [(e, base[e], "", now[e]) for e in U.ENTITIES if norm(now[e]) != norm(base[e])]


def report(name, cells):
    n, by, seen = 0, Counter(), {}
    for cell, coro in cells:
        try: got = run(coro)
        except Exception as err: got = [("EXC " + repr(err)[:120], "", "", "")]
        n += 1
        for e, was, held, now in got:
            by[(e, cell[-1])] += 1; seen.setdefault(e, (cell, was, held, now))
    print(f"RESULT {name} tree={os.path.basename(os.getcwd())} runs={n} left={sum(by.values())}")
    for k, v in sorted(by.items(), key=str): print("   ", v, k)
    for e, s in seen.items(): print("   first", e, s)


if __name__ == "__main__":
    what = sys.argv[2]
    old = {} if what == "two" else json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), sys.argv[1])))["cells"]
    def cells():
        for name, rec in old.items():
            cell = name.split("|"); cell[0] = None if cell[0] == "None" else cell[0]
            if cell[4] == "crash" and cell[1] == "full": yield cell, rec
    if what == "rename":
        for kept in (True, False):
            for more in (True, False):
                report(f"rename registry={kept} plan_goes_on={more} store={sys.argv[1]}", [((*c, kept, more, x), rename(r, c, kept, more, x)) for c, r in cells() for x in ("off", "disable", "remove")])
    elif what == "down":
        for steps in ("", "s", "d", "sd", "s-db", "sd-bsd-b"):
            report(f"down then steps {steps!r} store={sys.argv[1]}", [((*c, x), down(r, c, steps, x)) for c, r in cells() for x in ("off", "disable")])
    else:
        report("two entries", [((n, p, f), two(n, p, f)) for n in (None, "switch", "modbus") for p in ("s", "d", "b", "-", "sd", "d-", "-s") for f in "ab"])
