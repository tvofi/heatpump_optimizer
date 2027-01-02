"""The store migration, on stores another release wrote with its own tree.

  go.sh v12 p4_upgrade.py --old > old.v12.json          the older release's side: what the person had, what stands, the stores
  go.sh head p4_upgrade.py old.v12.json                 this tree sets up on them and leaves
Cells: night kind x select x curve kind x plan x how the old run ended x what the new one does first x exit.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
from collections import Counter
from rig import *
from homeassistant.helpers import storage

ENTITIES = (*WRITTEN.values(), *NIGHT, "mqtt:ecl110/displace/set", "mqtt:ecl110/command")
KINDS = {"offset": {}, "persistent": {"heat_curve_target_kind": "persistent", "heat_curve_persistent_min_dwell_minutes": 15}}
PLANS = ("s", "d", "b", "-", "x", "sd", "ds", "xd", "xs", "bd")
ROW = ("select.pump_mode", "number.dhw_set", SILENT, *NIGHT)


def narrow(hass, options):
    if options == "nospace":
        st = hass.states.get("select.pump_mode")
        st.attributes["options"] = [o for o in st.attributes["options"] if o != "Heating"]


async def old_run(night, options, kind, plan, end):
    """One or two passes of the older release; ``end``: crash, stop, off while the mode select is away, off with the power
    switch turned off by hand, off complete, a pass cut before the arbiter's record was saved."""
    hass, entry = plant(night, **KINDS[kind])
    narrow(hass, options)
    base = read(hass, ENTITIES)
    c = await start(hass, entry, plan[0] * 8, plan[0] != "-")
    gone = None
    for i, duty in enumerate(plan[1:]):
        if end == "cut":   # the process dies in the pass, after the calls and before the arbiter's record is saved
            gone = {k: v for k, v in storage._DISK.items() if "pump_duty" in k and f"_{entry.entry_id}_" in k}
        await run_pass(c, duty * 8, 17 + 15 * i, duty != "-")
        P._r11ar_settle(hass)
    if end == "cut":
        if gone is None:
            return None
        storage._DISK.update(gone)
    if end == "stop":
        await ha_stop_event(hass)
        P._r11ar_settle(hass)
    if end in ("off, select away", "off, tank away"):
        away = "select.pump_mode" if "select" in end else "number.dhw_set"
        shown = hass.states.get(away).state
        hass.states.get(away).state = "unavailable"
        await off(hass, entry)
        hass.states.get(away).state = shown
    if end == "off, switch off by hand":
        hass.states.get("switch.hp").state = "off"
        await off(hass, entry)
        hass.states.get("switch.hp").state = "off"
    if end == "off done":
        await off(hass, entry)
    return {"base": base, "held": read(hass, ENTITIES), "disk": small(storage._DISK, entry.entry_id), "versions": {k: storage._VERSIONS[k] for k in small(storage._DISK, entry.entry_id)},
            "id": entry.entry_id, "armed": [json.loads(v) for k, v in storage._DISK.items() if "off_restore" in k and f"_{entry.entry_id}_" in k]}


def small(disk, entry_id):
    return {k: v for k, v in disk.items() if f"_{entry_id}_" in k}


def put_back(disk, versions):
    storage._DISK.clear()
    storage._VERSIONS.clear()
    storage._DISK.update(disk)
    storage._VERSIONS.update(versions)


async def process(old_id, states, night, options, kind):
    hass, made = plant(night, **KINDS[kind])
    narrow(hass, options)
    for e, v in states.items():
        hass.states.get(e).state = v
    entry = FakeEntry(data=dict(made.data), entry_id=old_id)
    await ha_setup_entry(integ, hass, entry)
    calls = P._r11ar_settle(hass)
    await entry.runtime_data._legionella.async_load()
    return hass, entry, calls


