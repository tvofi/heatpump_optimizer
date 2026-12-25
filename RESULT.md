VERDICT: FAIL
Reason: the run finished (rc 0) but reports 56 of 57 committed fixtures differing in value from the committed files (35919 leaves). The output names a count, not the fixtures. The brief's wanted state is "no fixture differs", so this is a FAIL under the stated rule.

Scope of what this run shows: on this box, the head 1a1ffae66528975692628821187f5be7e50d9f2c computes the same values as its baseline ea04090baf0e5daf1ed5191b798da408c86ed946, byte-identical for every non-may-drift scenario that the tool marks "ok", and "did not move" for the 6 may-drift scenarios. The tool states it does not fail on the committed-file differences, because float-bearing fixtures can only be recorded in the canonical environment. So the gap is between this box and the committed fixtures, not between the head and its baseline.

Command: PYTHONPATH=tests/hastub python3 tests/env_drift.py --all ea04090baf0e5daf1ed5191b798da408c86ed946
Head: 1a1ffae66528975692628821187f5be7e50d9f2c (detached checkout, checked out cleanly)
Command rc: 0
Python: 3.14.7
numpy: 2.5.5
Tool summary lines:
  NO UNCLAIMED DRIFT: 57 scenario(s) checked against ea04090baf0e5daf1ed5191b798da408c86ed946
  NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes
  values (reported, never failed): 56 fixture(s), 35919 leaf/leaves differ from the committed files in value alone.
Differing fixtures: the tool names none individually. Its per-fixture lines say "byte-identical to ea04090... here" (the baseline) for the ok ones, and "did not move here" for the 6 may-drift ones: capacity_tariff_15min, confidence_margins, cycling_cost, direct_flow_carnot, flat_prices, fuse_guard, narrow_band, precip_snow, shoulder (9 may-drift lines in the log).

Unread caveat: the brief said to read the list of differing fixtures. The output has no such list, only the count above. The full log is published alongside as d2.log.
Log: d2.log in this ref (host paths replaced).
