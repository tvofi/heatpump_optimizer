# RESULT: ciproxy-batchd-0b8e18b7-dhw-model

VERDICT: FAIL

head=0b8e18b7f78343829731034c3a0913feca3e3bd9
features_dhw rc=0 seconds=95
features_model rc=1 seconds=167

features_dhw: ALL 97 FEATURE CHECKS (DHW SEAM) PASSED; ok count 97; FAIL lines: none.

features_model: 2 of 658 FEATURE CHECKS (MODEL SEAM) FAILED; ok count 694. FAIL lines:

    |   FAIL the census drives exactly the readers the AST enumerates (no reader undriven, no driver stale)  [[('thermal_model', '_space_net_kw')]]
    |   ok   every reader equals the unset option at 20 °C and moves the physical way in an 8 °C room (or is inert)
    | 
    | -- the buffer's room follows an optional sensor, the number its fallback (R11-D12-tank-ambient-entity)

    |   FAIL D2-s2-04 null: with no outlet entered the tank passes 55 C, bit for bit the walk of one it never reaches
    |   ok   D2-s2-04: with a fire burning the batch twin still walks the scalar step's tank
    |   ok   D2-s2-04: a wood fire still heats a shared tank past the pump's outlet, and the pump then adds nothing to it
    |   ok   D2-s2-04, joined tanks at or over the outlet: the pump never leaves the buffer colder than with it off while less crosses than it makes, nor hotter than it started

Cause of the two model FAILs not established in this run (regression or environment-dependent unknown).
Full logs beside this file: ciproxy-batchd-0b8e18b7-features_dhw.log, ciproxy-batchd-0b8e18b7-features_model.log (host paths replaced with <repo>/<home>).
