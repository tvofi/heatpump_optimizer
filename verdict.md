Fix review: merge 1b7b57fc874d6a7c388fac5bd3f759f9d5fd39ca

bus-nonce: 01178490ae9dab8beddf98b6389d66ae
pending-ci: gate

Round: 3. This is a later round over the reviewed head 83b46847f888701361375f281b0da48905aa514e, with scope delta (`git diff 83b46847f8 1b7b57fc87`).

## Evidence

- RESULT: the previous block (verdict at 83b46847, class-open: minimum unset x gate-held flow set-point, pump running on its own) is resolved. `draw_range.meter_on_kw` now ends `max(threshold, min(IDLE_MARGIN * idle, float(params.min_electrical_power)))`, so a minimum of 0 caps the raise at 0 and the threshold is `on_threshold_kw`. Both remedies the previous verdict named are in place: a bound that holds with no minimum, and a `_MS_FOLD` row `(0.0, 2.0, False) -> (2.0, 0.1, True)` that drives `fold` on the gate-held flow-set-point surface at minimum 0 with the idle at the running draw.
- RESULT: the previous round's probe (`ev/probe_min0.py`, reviewer-built, rebuilt from `probe/rev-4226-f4d2a18d`) at this head prints `min=0.0 learned_idle=2.0 threshold=0.100 2.0kW-run-counted=True` and `min=0.8 learned_idle=2.0 threshold=0.800 2.0kW-run-counted=True` (`ev/probe_min0_head.out`). This matches the body's figures and the base 12c3eaaad8's 0.100.
- RESULT: `PYTHONPATH=tests/hastub python3 tests/features_actuation.py` at the head prints `ALL 128 FEATURE CHECKS (ACTUATION SEAM) PASSED` (`ev/features_actuation_head.txt`).
- RESULT: mutation proof on the changed line, by the reviewer:
  - `revert_prev` restores 83b46847's `min(standby, cfg_min) if cfg_min > 0.0 else standby`;
  - `uncapped` is `max(threshold, IDLE_MARGIN * idle)`.
  Each gives rc 1 with `2 of 128 FEATURE CHECKS (ACTUATION SEAM) FAILED`. The failures are the `_MS_MATRIX` check and the new fold census, which fail for the reason the fix states (`ev/mut_revert_prev.txt`, `ev/mut_uncapped.txt`). The worktree was restored to clean afterwards.
- RESULT: `vacuous_probe.py` (proto/vacuous-probe) prints `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- RESULT: D12 matrix on the reached axes:
  - configured minimum {0, 0.5, 0.8, 1.0 default, 1.5} x learned idle {absent, 0.1, 0.4, at or over the minimum, 2.0}, in `_MS_MATRIX`;
  - minimum x surface {gate-held flow set-point, plan_idle} x meter {2.0 kW running, 0.4 kW standby}, in `_MS_FOLD`.
  Every row is asserted. Null control: every minimum-0 row equals `on_threshold_kw` bit for bit, and the check asserts it.
- RESULT: `git merge-tree --write-tree origin/main 1b7b57fc87` gives rc 0 and tree `c458b266d8`, so there is no conflict (`ev/merge_tree.txt`).
- RESULT: the three-dot diff from merge base faedc1c7cf leaves `VERSION`, the manifest, `RELEASE_NOTES.md` and both claim files untouched.
- RESULT: the mutation-ledger delta re-keys the `meter_on_kw` pins to the new line `77c92d8a` and drops `CMP_BOUND.80fe4974`, whose `cfg_min > 0.0` comparison no longer exists. This movement is earned by the line change.
- RESULT: the body's `## Head` names `1b7b57fc874d6a7c388fac5bd3f759f9d5fd39ca`, the head I measured. REST `pulls/4226` reads the same head, state open.
- RESULT: `review_packet.py` could not read the live head (GraphQL 403 from this session), so I read it from REST instead.
- RESULT: CI at 1b7b57fc87. After about 30 minutes of polling, `merge_train.py classify 1b7b57fc87 --pr 4226` still prints `WAIT 1b7b57fc874d6a7c388fac5bd3f759f9d5fd39ca pending: gate red: none`, rc 3 (`ev/classify_final.txt`).
  - `tests / mutation` concluded success.
  - `tests / coverage` was still in progress.
  - `tests / closures` was red at this head (UNDER-SCOPED). It is outside `merge_train.py owed-reds` (`tests / mutation`, `tests / typing`, `validate / validate-hacs`), and `closures-autofix` repaired it (ci-autofix.md).
- RESULT: the head moved during the wait. The PR head is now `4ebeb1d814a07b6fa304e7bfdf770c73d31165de`, one `github-actions[bot]` commit `ci: re-record closures` that touches only `tests/closures.json`. `review_carry.py 1b7b57fc87 4ebeb1d814` prints `CARRY` (`ev/review_carry.txt`), so this verdict carries to that head under `app_approve.sh --carry`, subject to its own checks going green.
