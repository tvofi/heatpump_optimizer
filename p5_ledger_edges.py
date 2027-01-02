"""Edges of the ledger, each a small house run, printed as it ends.
 E1 a slot moved to another entity and back while the first is away: what the first goes back to, and whether anything
    writes over it while it is commanded
 E2 a setup that arrives while the unloaded entry's 300 s timer is giving back, one device slow to answer: what the
    timer does to the loaded entry afterwards
 E3 the repair of a hold owed for a week, once the entity is commanded again and answers
 E4 one entity in two slots
 E5 two entities swapped between two slots while one is away
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asyncio
from rig import *
from p1_restart_written import SLOTS, disk, restart, leave
from datetime import timedelta


def away(hass, entity, gone=True, keep={}):  # noqa: B006
    st = hass.states.get(entity)
    if gone:
        keep[(id(hass), entity)] = st.state
        st.state = "unavailable"
    else:
        st.state = keep.pop((id(hass), entity))


def timers(hass):
    return [t for t in hass.timers if t[0] == 300.0]


async def reload(hass, entry):
    await ha_unload_entry(integ, hass, entry)
    calls = P._r11ar_settle(hass)
    await ha_setup_entry(integ, hass, entry)
    calls += P._r11ar_settle(hass)
    await entry.runtime_data._legionella.async_load()
    return entry.runtime_data, calls


#: config key -> (the first entity, its stand-in)
SLOT_KEYS = {"mixing_valve_write_entity": "number.valve", "compressor_freq_entity": "number.freq", "space_setpoint_entity": "number.water_set",
             "dhw_setpoint_entity": "number.dhw_set", "heat_pump_mode_entity": "select.pump_mode", "vvc_pump_entity": "switch.vvc",
             "space_circulation_pump_entity": SPACE_PUMP, "heat_curve_displace_entity": "number.offset", "heat_pump_switch_entity": "switch.hp"}


async def e1(key, duty, answers):
    """A commanded, away, slot to B, back to A; ``answers``: when A answers again."""
    hass, entry = plant(None)
    a = SLOT_KEYS[key]
    b = a + "_b"
    st = hass.states.get(a)
    hass.states.set(b, FakeState(st.state, attributes=dict(st.attributes)))
    base = {e: hass.states.get(e).state for e in (a, b)}
    c = await start(hass, entry, duty * 8, duty != "-")
    ours = hass.states.get(a).state
    away(hass, a)
    entry.data[key] = b
    c, _ = await reload(hass, entry)
    await run_pass(c, duty * 8, 17, duty != "-")
    P._r11ar_settle(hass)
    if answers == "before the move back":
        away(hass, a, False)
    entry.data[key] = a
    c, _ = await reload(hass, entry)
    if answers == "after the move back":
        away(hass, a, False)
    writes = 0
    for minute in (32, 33, 47, 48):
        await run_pass(c, duty * 8, minute, duty != "-")
        writes += n(P._r11ar_settle(hass), a)
    stands = hass.states.get(a).state
    await off(hass, entry)
    after = {e: hass.states.get(e).state for e in (a, b)}
    bad = [(e, "person", base[e], "after Off", after[e]) for e in (a, b) if norm(after[e]) != norm(base[e])]
    flip = [] if norm(stands) == norm(ours) else [("commanded", ours, "stands", stands)]
    return ours, writes, bad + flip


async def e2(slow):
    """An unload with the mode select away; 300 s later it answers slowly, and the setup comes meanwhile."""
    hass, entry = plant("switch")
    await start(hass, entry, "dddddddd", True)
    await ha_unload_entry(integ, hass, entry)
    P._r11ar_settle(hass)
    due = timers(hass)
    if not due:
        return "no timer", None
    gate = asyncio.Event()
    real = hass.services.async_call

    async def late(domain, service, data=None, **kw):
        if (data or {}).get("entity_id") == slow:
            await gate.wait()
        return await real(domain, service, data, **kw)
    hass.services.async_call = late
    old = [id(t) for t in timers(hass)]
    task = asyncio.ensure_future(due[-1][1](dt_util.utcnow()))
    for _ in range(20):
        await asyncio.sleep(0)
    await ha_setup_entry(integ, hass, entry)      # the entry is loaded again while that call is out
    c = entry.runtime_data
    await c._legionella.async_load()
    hass.services.async_call = real              # only the one call already out is slow
    await run_pass(c, "ssssssss", 16, True)       # the loaded entry's first plan writes
    gate.set()
    hass.services.async_call = real
    await task
    P._r11ar_settle(hass)
    await c._legionella.async_load()
    await run_pass(c, "--------", 17, False)
    P._r11ar_settle(hass)
    armed = [t for t in timers(hass) if id(t) not in old]
    stood = read(hass, SLOTS)
    rounds = []
    for k in range(3):
        if not armed:
            break
        old = [id(t) for t in timers(hass)]
        await armed[-1][1](dt_util.utcnow())
        calls = P._r11ar_settle(hass)
        now = read(hass, SLOTS)
        rounds.append([(e, stood[e], now[e]) for e in SLOTS if norm(now[e]) != norm(stood[e])])
        await run_pass(c, "--------", 18 + k, False)
        P._r11ar_settle(hass)
        armed = [t for t in timers(hass) if id(t) not in old]
    return f"{len(rounds)} timer runs on the loaded entry", rounds[:2]


async def e3(how):
    """The valve away at Off for eight days; then auto again, the valve answers and is commanded."""
    hass, entry = plant(None)
    c = await start(hass, entry, "ssssssss", True)
    away(hass, "number.valve")
    await off(hass, entry)
    seen = []
    for day in (0, 8):
        dt_util.freeze(T0 + timedelta(days=day, minutes=40))
        await off_restore.async_cycle(hass, entry, c.effective_config, True, False)
        seen.append([i for i in hass.issues if "hold_not_returned" in str(i)] and "raised")
    if how == "answers, still Off":
        away(hass, "number.valve", False)
        await off_restore.async_cycle(hass, entry, c.effective_config, True, False)
    else:
        if how == "reload":
            c, _ = await reload(hass, entry)
        away(hass, "number.valve", False)
        c._mode = MODE_AUTO
        cfg = c.effective_config
        from heatpump_optimizer import number_restore
        ok = await off_restore.async_arm(hass, entry, cfg, number_restore.VALVE_RESTORE)
        if ok:
            await hass.services.async_call("number", "set_value", {"entity_id": "number.valve", "value": 20})
            if hasattr(off_restore, "landed"):
                off_restore.landed(entry, number_restore.VALVE_RESTORE, 20.0)
        P._r11ar_settle(hass)
        if how == "auto, then Off again":
            await off_restore.async_restore(hass, entry, cfg, "mode_off")
    P._r11ar_settle(hass)
    return seen, "after:", [str(i)[:140] for i in hass.issues if "hold_not_returned" in str(i)], hass.states.get("number.valve").state


async def e4(first, second, entity, duty, order):
    """One entity in two slots."""
    hass, entry = plant(None, **{first: entity, second: entity})
    base = read(hass, SLOTS)
    c = await start(hass, entry, duty[0] * 8, duty[0] != "-")
    for i, d in enumerate(duty[1:]):
        await run_pass(c, d * 8, 17 + 15 * i, d != "-")
        P._r11ar_settle(hass)
    stood = read(hass, SLOTS)
    await leave(hass, entry, order)
    after = read(hass, SLOTS)
    return stood[entity], [(e, "person", base[e], "after", after[e]) for e in SLOTS if norm(after[e]) != norm(base[e])]


async def e5(one, two, duty, gone):
    """Two entities swapped between two slots while ``gone`` is away; it answers later; then Off."""
    hass, entry = plant(None)
    a, b = SLOT_KEYS[one], SLOT_KEYS[two]
    for e in (a, b):   # both take either value
        hass.states.get(e).attributes.update({"min": 15, "max": 90} if e.startswith("number") else {})
    base = read(hass, SLOTS)
    c = await start(hass, entry, duty * 8, duty != "-")
    stood = read(hass, (a, b))
    who = {"first": a, "second": b}[gone]
    away(hass, who)
    entry.data[one], entry.data[two] = b, a
    c, _ = await reload(hass, entry)
    await run_pass(c, duty * 8, 17, duty != "-")
    P._r11ar_settle(hass)
    away(hass, who, False)
    for minute in (18, 32, 47):
        await run_pass(c, duty * 8, minute, duty != "-")
        P._r11ar_settle(hass)
    await off(hass, entry)
    after = read(hass, SLOTS)
    return stood, [(e, "person", base[e], "after", after[e]) for e in SLOTS if norm(after[e]) != norm(base[e])]


def show(name, coro):
    try:
        print("  ", name, run(coro))
    except Exception as err:  # noqa: BLE001
        import traceback
        print("  ", name, "EXC", repr(err)[:200], traceback.format_exc().splitlines()[-3][:160])


if __name__ == "__main__":
    print("tree", os.path.basename(os.getcwd()))
    want = sys.argv[1:] or ["e1", "e2", "e3", "e4", "e5"]
    if "e1" in want:
        for key in SLOT_KEYS:
            for answers in ("before the move back", "after the move back"):
                for duty in ("s", "d") if key != "heat_pump_switch_entity" else ("-",):
                    show(f"E1 {key} {duty} answers {answers}", e1(key, duty, answers))
    if "e2" in want:
        for slow in ("select.pump_mode", "number.dhw_set", SILENT):
            show(f"E2 slow {slow}", e2(slow))
    if "e3" in want:
        for how in ("answers, still Off", "auto", "auto, then Off again", "reload"):
            show(f"E3 {how}", e3(how))
    if "e4" in want:
        for first, second, entity in (("vvc_pump_entity", "space_circulation_pump_entity", "switch.vvc"),
                                      ("mixing_valve_write_entity", "space_setpoint_entity", "number.water_set"),
                                      ("dhw_setpoint_entity", "space_setpoint_entity", "number.dhw_set")):
            for duty in ("s", "d", "sd", "ds", "-"):
                for order in ("off", "disable"):
                    show(f"E4 {first}={second}={entity} {duty} {order}", e4(first, second, entity, duty, order))
    if "e5" in want:
        for one, two in (("vvc_pump_entity", "space_circulation_pump_entity"), ("dhw_setpoint_entity", "space_setpoint_entity"),
                         ("mixing_valve_write_entity", "space_setpoint_entity")):
            for duty in "sd":
                for gone in ("first", "second"):
                    show(f"E5 {one}<->{two} {duty} {gone} away", e5(one, two, duty, gone))
