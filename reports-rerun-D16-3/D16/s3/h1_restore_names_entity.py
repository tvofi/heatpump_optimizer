"""D16-s3-01. Metric: cells (written entity x option edit) where the entity the optimizer wrote still reads the
optimizer's value after the reload, one plan pass on the new config and an Off (count of cells).
Key: the entity's delivered state in the state machine against its reading before the first write.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4-vCPU cloud box. Run from the export root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h1_restore_names_entity.py [--perturb]
Expected: left_live=8 (of 30), left_gone=14 (of 30), null_same_entity=0, space_rule_r_left=0; exact. --perturb: left_live=0.
Hooks heatpump_optimizer.off_restore:async_arm / pump_arbiter:_release_row through the real setup and unload.
Perturbation: the unload hands the row back at once, on the config it was armed under (off_restore._KEEPS emptied).
left_live: the old entity answers throughout. left_gone: it is unavailable during the unload and back after."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *

PERTURB = "--perturb" in sys.argv


async def cell(key, edit, duties, on, gone):
    hass, entry = plant("switch")
    old = WRITTEN[key]
    base = hass.states.get(old).state
    await start(hass, entry, duties, on)
    st = hass.states.get(old)
    held = st.state
    if norm(held) == norm(base):
        return None  # not written on this step: nothing owed
    if gone:
        st.state = "unavailable"
    await ha_unload_entry(integ, hass, entry)
    P._r11ar_settle(hass)
    if gone:
        back = st.state = held
    if edit == "clear":
        entry.data.pop(key)
    elif edit == "swap":
        hass.states.set(old + "_b", FakeState(base, attributes=dict(st.attributes)))
        entry.data[key] = old + "_b"
    await ha_setup_entry(integ, hass, entry)
    P._r11ar_settle(hass)
    await run_pass(entry.runtime_data, duties, 20, on)
    P._r11ar_settle(hass)
    await off(hass, entry)
    after = hass.states.get(old).state
    return base, held, after, norm(after) != norm(base)


def sweep(edits, gone):
    out = {}
    for key in WRITTEN:
        for edit in edits:
            for duties, on in (("ssssssss", True), ("--------", False)):
                got = run(cell(key, edit, duties, on, gone))
                if got is not None:
                    out[key, edit, duties[0]] = got
    return out


if __name__ == "__main__":
    t = clocks()
    if PERTURB:
        off_restore._KEEPS.clear()
    live, null, gone = sweep(("swap", "clear"), False), sweep(("same",), False), sweep(("swap", "clear"), True)
    for name, cells in (("live", live), ("gone", gone)):
        for k, v in cells.items():
            if v[3]:
                print("  LEFT", name, *k, "before=%s held=%s after=%s" % v[:3])
    left = {k for k, v in live.items() if v[3]}
    print(f"RESULT left_live={len(left)} cells")
    print(f"RESULT cells_live={len(live)} cells")
    print(f"RESULT left_entities_live={len({k[0] for k in left})} entities")
    print(f"RESULT left_gone={sum(v[3] for v in gone.values())} cells")
    print(f"RESULT cells_gone={len(gone)} cells")
    print(f"RESULT null_same_entity={sum(v[3] for v in null.values())} cells")
    print(f"RESULT space_rule_r_left={sum(v[3] for k, v in [*live.items(), *gone.items()] if k[0] == 'space_setpoint_entity')} cells")
    tail(t)
