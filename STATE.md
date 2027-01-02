# State, R13-LEARNER-LAWS

Code: `handoff-wip/r13-learner-laws-wip` at `d9b0998dd05e423c8afcf310edd2d2b4884884b1` (main 4989674191b5 merged). `handoff-wip/r13-learner-laws` is not pushed yet.

## Done

- All eleven findings worked; D7-s3-04 (#5399) met in part, with the reason in BODY.md.
- Live review L1 to L5 and L7 to L10 repaired, each with a check in `tests/features_model.py`, section R13-LEARNER-LAWS. L6 is in the body's forward-carry.
- At this head: that section (49 checks), `tests/guard_pins.py`, `mutation_table.py --scope changed --base origin/main --max 0` (0 left), `structure.py` (re-recorded, nothing over main), `ci_predict.py` (no red), the null control (0 of 9228 values differ), the body lint (0 errors).

## Not yet read at this head

- `entities.py`: the learner census names `fold_aperture` as unlisted; its row in the registry is owed.
- Live review C1, blocking and open: the drift watch reads an unknown sun as dark (default install, no irradiance source). Being repaired: dark only where the sun is known, or by the sun's own position.
- The scoped gate. At the head before the last repair (`44c950a210`) it had passed up to `features_plan.py`: claims, closure self-test, validate, edge, backtest, env_drift, boost_drift_replay, optimality, plan_view, card, card_drift, frontend, features, arch_score, arch_score_head; `entities.py` passed there too.
- `features.py`: one check there (the aperture regression, "#36") was changed in the last commit and has not run in the whole script.
- The revert proof: It was taken at an earlier head with the checks in `features_surface.py` (killed), not yet with `features_model.py`.

## Next commands

1. `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh` (about 60 minutes with four cores).
2. `python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant 'custom_components/heatpump_optimizer/curve_learning.py:89 LINE_REVERT' --cmd 'python3 tests/features_model.py'`
3. In BODY.md replace `@HEAD@` and `@GATE@`; RESULT.md's first line becomes `Fix done: <sha>`; push the head to `handoff-wip/r13-learner-laws`.
4. `prepr.sh` with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` was refused by the session's permission check and has not run. It needs someone with the right to run it.

## Ruled out

- One threshold for the start counter and the booked heat (L4: a part cycle, or a minimum entered too high, would book no heat).
- Refusing a draw near the floor at the store (a fixed-speed pump's floor is its top).
- Proving a top with runs asked at the floor or under a low set-point (L5), or with 12 runs.
- The hour-ahead promise as a judge that can clear a day (L8).
- Seeding only the sun's means (L10).
- Judging the run window's samples by the running threshold: they are what can show the minimum wrong.

Open runs: none that another seat can read; the group is being finished by the same seat.
