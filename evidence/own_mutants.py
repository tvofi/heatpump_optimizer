"""Reviewer's own mutants (not the fixer's list), driven by the fixer harness's runner."""
import importlib.util, sys
spec = importlib.util.spec_from_file_location("h", "dev/audit/harnesses/r11_owner_fault_hold_mutants.py")
h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
h.M = [
 ("R1 latch identity not recorded", "fault_hold.py", "    latch.entity, latch.hass = reading.entity_id, hass\n", ""),
 ("R2 holding never set", "fault_hold.py", "    latch.holding = on\n    return on\n", "    return on\n"),
 ("R3 verdict frost before fault", "duty_ledger.py", '    if row.get("faulted"):', '    if row.get("faulted") and not row.get("frost"):'),
 ("R4 cutoff frost asked first", "early_cutoff.py", "    if fault_hold.consult(wiring.entry, inp, now):", "    if not wiring.frost_off() and fault_hold.consult(wiring.entry, inp, now):"),
 ("R5 consult only in control", "pump_arbiter.py", "faulted = fault_hold.consult(coord.entry, inp, now)", "faulted = fault_hold.held(coord.entry)"),
 ("R6 fault_stands space_before kept + retry kept", "pump_arbiter.py", "    if faulted:\n        held.space_before = None\n", "    if False:\n        held.space_before = None\n"),
 ("R7 observe faulted dropped at row open", "duty_ledger.py", 'row["faulted"] = row["faulted"] or faulted', 'row["faulted"] = row["faulted"]'),
 ("R8 gate passes ON only when not consulted", "fault_hold.py", "    if value is not False or not consult(entry, inp):", "    if value is True or not consult(entry, inp):"),
]
sys.exit(h.main(["HEAD"]))
