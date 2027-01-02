"""More edges of the ledger.
 G1 two restores at once over two entities their slots have left: how often each is written
 G2 a call that raises though the value arrived, then a restart, then the exit
 G3 a removal and a disable while a fault is latched, the alarm clearing later
 G4 a read-only mode sensor: the upgrade from a v12.0.0 store, then Off, eight days on
 G5 a house with none of the written entities: calls and stores over a day's passes, for a diff between two trees
 G6 an entity that is gone (deleted) at the exit, and one renamed while the optimizer held it, after a restart
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asyncio, hashlib, json
from rig import *
from homeassistant.helpers import storage
from p1_restart_written import SLOTS, disk, restart, leave
from p5_ledger_edges import away, reload, timers, show


async def g1(ticks=3):
    """The valve and the frequency away, both slots moved on; both answer; a cycle and the Off run at once."""
    hass, entry = plant(None)
    for e in ("number.valve", "number.freq"):
        st = hass.states.get(e)
        hass.states.set(e + "_b", FakeState(st.state, attributes=dict(st.attributes)))
    c = await start(hass, entry, "ssssssss", True)
    for e in ("number.valve", "number.freq"):
        away(hass, e)
    entry.data["mixing_valve_write_entity"] = "number.valve_b"
    entry.data["compressor_freq_entity"] = "number.freq_b"
    c, _ = await reload(hass, entry)
    for e in ("number.valve", "number.freq"):
        away(hass, e, False)
    real = hass.services.async_call

    async def slow(domain, service, data=None, **kw):
        for _ in range(ticks if "number.freq" in str(data) else 1):
            await asyncio.sleep(0)
        return await real(domain, service, data, **kw)
    hass.services.async_call = slow
    hass.services.calls.clear()
    cfg = c.effective_config
    await asyncio.gather(off_restore.async_cycle(hass, entry, cfg, False, False),
                         off_restore.async_restore(hass, entry, cfg, "mode_off"))
    calls = P._r11ar_settle(hass)
    return {e: n(calls, e) for e in ("number.valve", "number.freq")}, read(hass, ("number.valve", "number.freq"))


async def g2(first, then, options, exit_):
    """``first`` is the value to go back to, ``then``'s write raises but arrives, a restart, the exit."""
    from p2_same_stands import seed
    hass, entry = plant(None)
    seed(hass, options)
    base = read(hass, SLOTS)
    c = await start(hass, entry, first * 8, first != "-")
    real = hass.services.async_call

    async def raises(domain, service, data=None, **kw):
        out = await real(domain, service, data, **kw)
        if (data or {}).get("entity_id") in ("select.pump_mode", "number.dhw_set"):
            raise RuntimeError("timeout")
        return out
    hass.services.async_call = raises
    await run_pass(c, then * 8, 17, then != "-")
    P._r11ar_settle(hass)
    hass.services.async_call = real
    hass, entry, _ = await restart(hass, entry)
    before = read(hass, SLOTS)
    await leave(hass, entry, exit_)
    after = read(hass, SLOTS)
    return [(e, "person", base[e], "before", before[e], "after", after[e]) for e in SLOTS if norm(after[e]) != norm(base[e])]


async def g3(how):
    hass, entry = plant("switch", heat_pump_fault_entity="binary_sensor.fault")
    hass.states.set("binary_sensor.fault", FakeState("off"))
    base = read(hass, SLOTS)
    c = await start(hass, entry, "dddddddd", True)
    st = hass.states.get("binary_sensor.fault")
    st.state, st.last_changed = "on", T0 + timedelta(minutes=3)
    await run_pass(c, "dddddddd", 17, True)
    P._r11ar_settle(hass)
    if how == "disable":
        entry.disabled_by = "user"
    await ha_unload_entry(integ, hass, entry)
    P._r11ar_settle(hass)
    if how == "remove":
        await integ.async_remove_entry(hass, entry)
        P._r11ar_settle(hass)
    at = read(hass, SLOTS)
    st.state, st.last_changed = "off", T0 + timedelta(minutes=40)
    dt_util.freeze(T0 + timedelta(minutes=45))
    for delay, action, *_ in list(timers(hass)):
        await action(dt_util.utcnow())
    P._r11ar_settle(hass)
    later = read(hass, SLOTS)
    return [(e, base[e], "at the exit", at[e], "later", later[e]) for e in SLOTS if norm(at[e]) != norm(base[e]) or norm(later[e]) != norm(base[e])]


