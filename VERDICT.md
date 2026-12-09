Fix review: merge 2486e7c406dc19f9c4eb159bf79f82110666e2d2

bus-nonce: 1a95f23e5ba58239ec06121c40902f79

## Scope

Delta round over the reviewed head 5d3fe577dfb39439f0e9c4105ce03681fb51d4d3 (packet: `Review scope: delta`). Head 2486e7c406 merges bc7d3ead59 into 5d3fe577df; `git diff 5d3fe577df 2486e7c406 --stat` shows `tests/features_actuation.py` alone (+44 -2). No production delta exists, so the scope is not widened.

## Previous block: resolved

- The block was `class-open: axis d12 unenumerated (heat-curve displace surface)`. The six-surface check now includes `{"pump_duty_mode": "control", "heat_curve_displace_entity": "number.curve"} == [True]`.
- The planted mutant M8 (ev/M8_heatcurve.diff) survived at 5d3fe577 with `ALL 117 ... PASSED`. At this head it fails `2 of 118 FEATURE CHECKS (ACTUATION SEAM) FAILED`: the six-surface check (`[[False]]`) and the new census (ev/M8_heatcurve.txt).
- Paperwork notes from the previous round, re-checked against the PR body at this head (ev/pr_body.md):
  - `## Head` names 2486e7c406, the authored head bc7d3ead59, and the reviewed head 5d3fe577.
  - The count reads `ALL 118`. I measured the same.
  - The `learned_idle` movement None to 0.15 at 0.15 kW is stated, at lines 61 and 78.
  - The coordinator citation is `coordinator.py:9772`.
  All are corrected.

## Evidence

- RESULT CI: `merge_train.py classify 2486e7c406dc19f9c4eb159bf79f82110666e2d2 --pr 4195` printed `GREEN 2486e7c406dc19f9c4eb159bf79f82110666e2d2 pending: none red: none` (rc 0), run directly over REST.
- RESULT review packet: it rendered with a `head-ready` refusal, whose sole cause is `GitHub GraphQL is not available from Claude Code sessions` (classify rc 2 inside the packet). The direct classify above reads GREEN. The packet digest's only failure is `tests / nightly-status`, which is not in the owed-reds set (`tests / mutation`, `tests / typing`, `validate / validate-hacs`, per the previous round). Nothing is owed under `## Red checks`.
- RESULT merge: `git merge-tree --write-tree origin/main 2486e7c406` exits 0 (merges cleanly). `git diff merge-base...origin/main -- dev/governance/roles/` is empty, so the role contract is current.
- RESULT head test: `env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` -> `ALL 118 FEATURE CHECKS (ACTUATION SEAM) PASSED`, rc 0 (ev/features_actuation_head.txt).
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` -> `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- RESULT reviewer mutants on the coordinator's `Span.plan_idle` argument (coordinator.py:9772), each restored with `git checkout`:
  - M8, heat-curve excluded: `2 of 118` failed.
  - M9, observed frequency forced to the gate rule: `1 of 118` failed (the census).
  - M10, return unit marked plan_idle: `1 of 118` failed (the census).
  - M11, observe duty forced to the gate rule: `2 of 118` failed.
  Files: ev/M8_heatcurve.*, ev/M9_freq_observe.*, ev/M10_return_unit.*, ev/M11_duty_observe.*. All four are killed. Each census axis (duty, unit, frequency, heat curve) is shown to bite.
- RESULT census figure: 72 = 3 duty modes (`const.PUMP_DUTY_MODES` = off, observe, control) x 4 unit options (None plus `SPACE_SETPOINT_UNITS` = indoor, flow, return) x 3 frequency options x 2 heat-curve options. The 8 gate rows are 2 water units x 2 non-written frequencies x 2 heat-curve states, in control duty only. Re-derived from const.py at the head, this matches the body's `72 installs, 8 kept`, and the check asserts `len(_PI_DOMAIN) == 72`.
- RESULT D12 (owner order): the delta enumerates the surface decision's input domain from its defining constants. No reachable surface row of the body's matrix is untested at this head.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- RESULT fix reverted: the delta changes no production line, so the previous round's measurement carries. The head's test against the merge-base production tree stops at `AttributeError: ... no attribute 'is_plan_idle_reading'`. No pinned check passes with the fix reverted.
- Not re-derived this round, carried from the reviewed head because the delta is test-only:
  - the harness both-ends rows
  - env_drift `NO UNCLAIMED DRIFT: 56`
  - VERSION, manifest and notes untouched
  - archscore and the structure ratchet (CI `arch-score` and `tests / fast` succeed at this head)
