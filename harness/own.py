"""The delta reviewer's own probes, built on rig.py (the finder's plant). From a tree's root:
own.py rename <old.json> <shard>/<of>   an update, then new names: registry, a raising call before the rename, a restart, a dropped restore
own.py replace 0/1                      another device in the slot, neither name in the registry, its range not holding the old value
own.py hung 0/1                         Off behind one call that never returns, for every entity; then it returns, or the process dies"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, asyncio, itertools
from collections import Counter
from rig import *
import p4_upgrade as U
from homeassistant.helpers import storage, entity_registry as er
SH, OF = map(int, sys.argv[-1].split("/"))
NAMED = {k: e for k, e in WRITTEN.items() if k != "dhw_disinfection_switch_entity"}


class Boom(Exception): pass


def flaky(hass, which, arrives=False):
    """Each entity of ``which`` raises on its first call; ``arrives``: the device takes it all the same."""
    real, todo = hass.services.async_call, set(which)
    async def call(domain, service, data=None, **kw):
        key = P._r11ar_key(data)
        if key in todo:
            todo.discard(key)
            if arrives: await real(domain, service, data, **kw)
            raise Boom(key)
        return await real(domain, service, data, **kw)
    hass.services.async_call = call
    def back(): hass.services.async_call = real
    return back


def row(reg, e, uid):
    r = reg.add(e, unique_id=uid)
    try: r.id = "id " + uid
    except Exception: pass


async def reboot(hass, entry, night, options, kind):
    """The process dies: a new hass with the states and the registry as they stand, the same stores and entry data."""
    disk, vers = dict(storage._DISK), dict(storage._VERSIONS)
    h2, _ = plant(night, **U.KINDS[kind]); U.narrow(h2, options)
    for e, s in hass.states._states.items(): h2.states._states[e] = s
    for e in list(h2.states._states):
        if e not in hass.states._states: h2.states._states.pop(e)
    r1, r2 = er.async_get(hass), er.async_get(h2)
    if r1 is not r2:
        for e, x in dict(r1.entities).items(): r2.entities[e] = x
    U.put_back({k: v for k, v in disk.items()}, vers)
    e2 = FakeEntry(data=dict(entry.data), entry_id=entry.entry_id)
    await ha_setup_entry(integ, h2, e2); P._r11ar_settle(h2); await e2.runtime_data._legionella.async_load()
    return h2, e2


async def leave(hass, entry, exit_, drop):
    back = flaky(hass, [*hass.states._states]) if drop else lambda: None
    if exit_ == "off":
        await off(hass, entry); await P._r11ar_cycle(entry.runtime_data, 47, post=True); P._r11ar_settle(hass)
        await P._r11ar_cycle(entry.runtime_data, 59, post=True); P._r11ar_settle(hass)
    else:
        await ha_unload_entry(integ, hass, entry); P._r11ar_settle(hass)
        await integ.async_remove_entry(hass, entry); P._r11ar_settle(hass)
    back()


async def rename(rec, cell, reg_, doubt, restart, drop, exit_):
    night, options, kind, plan, _end = cell
    U.put_back(rec["disk"], rec["versions"])
    hass, made = plant(night, **U.KINDS[kind]); U.narrow(hass, options)
    for e, v in rec["held"].items(): hass.states.get(e).state = v
    reg = er.async_get(hass)
    if reg_ == "kept":
        for e in U.ENTITIES: row(reg, e, e)
    entry = FakeEntry(data=dict(made.data), entry_id=rec["id"])
    await ha_setup_entry(integ, hass, entry); P._r11ar_settle(hass)
    c = entry.runtime_data; await c._legionella.async_load(); duty = plan[-1]
    if restart in ("before", "both"): hass, entry = await reboot(hass, entry, night, options, kind); c = entry.runtime_data
    if doubt:   # the plan moves on, and every call of that pass raises: not arrived, or arrived
        back = flaky(hass, U.ENTITIES, arrives=doubt == "late")
        await run_pass(c, ("d" if duty != "d" else "s") * 8, 48); P._r11ar_settle(hass); back()
    else:
        await run_pass(c, duty * 8, 50, duty != "-"); P._r11ar_settle(hass)
    await ha_unload_entry(integ, hass, entry); P._r11ar_settle(hass)
    reg = er.async_get(hass); new = {}
    for key, e in NAMED.items():
        if entry.data.get(key) != e or e not in hass.states._states: continue
        new[e] = e + "_new"; hass.states._states[new[e]] = hass.states._states.pop(e); entry.data[key] = new[e]
        if e in reg.entities: reg.entities[new[e]] = r = reg.entities.pop(e); r.entity_id = new[e]
    await ha_setup_entry(integ, hass, entry); P._r11ar_settle(hass); await entry.runtime_data._legionella.async_load()
    if restart in ("after", "both"): hass, entry = await reboot(hass, entry, night, options, kind)
    await leave(hass, entry, exit_, drop)
    return [(e, rec["base"][e], hass.states.get(new.get(e, e)).state) for e in U.ENTITIES
            if norm(hass.states.get(new.get(e, e)).state) != norm(rec["base"][e])]


#: entity -> (the new device's own value, its attributes, its unit): no old value (70, 22, 50, Heating + DHW) is in range
OTHER = {"number.freq": ("40", {"min": 10, "max": 55, "step": 5}, "%"), "number.valve": ("30", {"min": 25, "max": 35}, None),
         "number.dhw_set": ("44", {"min": 40, "max": 47}, None), "number.water_set": ("28", {"min": 20, "max": 30}, None),
         "number.offset": ("3", {"min": 1, "max": 5, "step": 1}, "K"), "switch.vvc": ("off", {}, None), "switch.space_pump": ("off", {}, None),
         "select.pump_mode": ("Cooling", {"options": ["Cooling", "Heating"]}, None), SILENT: ("on", {}, None)}


async def replace(kind, doubt, more, restart, dead=True):
    night = "switch"; hass, entry = plant(night, **U.KINDS[kind]); base = read(hass, U.ENTITIES)
    c = await start(hass, entry, "s" * 8)
    if doubt:
        back = flaky(hass, U.ENTITIES); await run_pass(c, "d" * 8, 20); P._r11ar_settle(hass); back()
    if dead:
        for e in OTHER: hass.states.get(e).state = 'unavailable'
    await ha_unload_entry(integ, hass, entry); P._r11ar_settle(hass); new = {}
    for key, e in NAMED.items():
        if e not in OTHER: continue
        v, attrs, unit = OTHER[e]; hass.states._states.pop(e); new[e] = e + "_2"; entry.data[key] = new[e]
        hass.states.set(new[e], FakeState(v, attributes=attrs, unit=unit) if unit else FakeState(v, attributes=attrs))
    await ha_setup_entry(integ, hass, entry); calls = P._r11ar_settle(hass); await entry.runtime_data._legionella.async_load()
    if restart: hass, entry = await reboot(hass, entry, night, "full", kind)
    if more: await run_pass(entry.runtime_data, "s" * 8, 41); calls += P._r11ar_settle(hass)
    c = entry.runtime_data; await c.async_set_mode(MODE_OFF, refresh=False); calls += P._r11ar_settle(hass)
    for m in (47, 59): await P._r11ar_cycle(c, m, post=True); calls += P._r11ar_settle(hass)
    out = []
    for e, ne in new.items():
        v, attrs, _u = OTHER[e]; got = hass.states.get(ne).state
        sent = [d.get("value", d.get("temperature", d.get("option"))) for _x, _s, d in calls if (d or {}).get("entity_id") == ne]
        bad = [x for x in sent if "min" in attrs and x is not None and not attrs["min"] <= float(x) <= attrs["max"] or "options" in attrs and x is not None and x not in attrs["options"]]
        if bad: out.append((e, "OUT OF RANGE", bad))
        if norm(got) != norm(v): out.append((e, f"own {v} old's {base[e]}", got))
    return out


async def hung(target, way, then, night="switch"):
    """way: 'write' a plan write in flight never answers; 'restore' the hand-back itself never answers."""
    hass, entry = plant(night); base = read(hass, U.ENTITIES); c = await start(hass, entry, "s" * 8)
    await run_pass(c, "d" * 8, 17); P._r11ar_settle(hass)
    never, real, tasks = asyncio.Event(), hass.services.async_call, []
    async def call(domain, service, data=None, **kw):
        if P._r11ar_key(data) == target: await never.wait()
        return await real(domain, service, data, **kw)
    async def go(coro):
        tasks.append(asyncio.ensure_future(coro))
        for _ in range(200): await asyncio.sleep(0)
        P._r11ar_settle(hass)
    hass.services.async_call = call
    if way == "write":
        await go(run_pass(c, "-" * 8 if target == "switch.hp" else "s" * 8, 33, target != "switch.hp"))
    await go(c.async_set_mode(MODE_OFF, refresh=False))
    held = pump_arbiter.state_for(c); shots = []
    def shot(): shots.append([e for e in U.ENTITIES if e != target and not (target.startswith("mqtt") and e.startswith("mqtt")) and norm(hass.states.get(e).state) != norm(base[e])])
    shot()
    for m in (34, 35):
        dt_util.freeze(T0 + timedelta(minutes=m))
        if held.supply_unsub is not None: await go(pump_arbiter.supply_tick(held, held.wiring))
        if way == "restore": await go(P._r11ar_cycle(c, m, post=True))
    shot()
    end = []
    if then == "answers":
        never.set()
        for _ in range(300): await asyncio.sleep(0)
        P._r11ar_settle(hass)
        for m in (48, 59): await asyncio.wait_for(P._r11ar_cycle(c, m, post=True), 5); P._r11ar_settle(hass)
    else:
        for t in tasks: t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True); hass.services.async_call = real; P._r11ar_settle(hass)
        hass, entry = await reboot(hass, entry, night, "full", "offset"); c = entry.runtime_data; await c.async_set_mode(MODE_OFF, refresh=False); P._r11ar_settle(hass)
        for m in (48, 59): await P._r11ar_cycle(c, m, post=True); P._r11ar_settle(hass)
    end = [(e, base[e], hass.states.get(e).state) for e in U.ENTITIES if norm(hass.states.get(e).state) != norm(base[e])]
    for t in tasks: t.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)
    return shots, end


def go_(name, todo):
    n, by, ex, left = 0, Counter(), {}, 0
    for i, (label, coro) in enumerate(todo):
        if i % OF != SH: coro.close(); continue
        try: got = run(coro)
        except Exception as err: got = [("EXC " + repr(err)[:140], "", "")]
        n += 1
        for g in got: by[(g[0], label[-1])] += 1; ex.setdefault(g[0], (label, g)); left += 1
    print(f"RESULT {name} tree={os.path.basename(os.getcwd())} runs={n} left={left}")
    for k, v in sorted(by.items(), key=str)[:20]: print("   ", v, k)
    for k, v in list(ex.items())[:12]: print("   first", k, v)


if sys.argv[1] == "rename":
    recs = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), sys.argv[2])))["cells"]
    picks = []
    for name, rec in recs.items():
        c = name.split("|"); c[0] = None if c[0] == "None" else c[0]
        if c[1] == "full" and c[4] in ("crash", "stop") and c[3] in ("s", "sd", "ds", "b", "-"): picks.append((c, rec))
    for reg_ in ("kept", "none"):
        for doubt in ("", "lost", "late"):
            go_(f"rename registry={reg_} raising-pass={doubt or 'no'}", [((*c, r, d, x), rename(rec, c, reg_, doubt, r, d, x))
                for c, rec in picks for r in ("no", "before", "after", "both") for d in (False, True) for x in ("off", "remove")])
elif sys.argv[1] == "replace":
    for doubt in (False, True):
        go_(f"replace last-write-unknown={doubt}", [((k, m, r), replace(k, doubt, m, r)) for k in U.KINDS for m in (False, True) for r in (False, True)])
else:
    for way in ("write", "restore"):
        for then in ("answers", "dies"):
            tot = [0, 0, 0]; where = []
            for t in [e for e in U.ENTITIES if e not in ("switch.dis", "mqtt:ecl110/command", *NIGHT)]:
                try: shots, end = run(hung(t, way, then))
                except Exception as err: where.append((t, repr(err)[:150])); continue
                tot = [tot[0] + len(shots[0]), tot[1] + len(shots[1]), tot[2] + len(end)]
                if shots[0] or shots[1] or end: where.append((t, shots, end))
            print(f"RESULT hung way={way} then={then} tree={os.path.basename(os.getcwd())} others left at once={tot[0]} after two ticks={tot[1]} at the end={tot[2]}")
            for w in where: print("   ", w)
