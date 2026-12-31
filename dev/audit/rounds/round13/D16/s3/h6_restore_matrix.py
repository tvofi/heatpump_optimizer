"""D16.M6 evidence. Metrics: over trigger x plan step x night arm, written entities not back at their reading before the
first write (not_back), and restore writes beyond one per entity (extra_writes).
Key: each entity's delivered state, and the service calls it receives from the let-go on.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4-vCPU cloud box. Run from the export root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h6_restore_matrix.py [--perturb]
Expected: not_back=0, extra_writes=0, moved_min>=8; exact. --perturb: not_back>0.
Hooks heatpump_optimizer.off_restore:async_restore, pump_arbiter:_return_own, circulation:command, legionella's
release. Perturbation: _return_own writes nothing (pump_arbiter._return_own replaced), so the silent switch and the night registers stay.
C1: the silent switch, the four GCHV night registers and the space circulation pump are among the entities."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *

ENTITIES = (*WRITTEN.values(), *NIGHT, "mqtt:ecl110/displace/set", "mqtt:ecl110/command")
TRIGGERS = ("off", "disable", "remove", "unload-expire", "observe", "duty-off", "restart-off")
if "--perturb" in sys.argv:
    async def _nothing(coord, inp, now):
        return True
    pump_arbiter._return_own = _nothing


async def cell(night, trigger, duties):
    hass, entry = plant(night)
    base, warm = read(hass, ENTITIES), duties[0] == "w"
    duties = "-" * 8 if warm else duties
    if warm:  # 12 degC outside and no displace: the only step the space circulation pump is switched off on
        hass.states.get("sensor.outdoor").state = "12.0"
    if duties[0] == "m":
        hass.states.get("sensor.dhw").state = "20.0"
    c = await start(hass, entry, duties, duties[0] != "-", disinfect=duties[0] == "d")
    if warm:
        c._current_action = {"heat_pump_on": False, "displace_value": 0.0, "valve_target": 18.0}
        await P._r11ar_cycle(c, 3)
        P._r11ar_settle(hass)
    held = read(hass, ENTITIES)
    moved = [e for e in ENTITIES if norm(held[e]) != norm(base[e])]
    calls = []
    if trigger == "off":
        calls += await off(hass, entry)
    elif trigger == "restart-off":
        entry = FakeEntry(data=dict(entry.data), entry_id=entry.entry_id)
        await ha_setup_entry(integ, hass, entry)
        P._r11ar_settle(hass)
        await entry.runtime_data._legionella.async_load()  # the store load the coordinator spawns; the stub drops it
        calls += await off(hass, entry)
    else:
        if trigger in ("disable", "remove"):
            entry.disabled_by = "user" if trigger == "disable" else None
        await ha_unload_entry(integ, hass, entry)
        calls += P._r11ar_settle(hass)
        if trigger == "remove":
            await integ.async_remove_entry(hass, entry)
        elif trigger == "unload-expire":
            for delay, action in list(getattr(hass, "timers", [])):
                if delay == off_restore.UNLOAD_GRACE_S:
                    await action(T0)
        elif trigger in ("observe", "duty-off"):
            entry.data["pump_duty_mode"] = "observe" if trigger == "observe" else "off"
            await ha_setup_entry(integ, hass, entry)
        calls += P._r11ar_settle(hass)
    after = read(hass, ENTITIES)
    return (moved, [(e, base[e], held[e], after[e]) for e in moved if norm(after[e]) != norm(base[e])],
            [(e, n(calls, e)) for e in moved if n(calls, e) > 1])


if __name__ == "__main__":
    t = clocks()
    seen, bad, extra, fewest = set(), 0, 0, 99
    for night in ("switch", "modbus"):
        for trigger in TRIGGERS:
            for duties in ("ssssssss", "dddddddd", "bbbbbbbb", "--------", "wwwwwwww", "mmmmmmmm", "ffffffff", "xxxxxxxx"):
                moved, left, many = run(cell(night, trigger, duties))
                seen |= set(moved)
                bad, extra, fewest = bad + len(left), extra + len(many), min(fewest, len(moved))
                if left or many:
                    print("  ", night, trigger, duties[0], "left", left, "written more than once", many)
    print(f"RESULT not_back={bad} entities")
    print(f"RESULT extra_writes={extra} entities")
    print(f"RESULT cells={2 * len(TRIGGERS) * 8} cells")
    print(f"RESULT moved_min={fewest} entities")
    print(f"RESULT entities_moved={len(seen)} of {len(ENTITIES)}: {' '.join(sorted(seen))}")
    tail(t)