async def new_run(rec, night, options, kind, plan, end, first, exit_):
    put_back(rec["disk"], rec["versions"])
    hass, entry, calls = await process(rec["id"], rec["held"], night, options, kind)
    duty = plan[-1]
    is_off = end.startswith("off")
    c = entry.runtime_data
    if is_off:
        c._mode = MODE_OFF
    if first == "again":      # the new release stops too, right after its setup saved the migrated record
        disk, versions = dict(storage._DISK), dict(storage._VERSIONS)
        now = read(hass, ENTITIES)
        put_back(disk, versions)
        hass, entry, more = await process(rec["id"], now, night, options, kind)
        calls += more
        c = entry.runtime_data
        if is_off:
            c._mode = MODE_OFF
    if first == "runs on" and not is_off:
        await run_pass(c, duty * 8, 50, duty != "-")
        calls += P._r11ar_settle(hass)
    if end == "off, switch off by hand":
        hass.states.get("switch.hp").state = "on"    # the person turns the pump on again
    if exit_ == "off":
        if is_off:
            await P._r11ar_cycle(c, 55, post=True)
            calls += P._r11ar_settle(hass)
        else:
            calls += await off(hass, entry)
    elif exit_ == "disable":
        entry.disabled_by = "user"
        await ha_unload_entry(integ, hass, entry)
        calls += P._r11ar_settle(hass)
    else:
        await ha_unload_entry(integ, hass, entry)
        calls += P._r11ar_settle(hass)
        await integ.async_remove_entry(hass, entry)
        calls += P._r11ar_settle(hass)
    after = read(hass, ENTITIES)
    want = {**rec["base"], **({"switch.hp": "on"} if "by hand" in end else {})}
    left = [(e, want[e], rec["held"][e], after[e]) for e in ENTITIES if norm(after[e]) != norm(want[e])]
    return left, Counter(P._r11ar_key(d) for _x, _s, d in calls)


def cells():
    for night in (None, "switch", "modbus"):
        for options in ("full", "nospace"):
            for kind in KINDS:
                for plan in PLANS:
                    for end in ("crash", "stop", "cut", "off, select away", "off, tank away", "off, switch off by hand", "off done"):
                        if kind == "persistent" and end not in ("crash", "stop"):
                            continue
                        yield night, options, kind, plan, end


if __name__ == "__main__":
    if "--old" in sys.argv:
        out = {}
        for cell in cells():
            rec = run(old_run(*cell))
            if rec is not None:
                out["|".join(map(str, cell))] = rec
        print(json.dumps({"tree": os.path.basename(os.getcwd()), "cells": out}))
        sys.exit(0)
    old = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), sys.argv[1])))
    print("tree", os.path.basename(os.getcwd()), "on the stores of", old["tree"], "cells", len(old["cells"]))
    n, by, shown, moved = 0, Counter(), Counter(), 0
    for name, rec in old["cells"].items():
        night, options, kind, plan, end = name.split("|")
        night = None if night == "None" else night
        moved += sum(norm(rec["held"][e]) != norm(rec["base"][e]) for e in ENTITIES)
        for first in ("runs on", "at once", "again"):
            for exit_ in ("off", "disable", "remove"):
                try:
                    left, _calls = run(new_run(rec, night, options, kind, plan, end, first, exit_))
                except Exception as err:  # noqa: BLE001
                    left = [("EXC", "", "", repr(err)[:200])]
                n += 1
                for e, want, held, after in left:
                    key = (e, end, first, exit_)
                    by[key] += 1
                    shown[(e, end)] += 1
                    if shown[(e, end)] <= 2:
                        print("  ", name, "|", first, "|", exit_, "|", e, "person", want, "stood", held, "after", after)
    print("SUMMARY of what stays displaced, by entity, end of the old run, first step, exit")
    for key, count in sorted(by.items(), key=lambda kv: (-kv[1], str(kv[0])))[:60]:
        print("   ", count, key)
    print("RESULT new runs", n, "displaced entities", sum(by.values()), "entities the old release had moved", moved)
