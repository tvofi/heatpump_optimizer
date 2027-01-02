"""Plain cells for what the walks and the reading pointed at.
  go.sh <tree> p9_cells.py [k1 k2 ...]
k1 a write of a slot raises though the device took it; the passes go on; then Off: the person's value or ours?
k2 a house with the mode and the tank only: the second write raises though it arrived, a crash, a new process, the exit
k3 an on/off pump under a new name that stands off while the old one is gone: what does Off do to it?
k4 what the repair tells the owner of a house in degrees Fahrenheit
k5 saves of the hold record over a day of quarter-hour passes
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *
from p1_restart_written import disk
from homeassistant.helpers import storage


def wrap(hass, lies):
    real = hass.services.async_call

    async def call(domain, service, data=None, **kw):
        out = await real(domain, service, data, **kw)
        if (data or {}).get("entity_id") in lies:
            raise RuntimeError("timeout")
        return out
    hass.services.async_call = call


ALL = [e for e in WRITTEN.values() if e != "switch.dis"]


async def k1(entity, first, second, third, kind):
    hass, entry = plant("switch", heat_curve_target_kind=kind, **({"heat_curve_persistent_min_dwell_minutes": 15} if kind == "persistent" else {}))
    lies = set()
    wrap(hass, lies)
    base = read(hass, ALL)
    c = await start(hass, entry, first * 200, True)
    at1 = read(hass, ALL)[entity]
    lies.add(entity)
    await run_pass(c, second * 200 if second != "x" else "x" * 8, 32, True)
    P._r11ar_settle(hass)
    at2 = read(hass, ALL)[entity]
    lies.clear()
    for m in (47, 62, 92):
        await run_pass(c, third * 200 if third != "x" else "x" * 8, m, True)
        P._r11ar_settle(hass)
    at3 = read(hass, ALL)[entity]
    await c.async_set_mode(MODE_OFF, refresh=False)
    P._r11ar_settle(hass)
    for m in (107, 122):
        await P._r11ar_cycle(c, m, post=True)
        P._r11ar_settle(hass)
    after = read(hass, ALL)[entity]
    return ("person", base[entity], "written", at1, "raised", at2, "then", at3, "after Off", after, "OURS" if norm(after) != norm(base[entity]) else "ok")


REST = {k: "" for k in ("space_setpoint_entity", "heat_pump_switch_entity", "compressor_freq_entity", "mixing_valve_write_entity", "vvc_pump_entity",
                        "space_circulation_pump_entity", "heat_curve_displace_entity", "dhw_disinfection_switch_entity")}


async def k2(duties, how, space):
    over = dict(REST, freq_control_mode="observe", mixing_valve_mode="manual", ecl110_displace_set_topic="", ecl110_command_topic="", dhw_disinfection_mode="off")
    if space:
        over.pop("space_setpoint_entity")
    hass, entry = plant(None, **over)
    lies = set()
    wrap(hass, lies)
    ents = ("select.pump_mode", "number.dhw_set", "number.water_set")
    base = read(hass, ents)
    c = await start(hass, entry, duties[0] * (200 if duties[0] != "x" else 8), duties[0] != "-")
    lies.update(ents)
    await run_pass(c, duties[1] * (200 if duties[1] != "x" else 8), 32, duties[1] != "-")
    P._r11ar_settle(hass)
    lies.clear()
    moved = {e: v for e, v in read(hass, ents).items() if norm(v) != norm(base[e])}
    # the process dies here; the devices stay as they are
    hass2, _ = plant(None, **over)
    for e in hass.states.keys():
        hass2.states._states[e] = hass.states.get(e)
    entry2 = FakeEntry(data=dict(entry.data), entry_id=entry.entry_id)
    dt_util.freeze(T0 + timedelta(minutes=33))
    await ha_setup_entry(integ, hass2, entry2)
    P._r11ar_settle(hass2)
    if how == "off":
        await off(hass2, entry2)
    else:
        entry2.disabled_by = "user" if how == "disable" else None
        await ha_unload_entry(integ, hass2, entry2)
        P._r11ar_settle(hass2)
        if how == "remove":
            await integ.async_remove_entry(hass2, entry2)
            P._r11ar_settle(hass2)
    now = read(hass2, ents)
    return moved, [(e, base[e], now[e]) for e in ents if norm(now[e]) != norm(base[e])]


async def k3(new_reads):
    hass, entry = plant(None)
    hass.states.set("switch.vvc", FakeState("on"))
    c = await start(hass, entry, "s" * 200, True)
    wrote = read(hass, ("switch.vvc",))
    del hass.states._states["switch.vvc"]                       # the old plug is gone, a new one takes its place
    hass.states.set("switch.newplug", FakeState(new_reads))
    entry.data["vvc_pump_entity"] = "switch.newplug"
    await ha_unload_entry(integ, hass, entry)
    await ha_setup_entry(integ, hass, entry)
    P._r11ar_settle(hass)
    c = entry.runtime_data
    await c._legionella.async_load()
    await run_pass(c, "s" * 200, 47, True)
    P._r11ar_settle(hass)
    mid = hass.states.get("switch.newplug").state
    await off(hass, entry)
    return wrote, ("new plug found", new_reads, "in the plan", mid, "after Off", hass.states.get("switch.newplug").state)


async def k4():
    hass, entry = plant(None)
    for e, v, lo, hi in (("number.water_set", "113", 77, 145), ("number.dhw_set", "122", 104, 145)):
        hass.states.set(e, FakeState(v, unit="°F", attributes={"min": lo, "max": hi}))
    hass.states.set("number.water_new", FakeState("113", unit="°F", attributes={"min": 77, "max": 145}))
    hass.states.set("number.dhw_new", FakeState("122", unit="°F", attributes={"min": 104, "max": 145}))
    c = await start(hass, entry, "s" * 200, True)
    wrote = read(hass, ("number.water_set", "number.dhw_set"))
    for e in wrote:
        hass.states.get(e).state = "unavailable"
    entry.data.update(space_setpoint_entity="number.water_new", dhw_setpoint_entity="number.dhw_new")
    await ha_unload_entry(integ, hass, entry)
    await ha_setup_entry(integ, hass, entry)
    c = entry.runtime_data
    await c._legionella.async_load()
    for day in (0, 1, 8, 9):
        await run_pass(c, "s" * 200, 47 + day * 1440, True)
        P._r11ar_settle(hass)
    return wrote, [str(i)[:420] for i in hass.issues if "hold_not" in str(i)], disk(entry, "off_restore")


async def k5():
    hass, entry = plant("switch")
    c = await start(hass, entry, "s" * 200, True)
    key = f"heatpump_optimizer_{entry.entry_id}_"
    before, writes = dict(storage.SAVE_COUNTS), 0
    for i in range(96):
        duty = "sdb-"[(i // 4) % 4]
        await run_pass(c, duty * 200, 17 + 15 * i, duty != "-")
        writes += len(P._r11ar_settle(hass))
    return writes, {k[len(key):]: v - before.get(k, 0) for k, v in storage.SAVE_COUNTS.items() if k.startswith(key) and v != before.get(k, 0)}


if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if a.startswith("k")] or ["k1", "k2", "k3", "k4", "k5"]
    print("tree", os.path.basename(os.getcwd()))
    if "k1" in want:
        for kind in ("offset", "persistent"):
            for entity in (["number.water_set", "number.dhw_set", "number.valve", "number.freq", "select.pump_mode", "number.offset"] if kind == "offset" else ["number.offset"]):
                for f, s, t in (("s", "d", "s"), ("d", "s", "d"), ("s", "x", "s"), ("d", "x", "s")):
                    r = run(k1(entity, f, s, t, kind))
                    if r[-1] != "ok" or kind == "persistent" and f == "s":
                        print("   K1", kind, entity, f + s + t, r)
    if "k2" in want:
        for space in (False, True):
            for d in ("xd", "xs", "x-", "sd", "ds", "s-", "-d", "-x", "dx", "sx"):
                for how in ("off", "disable", "remove"):
                    moved, left = run(k2(d, how, space))
                    if left:
                        print("   K2", "with the space set-point" if space else "mode and tank only", d, how, "moved", moved, "LEFT", left)
        print("   K2 done")
    if "k3" in want:
        for r in ("off", "on"):
            print("   K3", run(k3(r)))
    if "k4" in want:
        print("   K4", run(k4()))
    if "k5" in want:
        print("   K5 writes sent, saves", run(k5()))
