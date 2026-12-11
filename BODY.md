R11-RED-4174-BISECT: CI's owner replay `cycle_cost` `cpu_ratio` moved from 383.1-455.5 (draws to 2026-11-20) to 527.4-612.3 (main's nightly `slow`, 2026-12-05 to 12-11) against the 589.6842 budget. Two merges moved it: 689f33e265 (#3736, R11-SEAM-solver) x1.19, and 8a3ed5e2e8 (#4070, R11-HOTFIX-SOLVE-COST) x1.14. Each is the price of a deliberate optimality or solve-work gain, so this is the raise arm (b). Both are declared in `COST_CUTS` with CI's own factors, main's nightly owner draws of 2026-11-18 to 2026-12-11 (28 rows) are appended to `tests/replay_cost_draws.tsv`, and `COST_BUDGETS["owner-2026-10-30-away.json"]` is re-derived by `derive_cost_classes`: `cpu_ratio` 802.1454 (floor 401.1), `loop_cpu_ratio` 0.2275. At that budget `headroom:cap_covers_the_budget` needs the replay job's `timeout-minutes` at 79 or more (60 before), so the job moves to 79. No production line changes. Seat identity is `hpo-fixer`, as the fire pins it; the brief's standing terms name `tvofi`: pending owner confirmation.

## Head

The code head ffab2b1d987067aa80ea9d5a185c0bd95162b7fd on `handoff/r11-red-4174-bisect`, cut from origin/main 9fcab2c0e8157314b64b189c7b084859d300a86b (main's tip at 2026-12-11T07:22:45Z). Every box figure below was taken 2026-12-11 between 07:39Z and 09:59Z.

## Mutation proof

n/a: no production line changes. The re-derived figures are pinned by `cycle_cost:class_rule`, which re-derives every `COST_BUDGETS` entry from `COST_DRAWS` through `COST_CUTS`. Dropping the 8a3ed5e2e8 cut and leaving the budget at 802.1454 makes it name `COST_BUDGETS['owner-2026-10-30-away.json']['cpu_ratio'] 802.1454 is not the rule's ...`. Leaving `timeout-minutes: 60` with the new budget makes `headroom:cap_covers_the_budget` print `lane wall time 3736.2 s > 0.8 x (60 min - 20 s) = 2864.0 s; raise the replay job's timeout-minutes to at least 79` (run at this head before the cap edit).

## Null control

At 9fcab2c0e8 (the base) the same rule reads `{'cpu_ratio': 589.6842, 'loop_cpu_ratio': 0.2154}`, the recorded budget. So the rule reproduces the old figure before re-deriving it.

## Figures

Bisect, step 1, CI. `fetch_main.py` (scratch; lists ci.yml and nightly.yml runs on `branch=main` created 2026-11-17..2026-12-12 and parses each `tests / replay` and `slow` job log with `replay_draws.parse_log`). The owner clean draws, ordered by first-parent position, `cpu_ratio` (ref_ms), main nightly `slow`:
- before 689f33e265: 11-17 422.6 (44.8), 437.5 (37.3); 11-18 419.0 (40.0), 411.6 (46.9), 455.5 (30.5); 11-19 404.8 (30.3); 11-20 429.0 (22.9) at 9d65fe80b0
- 689f33e265 to 8a3ed5e2e8: 11-21 508.0 (23.2) at 053c33bcc6, then 453.0-549.8 through 12-04 2747609a02 513.7 (24.1); 16 draws
- after 8a3ed5e2e8: 12-05 550.6 (47.8), 543.5 (30.2) at d0f1058f4f; 12-06 612.3 (23.3); 12-07 605.5 (21.0), 580.2 (20.7); 12-08 608.0 (23.6); 12-09 579.7 (24.4); 12-10 527.4 (31.1); 12-11 607.2 (20.6)
- At the ref23 class alone: 429.0 -> 508.0 across 9d65fe80b0..053c33bcc6 (only 689f33e265 touches `custom_components/` there), 513.7 -> 612.3 across 2747609a02..3f27f27d60.

Bisect, step 2, box: `PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json`. Each tree is a worktree at the commit, four runs at a time on one 4-core Linux box, OPENBLAS_CORETYPE=Haswell. The box's ruler moves 31-51 ms between concurrent runs, so commits are compared on cycle CPU = `cpu_ratio` x `ref_ms` (ms), with `cpu_ratio` (`ref_ms`) shown:
- batch 1: 18a60ea5f6 (689f33e265^1) 394.85 (36.64) = 14467 | 689f33e265 336.40 (50.94) = 17136 | d0f1058f4f 616.71 (34.76) = 21437 | 37086c73d8 (#4013) 626.86 (34.54) = 21652
- batch 2: 2747609a02 429.61 (46.98) = 20183 | d0f1058f4f 525.91 (43.03) = 22630 | a181b4980a (#4014) 714.80 (32.49) = 23224 | 3f27f27d60 (#4114) 713.21 (31.74) = 22637
- batch 3: 994c37c4c5 (ea62d58ade^1) 545.07 (33.75) = 18396 | ea62d58ade (#4037) 566.57 (31.92) = 18084 | 53ff7caacb (8a3ed5e2e8^1) 517.06 (34.94) = 18066 | 8a3ed5e2e8 (#4070) 419.09 (48.33) = 20255
- batch 4: 53ff7caacb 541.29 (30.76) = 16650 | 8a3ed5e2e8 607.80 (31.17) = 18945 | 9fcab2c0e8 571.53 (33.58) = 19192 | the refuted candidate below 587.29 (32.37) = 19011
- Null control for the spread: d0f1058f4f against itself across batches 1 and 2, 21437 vs 22630 (5.6 %). Within a batch: 689f33e265/18a60ea5f6 1.18x; 8a3ed5e2e8/53ff7caacb 1.12x and 1.14x; #4037 0.98x, #4013 1.01x, #4014 1.07x then #4114 0.97x, all inside the spread.
- So the commits are 689f33e265 and 8a3ed5e2e8. Every other `custom_components/` merge in 2747609a02..3f27f27d60 reads flat.

Code paths:
- 689f33e265: `_space_only_starts` adds the price-ranked seeds at the reference's own energy and `_lower_bound_start`. The all-off plan also rides into `_commit_runs` beside the descent's run. Its gains are #3736's: D0-s3-02 `summer_negative_gap_cells` 17/60 -> 0/60, D0-s2-01 `census_cells_all_but_one_start_zero[prod]` 32 -> 4 (its body's harness lines).
- 8a3ed5e2e8: a descent prices the capacity threshold as `tariff.threshold_excess`'s softplus, which is positive on every window. A plan under the owner's threshold (the fixture sets `peak_tariff_enabled`, 15-min windows, 45/kW) then has every window's excess under `_PEAK_TIE_BAND`. It reads as a tied plateau and takes `_smooth_topk_sum`'s 64-step bisection where the hard hinge took the no-excess exit. Its gain is #4070's: committed evaluations on shoulder/tariff+pv+cycle 0.572x-0.755x the hard hinge's on four kernels (its body).
- Per-call price, `timeit` over `peak_cost_batch` on a 40 x 96 batch at 9fcab2c0e8, threshold 3 kW, baseline 0.5 kW, `PeakBilling(3.0, 45.0, 15, 0.25, 3, 0)`: rows drawn in 0-2.45 kW read 2907.6 us under `DESCENT_HINGE_KW` and 14.9 us hard; 2.4-2.5 kW 2120.4 us and 14.9 us; 1-5 kW (windows above) 1249.1 us and 1044.2 us.

Refuted fix (arm a), measured and not kept: zero the softplus 50 widths or more below the threshold (`np.where(z > -50, ...)`), restoring the no-excess exit there. On the batch above, 0-1.5 kW rows went 3159.8 -> 118.4 us. The owner replay read 19011 ms against main's 19192 in the same batch (0.99x, inside the 5.6 % spread), because the descent's plans sit within 0.1 kW of the threshold, where the plateau path still runs. Removing that path changes the descent's objective, which is #4070's approved design (344738bb), so it is left as the residual below.

Re-derivation, `PYTHONPATH=tests/hastub:tests python3 -c "import replay as R; print(R.derive_cost_classes(R.cost_draws(), 'owner-2026-10-30-away.json')[2])"`: `{'cpu_ratio': 589.6842, 'loop_cpu_ratio': 0.2154}` at the base and `{'cpu_ratio': 802.1454, 'loop_cpu_ratio': 0.2275}` at the head.
- The cut factors follow 2c84a85c8c's rule: the geometric midpoint of the clean owner draws after `from` over that of the draws before it, back to the previous cut. 689f33e265: (452.97-549.79, 16 jobs) / (383.13-455.53, 29 jobs) = 1.1945. 8a3ed5e2e8: (527.44-612.27, 9 jobs) / (452.97-549.79, 16 jobs) = 1.1388. Their product, 1.360, against the box's 1.18 x 1.13.
- `from` is each merge's commit time, as for 2c84a85c8c.

Controls, `PYTHONPATH=tests/hastub:tests python3 -c "import replay as R; print([n for n, ok, d in R.controls() if not ok])"` at the head: `[]`. `budget_wall_s()` 3736.2 s (62.3 min).

`python3 tests/structure.py`: STRUCTURE RATCHET PASSED. `python3 tools/audit/archscore/score.py --diff 9fcab2c0e8`: `Architecture score: dS +0.0000 NULL`. `tests/closure.py select`: `MODE: FULL` (the diff touches `.github/workflows/tests.yml`, a gate file).

## Raise justification

Payments tried: four, each below with why it was not taken.
- (1) Arm (a) at 8a3ed5e2e8's cause, the 50-width zero above: replay 0.99x, inside the spread, so no payment.
- (2) Bypassing `_smooth_topk_sum` for a plateau of sub-band softplus values: it changes the objective every descent minimizes, which is #4070's design (344738bb) and its four-kernel evaluation proof. That is not this seat's to re-cut; see the residual.
- (3) Narrowing #3736's starts: refused by the brief (D0) and by #3736's own record (its variants A, B and L each reopen a finding).
- (4) Keeping 589.6842: 9 of 22 pull-request owner draws of 2026-12-10/11 and 4 of 9 main nightly draws since 12-05 are over it, at code main carries.

The rule's own output is the raise; the timeout raise to 79 is the least `headroom_offenders` accepts at it.

Architecture score: dS +0.0000 NULL

## Residual

- The softplus descent hinge's plateau cost, `tariff.threshold_excess` with `_plateau_aware_topk_sum`/`_batch`. Precondition: a capacity-tariff install whose descent plans sit just under the threshold. Measure first with `peak_cost_batch` timeit, sub-threshold rows against hard, 2.1-2.9 ms against 0.015 ms per 40 rows at 9fcab2c0e8. Re-measure at your merge base, and keep #4070's four-kernel evaluation proof (stress (g2)) as the control for any change to the tie rule under a hinge. Carry: dismissed: pending orchestrator ruling, no live roster group owns the solver seam at roster 18a5aed0b6

## Red checks

`tests / replay` is not in `merge_train.py owed-reds` (`tests / mutation`, `tests / typing`, `validate / validate-hacs`), so it is owed no answer. Main is red only on the features freeze (`tests/features.py`), inherited, fixed by #4238.

Root cause of the escape (defect-root-cause.md):
- Cause: two merges raised the owner level with no `COST_CUTS` entry. #3736's first-handoff replay read 443.7 over the then 332.8, on a base before #3725. #4070's read 600.7 over 589.7 and was re-run green (run 47250309702, attempt 2).
- Process state (c): the lane ran and was read. But it is unrequired, and its draws spread about 1.4x across runner rulers (main's nightly 527.4-612.3 at one code), so a level step that leaves part of the band green is re-run green, and the table that `level_shift_offenders` grades is refreshed only by a re-record.
- Cost test, per release cycle (about four weeks): three undeclared owner level steps (2c84a85c8c, 689f33e265, 8a3ed5e2e8), each costing two fixer seats (about 3 h each) plus re-run replay jobs (about 30 min each). Against that, a nightly step appending the night's `slow` draw and running `level_shift_offenders` costs about one minute a night.
- The countermeasure pays for itself and is owed; it is not built in this seat (step 2: a separate seat). Carry: dismissed: owed to the round's RCA seat, not this fixer, by defect-root-cause.md step 2

## Forward-carry

none

## Friction

- fixer-identity: contradiction: the fire pins git identity `hpo-fixer`, the brief's standing terms `tvofi`; this seat used the fire's. Carry: dismissed: pending owner confirmation, recorded here only
- prepr-closures: cost: run with `PREPR_SKIP_CLOSURES=1 PREPR_SKIP_CODE=1` per the owner ruling; `closures-autofix` covers the pull request. Carry: dismissed: the owner's standing ruling, nothing to route

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
