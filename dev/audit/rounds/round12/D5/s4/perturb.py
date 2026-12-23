#!/usr/bin/env python3
"""D5-s4 perturbation arm: one in-memory production edit per file, under which one false unit of that file becomes true.

Metric: contradicted_<file> = units of the file whose recorded contradiction the comment-free production code still shows.
Count key: the production code's own text and values, never the comment.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/perturb.py [FILE]
Expected: after = before - 1 for every file, exact. Baseline: 3b7bae2f984d. Machine: Linux x86_64, 4 vCPU.
"""
import logging, os, sys, time, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe
from battery import load
from cells import FILES

CARD = "www/heatpump-optimizer-card.js"
# cell -> (unit, edited production file, old text, new text, what the edit does)
EDITS = {
    CARD: ("a3603439aa", CARD, 'if (ev.key === "Escape") {\n      if (!ed.kbConnectFrom) return;', 'if (ev.key === "F13") {\n      if (!ed.kbConnectFrom) return;', "drop the Escape gesture that disarms a pending pipe"),
    "quiet_windows.py": ("8a30d85c75", "setpoint_check.py", "silent_unenforceable(config, hass.states.get),", "limits.silent_dropped,", "drive the repair issue from silent_dropped"),
    "room_history.py": ("0f70141a8b", "room_history.py", "if v is not None and outdoor[i] is not None]", "if v is not None and outdoor[i] is not None and call[i] is not None]", "make _step_pairs filter on the calling share"),
    "room_record.py": ("c8591834bc", "room_record.py", "SAVE_EVERY_ROWS = 12", "SAVE_EVERY_ROWS = 12\nSTOP_EVENT = EVENT_HOMEASSISTANT_STOP", "flush on the Home Assistant stop event"),
    "scenario_offer.py": ("f90f6b85ce", "scenario_offer.py", "        if cfg.scenario_savings_enabled:", "        if not cfg.scenario_savings_enabled:", "offer only to an opted-in entry"),
    "optimizer.py": ("333437fa3b", "optimizer.py", "held.wood_tank_temperature = _NO_WOOD_TANK_C", "pass", "keep the measured wood tank temperature"),
    "services.py": ("8e612db0a5", CARD, "target_temp: draft.comfort,", "...(draft.dragged === \"comfort\" ? { target_temp: draft.comfort } : {}),", "send only the dragged field"),
    "payload.py": ("a631a97a13", "heat_curve.py", "def ecl110_legacy_payload(", "def _ecl110_legacy_payload(", "restore the builder's old name"),
    "store.py": ("717c8a176a", "room_record.py", "raw = await rec.store.async_load()", "raw = await load_mapping(rec.store)", "route the room record's restore through load_mapping"),
    "valve_store.py": ("4688c77f7b", "thermal_model.py", "ua_rad, ua_floor = two_zone_uas(p)", "ua_rad, ua_floor = (p.radiator_power_fraction * power / dt, (1 - p.radiator_power_fraction) * power / dt)", "write the expressions out again"),
    "sysid.py": ("43e8a6f857", "sysid.py", "+ _slab_drift_bias_halfwidth(\n            best_x", "+ _unused(\n            best_x", "drop the drift bias from the noise half-width"),
    "thermal_model.py": ("d674e77b31", "dhw_planner.py", "max_lead_hours = self.model.dhw_hold_hours()", "max_lead_hours = float(n_steps)", "drop the lead-time cap"),
    "topology.py": ("badeaf6134", "topology.py", '"label": labels.get(key, key),\n            "sek_per_month"', '"label": _slot_labels(p, {})[key],\n            "sek_per_month"', "label the sensor gaps from _slot_labels"),
    "off_restore.py": ("14534fdcbb", "circulation.py", "write_unread=True,", "write_unread=False,", "no consumer writes an unread entity"),
    "mixing_valve.py": ("1a4778403b", "thermal_model.py", "q_rad_from_buf = mixing_valve.emitter_delivery(\n        mix_temp=t_mix, zone_temp=T_upper, ua=ua_rad\n    ) * emitter_factor", "q_rad_from_buf = rad_fraction * thermal_power", "hard-wire the valved tank draw to the pump's output"),
    "narrative.py": ("e350acb042", "narrative.py", "if reason not in ZERO_ENERGY_REASONS and", 'if reason not in ("idle", "pump_mode") and', "exempt only the two named reasons"),
    "pump_signals.py": ("e1468a1155", "pump_arbiter.py", '(inp.disinfecting or pump_signals.own_charge(\n        _reader(inp.hass, inp.config), getattr(inp.params, "dhw_enabled", True)))', "inp.disinfecting", "never write a hot-water mode for a charge the pump runs itself"),
    "setup_slots.py": ("5d2e80c391", CARD, "topo.slots.filter((s) => normPlace(s.place) === place)", 'topo.slots.filter((s) => normPlace(s.place) === place || place === "elsewhere")', "give unknown places an elsewhere group"),
}

def main():
    warnings.simplefilter("ignore"); logging.disable(logging.CRITICAL)
    t0, rows, bad = (time.process_time(), time.thread_time()), load(), 0
    for cell, (unit, target, old, new, why) in EDITS.items():
        if len(sys.argv) > 1 and not cell.endswith(sys.argv[1]): continue
        path = next(f for f in FILES if f.endswith("/" + cell))
        mine = [r for r in rows.values() if r["u"].split("#")[0] == path and r["v"] in ("false", "stale")]
        holds = lambda: {r["u"].split("#")[1] for r in mine if probe.evaluate(path, r["x"]) is True}
        before = holds()
        probe.EDITS[probe._p(target)] = (old, new); probe.reset()
        try:
            after = holds()
        finally:
            probe.EDITS.clear(); probe.reset()
        ok = before - after == {unit} and not after - before
        bad += not ok
        name = os.path.basename(cell)
        print(f"RESULT contradicted_{name}={len(before)} units\nRESULT contradicted_{name}_perturbed={len(after)} units   ({'ok' if ok else 'UNEXPECTED ' + str(before - after)}: {why})", flush=True)
    a, b = time.process_time() - t0[0], time.thread_time() - t0[1]
    print(f"RESULT unexpected={bad} files\nRESULT thread_factor={a / b:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
    return bad

if __name__ == "__main__":
    sys.exit(main())
