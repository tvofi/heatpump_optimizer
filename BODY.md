R12-EVAL-REGRET-INSTALLS-F, finding D0-s3-04 (medium, bug, class N-inverted-aggregate). stacked on 18316ac139aae34ba22847e37cf577de8c60dd02 (batch C's head); every figure below is measured on this branch's own diff against it.

`tools/audit/regret_oracle.py` `Loop.score` read the colder of two zones for the comfort ceiling as well as the floor, so time above the ceiling in the warmer zone alone was not counted. The floor now reads the colder zone and the ceiling the warmer. Production already scores overshoot in each zone (`optimizer.py`, the two-zone branch of the comfort penalty, `overshoot_u` and `overshoot_l`).

The roster names `diagnostics.py` as the group's file; the finding's text names `Loop.score`, so nothing under `custom_components/` changes.

**Same shape, closed here:** the runaway check in `tests/rolling.py` compared 35 °C with the colder zone of its two-zone run; it reads the warmer one now.

**Alternative not taken:** two violation numbers, one per bound, each held to the executed plan's own. That is a stricter admission rule than the finding states and would change single-zone cells.

## Head

0eccfb377e2cdc5733d5462735bac680ea743da0

## Mutation proof

Hand mutants of the changed lines, `python3 -I tools/audit/regret_oracle.py --self-test` on a detached worktree each (the fix is two lines made three, which `mutant_run.py --list` draws no LINE_REVERT for):

- the fix's own revert (`cold = warm = zones.min(axis=0)`): exit 1, red arms "the upper zone alone above the ceiling: got 0.0, want 0.5", "the lower zone alone above the ceiling: got 0.0, want 0.5", "one zone above and one below count both: got 0.5, want 1.0"
- the floor on the warmer zone (`cold = warm = zones.max(axis=0)`): exit 1, both below-the-floor arms and the both-count arm red
- the upper zone only: exit 1, both lower-zone arms and the both-count arm red
- the lower zone only: exit 1, both upper-zone arms and the both-count arm red
- `zones.min(axis=1)`: exit 1, ValueError in `score`
- control, a comment-only edit: exit 0, `SELF-TEST passed (77 arms)`

The added arms on the unfixed `score`: `SELF-TEST FAILED (77 arms)` with the three arms of the first mutant.

The `tests/rolling.py` line: `run_rolling` with `two_zone=True, dhw=False, days=1, horizon_hours=6`, target 35.4, minimum 34.4, maximum 45 reaches 34.92 °C in the colder zone and 35.17 °C in the warmer. The old expression reads no runaway, the new one reads it.

## Null control

At the base the self-test passes with 71 arms, so it did not see the defect. At the head, one simulated day, plant equal to model, base score against head score on the same executed plan:

| cell (`plain`, 6h) | base, degree-hours | head, degree-hours | |
|---|---|---|---|
| summer_typical/summer_warm/two-zone/dhw | 32.2215 | 39.0214 | moved |
| summer_typical/summer_warm/two-zone/no-dhw | 32.2215 | 39.0214 | moved |
| winter_typical/winter_cold/two-zone/dhw | 0.0001 | 0.0001 | same |
| winter_typical/winter_cold/two-zone/no-dhw | 0.0 | 0.0 | same |
| summer_typical/summer_warm/single-zone/dhw | 27.3863 | 27.3863 | same |
| summer_typical/summer_warm/single-zone/no-dhw | 27.3863 | 27.3863 | same |
| winter_typical/winter_cold/single-zone/dhw | 0.0 | 0.0 | same |
| winter_typical/winter_cold/single-zone/no-dhw | 0.0 | 0.0 | same |

This is the combination matrix over the axes the diff reaches (zones, hot water, over and inside the ceiling). A `wood` plant is NO-READ at both ends. Greedy's admission and the perturbed challenger's cost were equal at both ends on all eight cells: the fix corrects the bound, and no regret figure on these cells moved. No product file changes, so no golden can.

## Figures

- Degree-hours the base score leaves out on summer_typical/summer_warm/two-zone/dhw/plain/24h, one day: 6.7999; over two days 12.8706; with the plant leaking 0.8 of the model, 8.1254 over one day. Rule: the sum over steps of (warmer zone minus ceiling, floored at 0) less the same sum on the colder zone, times the step in hours, on `Loop.closed(1.0)`'s plan.
- **Not reproduced as registered:** the finding reads 9.7245 (summer) and 2.9439 (shoulder). Its harness is on no ref I could find and its text states no cell name, days or plant error. The defect reproduces and goes to 0 at the head; the two registered numbers do not match any configuration tried. The shoulder/shoulder cells read 0 here, as nothing there passes the ceiling.
- Siblings: `git grep -nE "minimum\(|min\(.*(upper|lower)" -- tests tools custom_components`. A two-zone minimum meets a ceiling at two sites, `Loop.score` and the runaway check in `tests/rolling.py`, both closed here. `tests/backtest.py` and `tests/stress.py` compare theirs with a floor only, which is right.
- `python3 -I tools/audit/regret_oracle.py --self-test`: `SELF-TEST passed (77 arms)`
- `python3 tests/rolling.py`: `ALL 33 ROLLING CHECKS PASSED` at the base and at the head
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, no budget raised
- `python3 tests/closure.py select --diff 18316ac139aae34ba22847e37cf577de8c60dd02`: `MODE: SCOPED`, running `class_ratchet.py`, `doc_claims.py`, `entities.py`, `harness_headers.py`: `class_ratchet.py` `failed=0`; `doc_claims.py` `ALL 487 checks PASSED`; `entities.py` `8 of 3336 ENTITY CHECKS FAILED` at the base and at the head, the same eight checks; `harness_headers.py` `4 of 119` at the head, the same four checks at the base. The inherited reds are named under `## Red checks`

## Red checks

`mutation`, `tests / mutation`, `arch-score / arch-score`, `governance / policy-docs`, `governance / wave-script`, `tests / closures`, `tests / typing`: read by `prepr.sh` off the base's earlier commits, none of them this group's; this head has had no run. They belong to the batches in the base, whose bodies answer them, and no cheaper detector is owed by this diff: `ci_predict.py` against the base predicts no red for it.

Inherited from the base, red there without this diff, each check cheap and local already:

- `tests/entities.py`: the module map of `architecture.md` lacks `zone_learning.py`; the unpinned total is over `max_unpinned_sites`; the `tests/features.py` freeze and its two copy controls; the N-confounded-learner barrier and its two controls, on the unlisted `coordinator.py` `_load_scalar_learners`.
- `tests/harness_headers.py`: `claims.py` of round 4's D6 counts the same missing `zone_learning.py`.
- `python3 -I tools/audit/check_scopes.py --repo .`: D5 s2 holds 4596 units against 4500, at the base and at the head. `dev/audit/config/scopes.json` is not touched: 69b4891c, whose lines the brief names, is an ancestor of the base, two later commits moved those lines on, and its version reads s2 4946 and s4 4645 here.

## Approval

This group's own diff touches no policy file. `dev/governance/dimensions/D15.md` differs from main through the base; its approval belongs to the pull request that carries it.

## Unpinned sites

This group's own diff adds none (`python3 tools/pr/ci_predict.py --base 18316ac139aae34ba22847e37cf577de8c60dd02`). The sites `prepr.sh` counts against main are the base's.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