async def g4(domain):
    """A mode entity nothing can write: the v12 record names the row; this tree migrates it."""
    entity = f"{domain}.pump_mode"
    hass, entry = plant(None, heat_pump_mode_entity=entity)
    hass.states.set(entity, FakeState("Heating", attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]} if domain == "select" else {}))
    key = f"heatpump_optimizer_{entry.entry_id}_"
    storage._DISK[key + "off_restore"] = json.dumps({"armed": {"pump_arbiter_row": None}})
    storage._VERSIONS[key + "off_restore"] = 1
    storage._DISK[key + "pump_duty"] = json.dumps({"written": {"dhw_setpoint": [40.0, "2026-01-10T05:40:00+00:00"]}, "dropped": {}, "night_before": {}, "log": []})
    storage._VERSIONS[key + "pump_duty"] = 1
    hass.states.get("number.dhw_set").state = "40"
    await ha_setup_entry(integ, hass, entry)
    P._r11ar_settle(hass)
    c = entry.runtime_data
    await c._legionella.async_load()
    await off(hass, entry)
    tries = 0
    real = hass.services.async_call

    async def unknown(d, s, data=None, **kw):     # Home Assistant has no select_option for a sensor
        nonlocal tries
        if (data or {}).get("entity_id") == entity and d != domain or d not in ("select", "input_select", "number", "switch", "mqtt", "climate", "input_number"):
            tries += 1
            raise RuntimeError(f"Service {d}.{s} not found")
        return await real(d, s, data, **kw)
    hass.services.async_call = unknown
    for day in (1, 9):
        dt_util.freeze(T0 + timedelta(days=day))
        await off_restore.async_cycle(hass, entry, c.effective_config, True, False)
    return disk(entry, "off_restore"), "tries", tries, [str(i)[:150] for i in hass.issues if "hold_not" in str(i)], hass.states.get("number.dhw_set").state


async def g5():
    """None of the written entities: every call and every store after a day's passes, as one hash and a list of names."""
    gone = {k: "" for k in (*WRITTEN, "ecl110_displace_set_topic", "ecl110_command_topic")}
    gone.update(mixing_valve_mode="none", freq_control_mode="observe", dhw_disinfection_mode="off", pump_duty_mode="observe")
    hass, entry = plant(None, **gone)
    await ha_setup_entry(integ, hass, entry)
    c = entry.runtime_data
    await c._legionella.async_load()
    calls = []
    for i, duty in enumerate("sdb-xsd-"):
        await run_pass(c, duty * 8, 2 + 15 * i, duty != "-")
        calls += P._r11ar_settle(hass)
    calls += await off(hass, entry)
    await ha_unload_entry(integ, hass, entry)
    calls += P._r11ar_settle(hass)
    stores = {k.replace(entry.entry_id, "id"): v for k, v in storage._DISK.items() if f"_{entry.entry_id}_" in k}
    return [(s, (d or {}).get("entity_id")) for _x, s, d in calls], sorted((k, hashlib.sha1(v.encode()).hexdigest()[:10]) for k, v in stores.items()), len(timers(hass))


async def g6(how, restarted):
    hass, entry = plant(None)
    base = hass.states.get("number.valve").state
    c = await start(hass, entry, "ssssssss", True)
    await run_pass(c, "ssssssss", 17, True)
    P._r11ar_settle(hass)
    st = hass.states.get("number.valve")
    hass.states._states.pop("number.valve")
    if how == "renamed":
        hass.states.set("number.valve_new", FakeState(st.state, attributes=dict(st.attributes)))
        if restarted:
            hass, entry, _ = await restart(hass, entry)
            hass.states._states.pop("number.valve", None)
        entry.data["mixing_valve_write_entity"] = "number.valve_new"
        c, _ = await reload(hass, entry)
        await run_pass(c, "ssssssss", 32, True)
        P._r11ar_settle(hass)
        await off(hass, entry)
        return "person", base, "after Off", hass.states.get("number.valve_new").state
    await off(hass, entry)
    for day in (0, 8, 9):
        dt_util.freeze(T0 + timedelta(days=day, minutes=40))
        await off_restore.async_cycle(hass, entry, c.effective_config, True, False)
    return disk(entry, "off_restore"), [str(i)[:110] for i in hass.issues if "hold_not" in str(i)]


if __name__ == "__main__":
    import json
    print("tree", os.path.basename(os.getcwd()))
    want = sys.argv[1:] or ["g1", "g2", "g3", "g4", "g5", "g6"]
    if "g1" in want:
        for ticks in (1, 3, 40):
            show(f"G1 the frequency takes {ticks}", g1(ticks))
    if "g2" in want:
        for options in ("full", "nospace"):
            for then in "ds":
                for exit_ in ("off", "disable"):
                    show(f"G2 x->{then} {options} {exit_}", g2("x", then, options, exit_))
    if "g3" in want:
        for how in ("disable", "unload", "remove"):
            show(f"G3 {how}", g3(how))
    if "g4" in want:
        for domain in ("sensor", "select"):
            show(f"G4 {domain}", g4(domain))
    if "g5" in want:
        show("G5", g5())
    if "g6" in want:
        show("G6 deleted", g6("deleted", False))
        for restarted in (False, True):
            show(f"G6 renamed restarted={restarted}", g6("renamed", restarted))
