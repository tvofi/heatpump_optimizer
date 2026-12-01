# R11-OWNER-BOOST-DURATION: blocked on the tail walk's BOUND

Question: The design makes `dev/audit/harnesses/boost_press_tail_walk.py`'s BOUND (each scaled press arm's |worst| no larger than `press_120x1_full`'s) an exit that gates this handoff, and at the build it fails on 6 of 7 production arms, including `press_30x1` and `press_10x4`, whose boosted sums never reach two hours, so remedy A leaves their code path as the round-10 formula has it and the bound fails there at the base too. Which gate does the owner want: (a) keep remedy A and restate BOUND as "no production arm walks further than the same arm at the base" (the 240 and 480 arms then have no base twin and need their own bound), (b) the design's fallback (settle_tail as at the base, space pills capped at 2 h, DHW 2/4/6/8 h), which leaves 30x1 and 10x4 failing BOUND as they do at the base, or (c) another bound? The build is otherwise complete at the head below; nothing is handed off until this is ruled.

## The measurement

`PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/boost_press_tail_walk.py production full`, run at `0ca2fd00fd` (the head below differs from it in boost.py only by `overlay_start` taking the overlay's end and `_restored_length` taking an absent record, neither on the tail's path: `git diff 0ca2fd00fd HEAD -- custom_components/heatpump_optimizer/boost.py`). Exit 1. Each arm's `worst` (the largest signed excursion of a later 03:00 `house_heat_loss_scale` row from the row before the first boost day):

| arm | production (remedy A) | full (12 h from every end) |
|---|---|---|
| press_10x1 | +0.0023 | +0.0046 |
| press_30x1 | -0.0119 | +0.0051 |
| press_60x1 | -0.0076 | -0.0039 |
| press_120x1 | -0.0076 | -0.0039 |
| press_10x4 | -0.0071 | -0.0039 |
| press_240x1 | -0.0094 | -0.0053 |
| press_480x1 | -0.0194 | -0.0094 |
| freeze_480x1 (no boost heat) | -0.0170 | -0.0063 |
| null_no_boost | +0.0024 | |

`BOUND press_<arm>_production` against `press_120x1_full`'s |-0.0039|: PASS 10x1 only; FAIL 30x1, 60x1, 120x1, 10x4, 240x1, 480x1. `PRODUCTION: DIFFERS to full on 0 of 14 arms`.

Why 30x1 and 10x4 read as the base does, by the code rather than by a base run (a base run of the harness has neither the 240/480 arms nor the duration press; its BOUND printed and never exited, "the round-11 precondition a scaled formula must meet"): each day's three presses start at 07:00, 12:00 and 18:00; a 30-minute press owes a 3.68 h tail, spent before the next press, so every sum is 30 min; 10x4's sums reach at most 120 min. `settle_tail` below `BOOST_MAX` is the base's formula, and below two hours remedy A changes nothing (`tests/boost_duration.py`: "remedy A's tail: 12 h at 2 h (unchanged)..."; the features block's table, 1.5 h to 12 h at 0-120 min, unchanged). The control that would separate it: the same two arms under the base's `slope6h` policy (`... boost_press_tail_walk.py slope6h full`), whose `_scaled` is unchanged below two hours.

The longer tails walk further, not less: `freeze_480x1_production` (the house on the plan, only the freeze differs) reads -0.0170 against `freeze_480x1_full`'s -0.0063. A longer freeze leaves the learner fewer, later samples, and that selection alone moves the scale.

## State of the build at the head

Everything else the brief and the design owe is built and pushed here (`git log origin/main..HEAD`): the length, `extend`, bounds, the `set_boost` service, the switch attributes, persistence, remedy A, the card's boost row, strings in en/sv/de, services.yaml, README and docs/dashboard-card.md, `tests/boost_duration.py` (42 checks; 17 of 19 red at the base), `tests/card.mjs` (21 boost checks), five claimed card_drift states plus `editor_schema` (44 of 50 identical), three P9 grid cells in `tests/card_browser.mjs` (green), `dev/audit/harnesses/boost_duration_mutants.py` (18 mutants, each killed; M0 clean), the mutation ledger consistent (`completeness_problems` []), `tools/audit/archscore/score.py --diff f2d001c5ba` dS +0.0000 NULL, structure ratchet passed, the pinned mypy census clean, `tests/entities.py` 2826 of 2826, `tests/block_duty.py` 161 of 161, `tests/boost_drift_replay.py` 46 of 46.

One raise is in the diff, approved under the owner's scope-all mandate 6893738184: `tests/ci_budgets.json` `script_runs_per_push` 60 -> 62 and `script_runs_full_case_pr` 72 -> 74, for the new script (reason in commit 04d4f15c65).

Under (b) the diff changes in `boost.py` (`settle_tail`, `freeze_end`, `_SETTLE_CAP`, the store's `ahead_h`), `const.py` (`BOOST_SPACE_SETTLE_TAIL_MAX_HOURS` goes), `services.py` (a `boost_space_cap` refusal), the card's space row (one pill), the features pins this branch restated, and the docs.
