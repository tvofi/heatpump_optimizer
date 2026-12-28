Fix review: merge 4e050f7ee39f907de116e1651479673e0aa5ae06

Job: r12-post1500-rev-and-ci-batch-i2-r8-local (CT 121)
Target: handoff/r12-batch-i2-r8 @ 4e050f7ee39f907de116e1651479673e0aa5ae06
Prior: handoff/r12-batch-i2-r7 @ 21c033c7f2bee6c3894b23543dc502eec4aaa3b3 (rev-batch-i2-r7-931e0106)
Stack note: merges origin/main (2386678fec11) into Batch I-2 r7 (stacked on D2 #4952 / Batch Q-AG r4 / Batch P r3)

## Merge conflict resolution audit (r7 -> r8)
- `git merge-tree --write-tree origin/main HEAD`: PASS (rc=0, `LEDGER-MERGE: resolved tests/closures.json`, tree `e9fe5af9b042885f9bfaf1183e3ce9d4fea22dbf`)
- `tests/features_inputs.py`: clean union of both sides; retains all r7 checks vs `2386678fec11` and retains all 228 lines from `origin/main` (`setpoint_check._return_shared` + `N-missing-unit-scale` checks).
- `custom_components/heatpump_optimizer/setpoint_check.py`: identical to `2386678fec11` (no duplicate `_return_shared` in `setup_check.py`).
- `tests/mutation_ledger/killed_by/setpoint_check.py/_return_shared.CMP_BOUND.7807a8cf.json`: pinned to `tests/features_inputs.py` (`a buffer store of exactly the smallest volume that counts`).
- `VERSION`, `manifest.json`, `RELEASE_NOTES.md`: untouched vs `2386678fec11` (rc=0).

## Executed checks (CT 121, `<venv-ci>`, detached `/tmp/wt-rev-batch-i2-r8`)
- `tests/features_inputs.py`: PASS (rc=0, `ALL 392 FEATURE CHECKS (inputs) PASSED`) — `ev/features_inputs.log`
- `tests/guard_pins.py`: PASS (rc=0, `ALL 667 GUARD PIN CHECKS PASSED`) — `ev/guard_pins.log`
- `tests/structure.py`: PASS (rc=0, `STRUCTURE RATCHET PASSED`, 0 raises) — `ev/structure.log`
- `tests/closure.py no-copies`: PASS (rc=0) — `ev/closure_no_copies.log`
- `dev/audit/harnesses/r11_inputs_freshness_current_weather.py`: PASS (rc=0, `h0_match=1`, `wind_mismatch_hours=0`, `outdoor_sibling_mismatch_hours=0`, `booked_planned_wind_h30=40.0 m/s`) — `ev/harness_current_weather.log`
- `tests/closure.py selftest`: NOTE/FAIL (rc=1, 1 of 137) — pre-existing on `origin/main` (`3af4ce039c` added a second `--diff "${{ steps.covkey.outputs.restore_base }}"` in `.github/workflows/tests.yml:1031-1032`, breaking `pinned_expr` single-hit assertion at `tests/closure.py:4227`). Batch I-2 r8 does not touch `.github/workflows/tests.yml`. — `ev/closure_selftest.log`
- `tests/mutation_table.py --scope changed --base 21c033c7f2 --max 0`: NOTE/FAIL (rc=1) — 0 `ADDED UNPINNED` between r7 and r8, 0 in `setpoint_check.py`; global ledger ratchet `1173 unpinned site(s) against max_unpinned_sites=779` (stack-inherited from D2 #4952 / Batch Q-AG / Batch P / nzone beneath r7; see `ev/mutation_table.log` vs `2386678fec11`). — `ev/mutation_table_vs_r7.log`, `ev/mutation_table.log`
- `dev/audit/harnesses/r11_inputs_freshness_outdoor_companion.py`: NOTE (rc=1) — stale R11 rig (`dev/audit/rounds/round11/D17/s2/rig.py:117` asserts `step_id == "user_sensors"`, R12 flow opens `price_tibber`). — `ev/harness_outdoor_companion.log`

## Notes / Carries
- All r7 blockers resolved: `tests/features_inputs.py` merge conflict resolved cleanly and `tests/guard_pins.py` passes (667/667) on CT 121.
- Carry: `origin/main` `.github/workflows/tests.yml` vs `tests/closure.py:4227` selftest pin (`3af4ce039c`).
- Carry: stack-level `mutation_table.py` ratchet (`1173 > 779`, 883 `ADDED UNPINNED` across `optimizer.py`, `setup_check.py`, `zone_solver.py`, etc. vs `2386678fec11`; 0 in `setpoint_check.py`).
- Carry: stale R11 rig `dev/audit/rounds/round11/D17/s2/rig.py:117` (`user_sensors` -> `price_tibber`).
