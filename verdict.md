Fix review: merge 6cf204ee32f3dd2fdaa6560c4ba55a9b97996f52

bus-nonce: 84f1384a93fb73a73f5f0dc9992e9f11
pending-ci: gate

Round: 3 (a later round over the reviewed head 83b46847f888701361375f281b0da48905aa514e; scope: delta).

## Evidence

- RESULT: the previous block (verdict/4226 9dfb3559, class-open on axis d12 for "minimum unset x gate-held flow set-point, pump running on its own") is resolved. `draw_range.meter_on_kw` now ends `return max(threshold, min(IDLE_MARGIN * idle, float(params.min_electrical_power)))`. At a minimum of 0 the raise is capped at nothing, so the threshold is `on_threshold_kw`, as at the base. The previous round's probe (`ev/probe_min0.py`, sha1 3bbd0330ae17eec2f76c236cf950fef67b453562) at this head prints `min=0.0 learned_idle=2.0 threshold=0.100 2.0kW-run-counted=True`, and the control prints `min=0.8 ... threshold=0.800 ... True` (`ev/probe_min0_head.out`). This matches the body's figures.
- RESULT: the delta's production change is that one line plus the docstring in `draw_range.py`. The rest of the delta is main merges and `4ebeb1d814`, a closures re-record. Within the PR's three-dot diff, `pump_arbiter.py`, `running_signal.py`, `coordinator.py`, `wear.py` and `thermal_model.py` are unchanged from the reviewed head. The change only lowers the threshold at a minimum of 0 back to the base value, so reviewed code is not put at risk in a way CI would miss, and the scope is not widened.
- RESULT: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` at this head prints `ALL 130 FEATURE CHECKS (ACTUATION SEAM) PASSED` on SkylakeX, Haswell, Sandybridge and Nehalem, with "red on none" (`ev/features_actuation_kernels.txt`).
- RESULT: I ran six targeted mutants on the changed return line, one at a time with `tests/features_actuation.py`, and each was killed (`ev/mutants.txt`):
  - uncapped `max(threshold, IDLE_MARGIN * idle)`: 4 failed;
  - the reviewed head's `... if cfg_min > 0.0 else standby` (the previous block's code): 3 failed;
  - `min_electrical_power or 1.0`: 3 failed;
  - `return threshold`: 5 failed;
  - margin dropped: 5 failed;
  - the `max` dropped: 4 failed.
- RESULT: on the D12 matrix, `_MS_MATRIX` gains the (0.0, 2.0) row. `_MS_FOLD` drives `fold` at minimum {0, 0.8, unset} x surface {gate, plan_idle} x meter {2.0, 0.40 kW}, and the `_MS_CELLS` checks cover the enumerated cells at a set minimum. The previous block's row is now tested, and the probe shows that it counts the run. The narrowed scope (a set minimum; at minimum 0 a standby still counts as a run, as at the base) adds no code path and is the orchestrator's NARROW ruling recorded in the body.
- RESULT: `vacuous_probe.py` prints `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- RESULT: `git merge-tree --write-tree origin/main 6cf204ee32` exits 0, and its stderr reads `LEDGER-MERGE: resolved tests/closures.json` (`ev/merge_tree.txt`), so there is no conflict.
- RESULT: the three-dot diff leaves `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and both claim files untouched (`ev/untouched.txt` is empty).
- RESULT: `review_packet.py` could not read the live head (GraphQL 403 from this session). I read the head from the REST API instead: `6cf204ee32`, state open.
- RESULT: CI: I re-ran `merge_train.py classify 6cf204ee32 --pr 4226` about every 90 s from 19:56 to 20:24 UTC. Every run printed `WAIT 6cf204ee32f3dd2fdaa6560c4ba55a9b97996f52 pending: gate red: none` with rc 3 (`ev/classify.txt`), hence `pending-ci: gate`.
