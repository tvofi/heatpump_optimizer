Fix review: blocked 5d3fe577dfb39439f0e9c4105ce03681fb51d4d3 class-open: axis d12 unenumerated (e.g. heat-curve displace surface: the coordinator's Span.plan_idle decision is untested)

bus-nonce: b86ac908f26fb3b86b69d032ae5171d7

## Block

The owner order in the round notes asks for every reachable row of the D12 matrix to have its behaviour tested. The body's matrix lists six control surfaces. It says `_pi_coord_plan_idle` tests "the coordinator's surface decision on each surface", but that check covers only five: switch, indoor set-point, frequency write, observed flow set-point, and the flow-set-point null. The heat-curve displace surface (`heat_curve_displace_entity`) is missing.

Planted mutant (ev/M8_heatcurve.diff): coordinator.py's fold call passes `not flow_setpoint_driven(ctx._config) and not ctx._config.get("heat_curve_displace_entity")` as `Span.plan_idle`. That turns the fix off on heat-curve installs alone. It survives every check that covers this:
- tests/features_actuation.py: `ALL 117 ... PASSED`
- tests/features.py: `ALL 6462 FEATURE CHECKS PASSED`, rc 0 (ev/M8_features.txt)
- tests/features_plan.py: `ALL 161 ... PASSED`
- tests/features_surface.py: `ALL 575 ... PASSED`

The committed harness measures the row (heat_curve 0.40 metered: `0.4 0.00 24 0` at head). It is not a test, though, and it exits 1 only on its null controls.

Remedy: add the heat-curve entry config, expected `[True]`, to the `_pi_coord_plan_idle` check in tests/features_actuation.py. Then confirm the planted mutant above fails it.

Fix these paperwork items in the same round. They do not block on their own:
- The body's `## Head` names b899376e31; the reviewed head is 5d3fe577dfb39439f0e9c4105ce03681fb51d4d3 (the mutation-autofix pin commit).
- The body says the head prints `ALL 116`; at this head it prints 117.
- The body says "every 0.15 kW ... row is identical at both ends". That holds for `booked_kw` and `evidence`, but on every non-flow surface `learned_idle` moves from None to 0.15 (ev/harness_diff.txt).
- The body's mutation proof cites `coordinator.py:9760`, the pre-merge line number; at this head it is 9772. vacuous_probe's six rule C lines come from that shift. Each is measured in ev/ruleC_line_reverts.txt; the five non-equivalent reverts are killed.

## Evidence

- RESULT head: reviewed 5d3fe577dfb39439f0e9c4105ce03681fb51d4d3 (PR head at review start, via REST `pulls/4195`); merge base fadeb8cda158cdfb2d7f33bbaadc5d8d0ffb0abc. `git merge-tree --write-tree origin/main 5d3fe577df` exit 0: merges cleanly.
- RESULT CI: `merge_train.py classify 5d3fe577df… --pr 4195` printed `GREEN 5d3fe577dfb39439f0e9c4105ce03681fb51d4d3 pending: none red: none` (rc 0). `owed-reds` set is `tests / mutation`, `tests / typing`, `validate / validate-hacs`; all three succeed at the head. The only red check run at the head is `tests / nightly-status`, outside the owed set: no answer is owed and it blocks nothing.
- RESULT review packet: rendered with a `head-ready` refusal. Its only cause was GraphQL being unavailable in this cloud session (`classify unreadable (rc 2)` inside the packet). Run directly over REST, classify read the head GREEN, as above.
- RESULT test at head: `env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` -> `ALL 117 FEATURE CHECKS (ACTUATION SEAM) PASSED` (ev/features_actuation_head.txt).
- RESULT fix reverted: merge-base production tree with the head's test -> `AttributeError: module 'heatpump_optimizer.draw_range' has no attribute 'is_plan_idle_reading'` (ev/fix_reverted.txt). No pinned check passes with the fix reverted.
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` -> `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- RESULT harness both ends: the committed harness `dev/audit/harnesses/r11_d12_idle_floor.py` was run at the head and against `git archive fadeb8cd custom_components`. Both print `null controls: PASS` (ev/harness_head.txt, ev/harness_base_fadeb8cd.txt, ev/harness_diff.txt). Every non-flow 0.40 kW metered row moves from `None 0.40 24 24` to `0.4 0.00 24 0`. Flow-set-point rows and meter-absent rows are identical. This harness is the fixer's (no finder's harness is named; packet: `Finder's harness: none named`).
- RESULT reviewer mutants on features_actuation.py (ev/ruleC_line_reverts.txt and the list below), each restored by `git checkout`:
  - coordinator plan_idle argument dropped: 1 of 117 failed.
  - plan_idle forced True: 1 failed.
  - `not blocked` -> True: 1 failed.
  - `planned_draw_runs` conjunct dropped: 2 failed.
  - cap dropped: 2 failed.
  - `IDLE_MARGIN` dropped from cap: 1 failed.
  - approach-taken reading kept (`reading = drawn_kw`): 1 failed.
  - `reading is not None` guard dropped: survives features_actuation.py, but is killed by tests/features.py and tests/features_plan.py (`TypeError: unsupported operand type(s) for *: 'float' and 'NoneType'`, ev/M7_suite.txt), both in draw_range's closure. ev/M7_harness.txt shows the harness crashing too.
- RESULT vacuous probe (round note): it printed six rule C `LINE-REVERT UNMEASURED` lines (ev/vacuous_probe.txt). The probe reads the line numbers at this head, after the main merge, while the body's citations use the older base's numbers. I measured each line revert (ev/ruleC_line_reverts.txt):
  - coordinator.py:372: 1 of 117 failed.
  - coordinator.py:9772: 1 failed. This is the body's `coordinator.py:9760 LINE_REVERT` PROOF, shifted.
  - draw_range.py:1106: TypeError.
  - draw_range.py:1116: TypeError.
  - draw_range.py:1132: NameError.
  - draw_range.py:1129 (`space, dhw = split`): survives. The body dispositions it as equivalent (`dhw` has no reader). I agree: it is a pure rebind.
- RESULT goldens/claims: `python3 tests/env_drift.py --all fadeb8cd…` -> `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)` (ev/env_drift.txt). Neither claim file is in the diff.
- RESULT VERSION, manifest and RELEASE_NOTES: untouched by the three-dot diff (ev/version_untouched.txt is empty).
- RESULT readers of the learned idle (located by a haiku scout, which I spot-checked against the diff):
  - `running_kw`: floor max(0.25, 1.25 x idle).
  - `_evidence` and `takes_ceiling`: above_idle_kw.
  - `power_floor_kw`: does not read idle_kw.
  - At 0.15 kW the head learns `idle_kw 0.15` where the base learned None. above_idle 0.1875 < RUNNING_FLOOR_KW 0.25, so no booked draw or evidence count changes; the harness confirms this.
- RESULT forward-carry: the packet's carry_audit printed `R11-D12-METER-STANDBY-RESIDUAL resolved on origin/handoff/audit-r11-roster`, `1 routed, 0 unrouted, 0 bad destination(s)`.
- Not re-derived: archscore `dS +0.0000 NULL` and `STRUCTURE RATCHET PASSED`. I cite CI's `arch-score` and `tests / fast` success at the head instead of re-running the heavy gate.
- Round: first review round of this PR (packet: `Review scope: full (first round: no --reviewed-head)`).
- RESULT heat-curve mutant: survives features_actuation.py, features.py, features_plan.py and features_surface.py (see ## Block).
- RESULT owed reds: none red at the head. Nothing is owed an answer under `## Red checks`.
