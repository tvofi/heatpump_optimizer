Fix review: merge 27c61d98235db10763470f299181af789e9f52dc

bus-nonce: d4b483ba1c2a770d385aa0be388f9a74

Round 1 (first review; no reviewed head). Head 27c61d98235db10763470f299181af789e9f52dc is the orchestrator's `ci: merge main` of 444556070a onto main 004cfc9296. Its three-dot diff matches 444556070a's against 7c3931e760, with one exception: the `class_excess_loc` lines, which main moved under it, read 16980 -> 16950.

## Evidence

- RESULT classify: `GREEN 27c61d98235db10763470f299181af789e9f52dc pending: none red: none` (rc 0, ev/classify.txt). The check-runs API lists no failed run at this head. `owed-reds` is `tests / mutation`, `tests / typing` and `validate / validate-hacs`. The body answers its predicted `tests / mutation` red under `## Red checks`.
- RESULT merge: `git merge-tree --write-tree origin/main 27c61d98235db10763470f299181af789e9f52dc` exits 0 against origin/main b49ff198f5 (ev/merge_tree.txt).
- RESULT mutation proof (step 1), reviewer's own mutants on the head's coordinator.py, killing check K from the body (`tests/worker_deadlines.py` `run()`, 33 checks, about 35 s; ev/mutants_K.txt). Each mutant failed for the reason the fix states:
  - 2043 LINE_REVERT (`global _PROCESS_WORKER`): the in-worker cancel check fails with `since_cancel` 5.52 s against the 3 s bound, because the record became a local and the kill never fired.
  - 2115 GUARD_OFF (the defect): the same check fails, `since_cancel` 5.53 s.
  - 2116 STMT_DEL (`.kill()` to `pass`): the same check fails, 5.52 s.
  - 2117 RAISE_DEL: 5 of the D14-s3-02 checks fail with `cancelled: False`.
  - 2071 GUARD_OFF: the late-cancel check fails with `handle_dead: True`.
  - 2056 GUARD_OFF: the queued-cancel check fails with `after_peer` 6.03 s.
  - K2 (`tests/features_plan.py`), `series()` set to `return None`: the forecast-parity check fails with `mismatched fields {'live': ['type'], 'whatif': ['type']}`, 1 of 161 (ev/null_harness_k2.txt).
- RESULT null control (step 3): K with the merge base's coordinator.py under the head's tests fails 2 of 33. The in-worker cancel reads `since_cancel` 5.50 s and the queued cancel reads `after_peer` 6.00 s, as the body states.
- RESULT finder's harness (step 2), `dev/audit/rounds/round11/D14/s3/reap_lock.py`, measured by the reviewer:
  - with the base's coordinator.py: `reload3_first_job_wall_s=17.00`, `reload_first_job_wall_s=5.00`, `reload_ratio_to_remaining=1.00`, `stop_wall_s=0.00`; null arms `reload_null_wall_s=0.02` and `stop_null_wall_s=0.00`.
  - at the head: 0.02, 0.03, 0.01 and 0.00, with null arms 0.02 and 0.00.
  - The base figures match the body's 17.00 / 5.00. The head figures are within noise of the body's 0.04 / 0.05. The null arms read flat at both ends.
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none` and `ALL 161 FEATURE CHECKS (PLAN SEAM) PASSED`. K runs no BLAS solve: its walls are the worker's `time.sleep`.
- RESULT vacuous_probe (round note): `rule A 0, B 0, C 1`. The C line is `coordinator.py:2043` LINE-REVERT UNMEASURED (ev/vacuous_probe.txt).
  - The body answers it as `PROOF ...:2042 LINE_REVERT` (`global _PROCESS_WORKER` without `_JOB_IN_WORKER`), taken at 0d735bca50. The reviewer checked that line 2042 at 0d735bca50 is the same text as 2043 at this head.
  - The reviewer killed it independently (above), so it is answered and not vacuous. The probe misses it because the main merge shifted the line by one, and `ci_predict.py --rekey-body` rekeys only `## Unpinned sites`.
- RESULT step 4/5: the three-dot diff touches neither `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/` nor either claim file. The production change is a transport change plus a value-preserving fold. The `gate` check is green.
- RESULT step 6 class: `_PROCESS_LOCK` is taken only in `_run_in_process`, plus the stop path at :1878, and every off-loop job reaches it through `_await_process`. That covers the solve, the what-if, diagnose and `_await_off_loop`. The rule returns this one seam: a one-seam class, which the fix covers for every caller by construction.
- RESULT D12 (owner order): the changed production lines read no configuration; the reviewer's read of the diff confirms the body's grep rule. `series()` passes `external_heat_kw` through and keeps `_humidity_with_data`. Both reached rows (external heat present/absent, humidity with/without data) are driven: by the new parity check, which compares each field and humidity's None-ness against the horizon, and by the existing #21 and wood checks in the green suite. No other axis is reached.
- RESULT step 14: `class_excess_loc` and `max_class_loc` fall by 30, which is earned by the fold. 32 lines of field-by-field `ForecastSeries` builds leave the coordinator class; `series()` adds 10 to `ForecastArrays` and the two calls are one line each. `module_excess_loc` is unmoved.
  - The docstring cuts restate comments that are still present: the `_CURRENT_ENTRY_ID` comment at :1765-1771 keeps the test-double signature reason, and the #1755 comment keeps the per-entry latch.
- RESULT step 16: no actuator write is refused. The cancel drops a solve job whose awaiter is already gone.
- RESULT figures not re-derived by the reviewer: the 76-site grep count in Alternatives (b) and the 24/21/3 diff-arm counts at 0d735bca50, which were taken at earlier heads. The production lines they concern are unchanged.

## Findings

- Note: probe-rekey: `vacuous_probe.py` rule C keys a LINE_REVERT answer by line number, and the orchestrator's main merge rekeys only `## Unpinned sites`. A body's `PROOF` lines go stale by one line after each main merge, and the probe then reports an answered, killed site as unmeasured. Measured here: the probe printed C 1 at the head, while 2042 at 0d735bca50 maps to 2043 at the head, and the reviewer's mutant killed it. Carry: dismissed: instrument behaviour of an out-of-tree probe (proto/vacuous-probe), shown here with its control. This PR's site is answered and killed, and the probe is not a tree instrument a stage brief owns.
