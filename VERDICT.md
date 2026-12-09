Fix review: merge e0def7fccd666fa549b066abbc02eef549bf3751

bus-nonce: d832184a32994603372728f16efdd58d

## Scope

Round 2. This round reviews the delta over the reviewed head 25b5054fed87f56cd2e60e9752ad46ba96759db1 (fix-review.md step 12). The PR's own production delta is 4fe8ec7318 (registration needs only a meter again), a0e8d95b4c (docstring compaction) and 6dc05b96e2 (the dormant warning moves into `GuardState.warn_if_dormant`), in `coordinator.py` and `power_guard.py` (ev/production_delta.diff). The `optimizer.py`, `manifest.json` and card changes in `git diff 25b5054fed e0def7fccd` come from main merges (436c55a491, v10.2.4 stamp) and are not part of this PR's three-dot diff. The widening is limited to `coordinator.py` `_on_power_event`. The risk is that restoring registration on lever-less installs re-runs the handler there. I read it at the head: `GuardState.update` still sets `_last_event` (throttle) before its lever-less `return False`, so `changed` is False and nothing is published or spawned. The tracker fold before it runs exactly as at the merge base.

## Evidence

- RESULT previous block resolved: the previous reviewer's probe ev/tracker_probe.py at the head prints `ARM nolever registered=True ... before=(1, 1.5) after_3_meter_events=(4, 5.751) event_samples_fed=3`, against `registered=False ... event_samples_fed=0` at 25b5054fed (that verdict). Null: `ARM ecl registered=True ... event_samples_fed=3` (ev/tracker_probe_head.txt).
- RESULT D12 peak-tariff axis: the head enumerates tariff x guard x meter x lever in 16 rows with one check, plus a check pinning the previously blocked row at `(True, 3, 1, False, False)`. The 20-row DHW x surface x meter matrix now expects registration wherever a meter exists. The fuse is held present (16 A) in the tariff rows. The fuse axis is not reached by this delta: the lever gate in `update` returns False whatever the fuse, and the registration predicate reads only the guard flag and the meter. A row with the fuse absent and the tariff off returns early in `_on_power_event` exactly as at the base.
- RESULT targeted mutants at the head, each run against `tests/features_actuation.py` and restored (ev/mutants.sh, ev/mutants.txt), all KILLED by the check their fault names:
  - `regate_on_lever`, the blocked head's gate restored: the 20-row, 16-row and reviewer's-row checks fail on the lever-less metered rows (registered False, 0 event samples).
  - `update_lever_check_deleted`: the lever-less engage checks fail (suppressing True).
  - `warn_call_deleted`: the dormant-log check fails (log []).
  - `has_lever_true`
  - `coord_lever_dropped`
  - `dormant_ignores_lever`
- RESULT pins: the ledger entries for `GuardState.update` GUARD_OFF, `dormant_reason` GUARD_OFF/RETURN_DEL, `warn_if_dormant` GUARD_OFF, `has_lever` RETURN_DEL and `_async_setup_peak_guard` GUARD_OFF 24dbc1db name `tests/features_actuation.py`. My mutants of the same lines fail it.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels_full.txt).
- RESULT at head: `tests/features_actuation.py` `ALL 121 FEATURE CHECKS (ACTUATION SEAM) PASSED`; `tests/config_flow_steps.py` `ALL 768 checks PASSED`; `tests/structure.py` `STRUCTURE RATCHET PASSED`.
- RESULT finder's harness `dev/audit/rounds/round11/D12-survey-p3/peak_guard_lever.py` at head: `RESULT suppressing_published_with_no_effect=0 count`, `effect_nolever=0`, `effect_ecl=3`, `effect_number=1`, `effect_dhw=2` (ev/finder_harness_head.txt).
- RESULT classify: `GREEN e0def7fccd666fa549b066abbc02eef549bf3751 pending: none red: none`, rc 0 (ev/classify1.txt). `tests / nightly-status` is red in the packet digest but is outside `merge_train.py owed-reds` (ev/owed.txt), so no Red checks answer is owed. The owed red `arch-score / arch-score` at d54157b08e is answered in the body with its cheaper detector and process state (b), and it is green at this head.
- RESULT merge: `git merge-tree --write-tree origin/main e0def7fccd666fa549b066abbc02eef549bf3751` rc 0, `LEDGER-MERGE: resolved tests/closures.json` (ev/merge_tree.txt; origin/main d6da72aa8c).
- RESULT VERSION, manifest and RELEASE_NOTES.md: the three-dot diff is empty (ev/version_untouched.txt).
- RESULT head: the PR API reports head e0def7fccd666fa549b066abbc02eef549bf3751, and the body's `## Head` names it.
- Not re-derived: `env_drift.py --all` (it timed out in the previous round; the claim rests on CI's green `tests / fast` and `gate`), the archscore dS, and the structure record figures. I cite CI's green `arch-score` instead.

## Findings

- Note: figure-stale: the body's `## Figures` quotes `tests/config_flow_steps.py` `ALL 766 checks PASSED` "at the head"; this head prints `ALL 768 checks PASSED` after main merges added checks. This is paperwork, not production. Carry: dismissed: stale count from a pre-merge head, no behaviour or test gap

## Friction

- `review_packet.py` reports `classify unreadable` (GraphQL unavailable in cloud sessions), while `merge_train.py classify` reads the head. My first `--kernels` call passed the command as one quoted string and exited 127 on every class; re-run with separate arguments it is green. Carry: dismissed: known cloud-session instrument noise and a seat invocation slip, no change owed by this PR
