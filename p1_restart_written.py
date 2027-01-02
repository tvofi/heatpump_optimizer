"""C1: the plan's duty stands on the pump, Home Assistant restarts (no unload), the person turns Off / disables / removes.
C2: the last write of the slot failed (the service raised) and then Off."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *
from homeassistant.helpers import storage
import json
SLOTS = ("select.pump_mode", "number.dhw_set", "number.water_set", SILENT, *NIGHT, "switch.hp", "number.freq", "number.valve", "switch.vvc", SPACE_PUMP, "number.offset")


def disk(entry, what):
    for k, v in storage._DISK.items():
        if entry.entry_id in k and what in k:
            return json.loads(v)


async def restart(hass, entry, over=None):
    """HA stops (no unload), a new process: same stores, same entities' states, a new entry object."""
    await ha_stop_event(hass)
    P._r11ar_settle(hass)
    hass2, _made = plant(None)
    for e, s in hass.states._states.items():
        hass2.states._states[e] = s
    entry2 = FakeEntry(data={**entry.data, **(over or {})}, entry_id=entry.entry_id)
    await ha_setup_entry(integ, hass2, entry2)
    calls = P._r11ar_settle(hass2)
    await entry2.runtime_data._legionella.async_load()
    return hass2, entry2, calls


async def leave(hass, entry, exit_):
    if exit_ == "off":
        await off(hass, entry)
    elif exit_ == "disable":
        entry.disabled_by = "user"
        await ha_unload_entry(integ, hass, entry)
        P._r11ar_settle(hass)
    else:
        await ha_unload_entry(integ, hass, entry)
        P._r11ar_settle(hass)
        await integ.async_remove_entry(hass, entry)
        P._r11ar_settle(hass)


async def c1(night, first, then, exit_):
    hass, entry = plant(night)
    base = read(hass, SLOTS)
    c = await start(hass, entry, first * 8, first != "-", minute=2)
    await run_pass(c, then * 8, 17, then != "-")
    P._r11ar_settle(hass)
    hass, entry, _ = await restart(hass, entry)
    c = entry.runtime_data
    await run_pass(c, then * 8, 18, then != "-")      # the plan runs on, the same duty
    P._r11ar_settle(hass)
    before = read(hass, SLOTS)
    await leave(hass, entry, exit_)
    after = read(hass, SLOTS)
    return [(e, "person", base[e], "before exit", before[e], "after", after[e]) for e in SLOTS if norm(after[e]) != norm(base[e])]


async def c2(night, first, then, back, victim):
    """first, then `then` land; the move to `back` fails at the device; Off right after, the device answering again."""
    hass, entry = plant(night)
    base = read(hass, SLOTS)
    c = await start(hass, entry, first * 8, first != "-", minute=2)
    await run_pass(c, then * 8, 17, then != "-")
    P._r11ar_settle(hass)
    real = hass.services.async_call

    async def broken(domain, service, data=None, **kw):
        if (data or {}).get("entity_id") == victim:
            raise RuntimeError("timeout")
        return await real(domain, service, data, **kw)
    hass.services.async_call = broken
    await run_pass(c, back * 8, 32, back != "-")
    P._r11ar_settle(hass)
    hass.services.async_call = real
    before = read(hass, SLOTS)
    await off(hass, entry)
    after = read(hass, SLOTS)
    return [(e, "person", base[e], "before off", before[e], "after", after[e]) for e in SLOTS if norm(after[e]) != norm(base[e])]

if __name__ == "__main__":
    print("tree", os.path.basename(os.getcwd()))
    n1 = n2 = 0
    for night in (None, "switch", "modbus"):
        for first, then in (("b", "d"), ("s", "d"), ("-", "d"), ("b", "s"), ("d", "s"), ("d", "-"), ("s", "-")):
            for ex in ("off", "disable", "remove"):
                try:
                    left = run(c1(night, first, then, ex))
                except Exception as e:  # noqa: BLE001
                    left = [("EXC", repr(e))]
                if left:
                    n1 += len(left)
                    print(" C1", night, first, "->", then, ex, left)
    for first, then, back in (("s", "d", "b"), ("b", "d", "b"), ("-", "d", "-"), ("s", "d", "-"), ("d", "s", "b")):
        for victim in ("select.pump_mode", "number.dhw_set", "number.water_set"):
            try:
                left = run(c2(None, first, then, back, victim))
            except Exception as e:  # noqa: BLE001
                left = [("EXC", repr(e))]
            if left:
                n2 += len(left)
                print(" C2", first, then, back, victim, left)
    print("RESULT c1_left", n1, "c2_left", n2)
