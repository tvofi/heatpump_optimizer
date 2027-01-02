"""A new install in auto: the first cycle has no plan, then the plan heats the tank only, Home Assistant restarts, and then
the exit. What a person had is compared with what stands after the exit. No pass is staged before the first cycle."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *
from p1_restart_written import SLOTS, disk, restart, leave
from p2_same_stands import rows, seed


def brief(calls):
    return [(s, (d or {}).get("entity_id"), (d or {}).get("option", (d or {}).get("value"))) for _x, s, d in calls][:12]


async def first(duty, options, how, again):
    hass, entry = plant("switch")
    seed(hass, options)
    base = read(hass, SLOTS)
    await ha_setup_entry(integ, hass, entry)
    c = entry.runtime_data
    P._r11ar_settle(hass)
    await c._legionella.async_load()
    c._mode = MODE_AUTO
    c._optimization_result = None
    c._current_action = {}
    P.learners_of(c).freq_map.recommend = lambda *_a, **_k: 45.0
    c._freq_last_write = None
    await P._r11ar_cycle(c, 1)
    one = brief(P._r11ar_settle(hass))
    for minute in (17, 18, 19, 32, 33, 47):
        await run_pass(c, duty * 8, minute)
        P._r11ar_settle(hass)
    ours = read(hass, SLOTS)
    hass, entry, _ = await restart(hass, entry)
    c = entry.runtime_data
    if again:
        await run_pass(c, duty * 8, 48)
        P._r11ar_settle(hass)
    await leave(hass, entry, how)
    after = read(hass, SLOTS)
    left = [(e, "person", base[e], "ours", ours[e], "after", after[e]) for e in SLOTS if norm(after[e]) != norm(base[e])]
    return one, left


async def main():
    total = 0
    for options in ("full", "nospace"):
        for duty in "ds":
            for how in ("off", "disable", "remove"):
                for again in (False, True):
                    one, left = await first(duty, options, how, again)
                    total += bool(left)
                    print("  ", options, duty, how, "a pass after the restart" if again else "no pass after it", left)
    print("   the first cycle wrote", one)
    print("RESULT cells left", total)


if __name__ == "__main__":
    print("tree", os.path.basename(os.getcwd()))
    run(main())
