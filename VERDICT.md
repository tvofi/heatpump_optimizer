Fix review: blocked 9a417e05fb8108cdf001e6837508061a9926b2b5 mutation-vacuous: duty_switch.py:662 the `utc_elapsed_seconds(now, since) < 0.0` disjunct of _current_leg's guard disabled still survives tests/features_plan.py at this head (188 checks pass); the round-1 block is unresolved; and vacuous_probe rule C coordinator.py:6185 line revert has no recorded result in the body

bus-nonce: dc97e73845e45041f5294fdaa13ff40b

Round 2 of this PR's review: a delta round over the reviewed head d60e7c0b3b4717f50776f13d70d3ff2f9fdb5080.

## Block

1. The round-1 block is unresolved. Since d60e7c0b3b, the branch adds `ada5c12007`, which is record-only (the `dev/programme/delivery/4223.md` row), and `9a417e05fb`, a merge of origin/main (#4067). The PR's own diff differs from round 1 in two places only: the #4223 delivery line and the `module_excess_loc` budget pair, which was rebased from 21478->21483 to 21516->21521 and is still +5 (ev/own_diff_delta.txt). No check was added: `tests/features_plan.py` has 18 `#3529` references at both heads. At this head, `custom_components/heatpump_optimizer/duty_switch.py:662` (`_current_leg`) still reads `if duty not in ("space", "dhw") or since is None or utc_elapsed_seconds(now, since) < 0.0:`. With the third disjunct disabled (`< 0.0` -> `< -1e9`) on a `git archive` copy of the head, `env PYTHONPATH=tests/hastub python3 tests/features_plan.py` prints `ALL 188 FEATURE CHECKS (PLAN SEAM) PASSED` with rc=0. The unmutated head prints the same (ev/features_plan_M7_future_start_disabled.txt, ev/features_plan_head.txt). The owed check is the one round 1 stated: a future-start row whose expected result differs from the guard-off result, for example `("space", 11:58:00)` against `_rc_short` at 11:52:00 with `duty="dhw"` expecting `dhw`. It must be shown red with the disjunct deleted and green at the head.
2. Round note R11-RCA-MUTATION-VACUOUS: `vacuous_probe.py --head 9a417e05fb --base <merge-base> --body <PR body>` prints `VACUOUS-PROBE C LINE-REVERT UNMEASURED: custom_components/heatpump_optimizer/coordinator.py:6185` and `VACUOUS-PROBE: FAIL -- 8 changed production file(s); rule A 0, B 0, C 1` (ev/vacuous_probe.txt). At d60e7c0b3b, round 1 read `rule A 0, B 0, C 0`. The line revert at coordinator.py:6185 (`duty_switch.solve_fields(duty_switch.record_for(self), state, ...)`) needs a killed-by result or a disposition in the body.

## Findings

- Follow-up: D12 row m7 (mapped role, cooling) is still not driven by a check. Round 1's structural verification at `pump_arbiter.py:1364` stands, because the production diff is unchanged. Carry: dismissed: structurally verified at pump_arbiter.py:1364, the flag path is m6's; carried over from round 1 unchanged

## Evidence

- HEAD reviewed: 9a417e05fb8108cdf001e6837508061a9926b2b5 (ev/HEAD.txt). The PR head at dispatch and the PR body were read by REST.
- `review_carry.py d60e7c0b3b 9a417e05fb` prints `FRESH-REVIEW`. The own-diff comparison in ev/own_diff_delta.txt shows the only differences. The delta adds no production change, so the review is not widened.
- `git merge-tree --write-tree origin/main 9a417e05fb`: rc=0, merges cleanly (ev/merge_tree.txt).
- CI: `merge_train.py classify 9a417e05fb --pr 4223` printed `WAIT 9a417e05fb8108cdf001e6837508061a9926b2b5 pending: gate red: none` (rc 3, ev/classify.txt). `owed-reds` = `tests / mutation`, `tests / typing`, `validate / validate-hacs`. The block is on a test gap, which no CI outcome changes.
- The review packet refused `head-ready` because its live-head read uses GraphQL, which is unavailable from this seat. The packet was still written. The head was confirmed by REST.
- Other closure scripts against the same mutant, all with rc=0: `block_duty.py` `ALL 249 BLOCK DUTY CHECKS PASSED`, `features_actuation.py` `ALL 124 FEATURE CHECKS (ACTUATION SEAM) PASSED`, `features_surface.py` `ALL 635 FEATURE CHECKS (surface) PASSED` (ev/M7_others.txt). `tests/features.py` (frozen) had not finished when this verdict was cut, so that file is not verified here.
- Seat comms: init ran (`resumed 3b18dc41c3c4`), the heartbeat loop ran under Monitor, and ckpt and inbox ran with no commands received.
