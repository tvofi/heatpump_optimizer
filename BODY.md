WIP, stopped on a question. Every figure it cites is below.

Question: rule how the R11-D0-SOLVER-BASINS-P2 fix may land. The seven-start DHW seed set at head da351f7544cc6fce0a497e1f112076df6ff9999b closes D0-s1-01 and never ships a worse first space solve, but it needs both of the following, and neither is this seat's to decide:
(1) a raise of `tests/replay.py` COST_BUDGETS owner-2026-10-30-away cpu_ratio (589.6842), because the owner replay reads 573.5948 and 640.3057 (two runs) at main and 1022.8067 at the head on this box (wall 1321.6 s -> 1777.8 s), with no cheaper descent found (below); and
(2) a ruling on `tests/features.py`'s flat-fee null control (block `# --- #1 null control and directional shift at the solver`, check `a flat fee moves no energy INTO either half of the day`), which goes red on the Nehalem kernel at the head and stays green at base on all four kernels. This is carry 1's latent finding surfacing: the fee solve now reaches a LOWER objective (109.347722 against base 109.396637) with more night energy (18.723 -> 19.348 kWh), while the no-fee solve is unchanged (91.208254). Either the check is restated as a property the multi-start can guarantee, or the fix is refused. Editing a required check to make it pass is not mine to do.
The alternative to both is (B), recorded at #4197's stop: D0-s1-01 as an accepted residual at main's five-start set.

The DHW path's first space solve now seeds on the reference thermostat's energy, as the space-only path does. `_optimize_with_dhw` computes the reference (`_compute_baseline_power`) before the solve instead of after. It does not move with the plan (#2255), so the baseline cost reads the same array. The new `_dhw_space_starts` builds the initial start set: main's five starts (the guess, guess-energy bang-bang at 1.0x and 0.35x, half the headroom, all-off) plus thermostat-energy bang-bang at 0.35x and 0.20x, seven starts. Warm solves keep the guess alone. `_unique_starts` is the byte-identical filter both start-set builders now share (archscore `duplication_copies` flat).

Alternatives measured at 44bcd60824 and why each lost (`## Figures` rows P1-P4):
- Truncated-descent screening and iterated polish (#4197's payments, re-run on the current descent): neither reaches the winning basins.
- Five starts, two thermostat seeds in place of the guess and the guess-energy 0.35x start: regresses wood-coil-unsensed by +0.055895.
- Six starts, the guess dropped: replay cpu_ratio 763.4075 against 640.3057, within CI's budget. But the first solve is worse than base on the priced-stops scan (-8 degC 64.0454 against 63.9884, +2 degC 29.6221 against 29.6212). A seed set that ships a worse first solve is not a fix.
- Seven starts (taken): the first solve is equal or lower than base on every scan day and every probe cell, by construction, because it is a superset of main's set under an evaluation-only memo.

Combination matrix (D12): the seed builder runs only on the DHW path's initial space solve. Rows, each pinned by `tests/optimality.py`'s D0-s1-01 section: two-zone winter_typical and winter_moderate (the finder's cells), two-zone flat (null control), single zone 48 h flat, combi store behind a smart-write mixing valve and a 504 L buffer, priced switch stops, and wood DHW coil with its tank sensor read and absent. Each row is won by a different start of the set (probe P0). The DHW-absent path is untouched: `winter_single_no_dhw` is byte-identical, and `winter_two_zone_no_dhw` (may-drift) did not move. Cooling: no line of `optimizer.py` gates the DHW path on a cooling mode, so it is not reached.

## Head

da351f7544cc6fce0a497e1f112076df6ff9999b, measured on base 44bcd608243a2333aecde2f6be61460c67f2bc58 (origin/main at measurement), Haswell (OPENBLAS_CORETYPE pinned by `tools/audit/seat/cloud-setup.sh`) unless a kernel is named, 2026-12-10.

## Mutation proof

- `python3 tools/audit/seat/mutant_run.py --probe --diff 44bcd60824...HEAD --mutant 'custom_components/heatpump_optimizer/optimizer.py:5942 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/optimality.py'` (the only drawn LINE_REVERT; it drops the reference argument):
  `PROOF custom_components/heatpump_optimizer/optimizer.py:5942 LINE_REVERT: killed by tests/optimality.py, which the diff changed; green on the head and on an inert edit`
- HAND-OWED, the reason the fix states: in a `git archive` copy of the head, `_dhw_space_starts` was made to return without its two `ref_kwh` seeds. `PYTHONPATH=tests/hastub python3 tests/optimality.py` then reads `2 of 93 OPTIMALITY CHECKS FAILED`, exactly:
  `FAIL DHW winter_typical ... [shipped 88.534453, ... reaches 87.776365 ...]`
  `FAIL DHW winter_moderate ... [shipped 107.087218, ... reaches 106.856303 ...]`
  The head reads all 93 passed (rc 0).

## Unpinned sites

`ci_predict.py` at the head lists 6 added sites: optimizer.py:2130 CLAMP_DROP and RETURN_DEL, 2234 CLAMP_DROP, 2236 CLAMP_DROP, 2237 CLAMP_DROP, and 2250 RETURN_DEL. Each is left to `mutation-autofix` (its lane mutates `custom_components/`). `mutation_table.py --pin-killed` was not run in this stop (orchestrator NOTE CMD 3): it is owed before a review handoff. Carry: R11-D0-SOLVER-BASINS-P2 (pending owner ruling)

## Null control

- At the base, with the head's `tests/optimality.py`: `2 of 93 OPTIMALITY CHECKS FAILED`, the finder's cells only (winter_typical gap +0.758088, winter_moderate +0.230915). The flat cell and the five other D12 rows read gap +0.000000 at both ends.
- No-fee flat solve on Nehalem: objective 91.208254 at base and at head, day 42.973 and night 18.777 kWh at both (row F2).
- Arm-scan null mode (`cycling_cost` 0): every arm is one descent. `branch=False` and `excess=+0.0000` on all 11 days (row S3).
- Goldens: 34 byte-identical to the base. `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE` (row G1).

## Figures

- P0 `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_d0_solver_basins.py probe` at the base: every CELL and seed line equals #4197's stop to every printed digit. The winners are winter_typical refrank0.35 (d -0.758088), winter_moderate refrank0.2 (d -0.230915), flat-48h prod2, combi prod4, priced-stops prod1, wood-coil prod4, wood-coil-unsensed prod3, and flat prod1 among the production seeds.
- P1 `... r11_d0_solver_basins.py screen winter_typical winter_moderate flat` at the base: winter_moderate d +0.023270 / +0.166600 / +0.094731 at K 5/10/20, and flat d +0.061496 / +0.361327 / +0.200299. winter_typical reaches -0.760038 at K=5 but -0.342102 and -0.017428/-0.162045 at K 10 and 20, so no K reaches every winner.
- P2 `... r11_d0_solver_basins.py conv winter_typical winter_moderate flat` at the base: six polish restarts take winter_moderate prod2 107.0872 -> 107.0631 (the winner 106.8563 is not reached) and winter_typical prod3 89.3044 -> 88.3724 (winner 87.7764).
- P3 Seed-set variants on the eight probe cells, `harness record` first-call objective, scratch driver over `r11_d0_solver_basins.record` with an env-switched seed set (not landed): five starts wood-coil-unsensed 111.212520 against 111.156625; six and seven starts 87.776365 / 106.856303 on the finder's cells and the base value on the other six.
- P4 `python3 tests/replay.py --fixture tests/replay/owner-2026-10-30-away.json`, owner fixture cpu_ratio (budget 589.6842), one box, sequential runs: main 640.3057 (wall 1321.6 s, ref_ms 28.868) and 573.5948 (wall 1304.6 s, ref_ms 31.038); six starts 763.4075 (wall 1516.7 s, ref_ms 27.480); seven starts (head) 1022.8067 (wall 1777.8 s, ref_ms 25.096). Mean cycle CPU (cpu_ratio x ref_ms): main 18.49 s and 17.80 s, head 25.67 s, so x1.39 to x1.44. CI's owner draws span 383.1-453.8 (the comment above COST_BUDGETS), so the head projects to about 532-654 against 589.7.
- S1 `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_two_descent_arm_scan.py scan` at the base / head, shipped = min of the arms: -2 degC 42.8379 / 42.7804, +6 23.6738 / 23.6732, 0 degC 36.9038 / 36.9595, all other days equal. The first solve is equal or lower at every day (-2: 39.9377 / 39.7898; +6: 21.0491 / 21.0482). At 0 degC the first solve is equal (34.3986) and a later stage moves the shipped plan +0.0557. The same scan on the six-start tree read the first solve 64.0454 at -8 degC against the base's 63.9884.
- S3 `... r11_two_descent_arm_scan.py null` at the head: branch=False, excess +0.0000 on all 11 days.
- F1 `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tools/audit/seat/features_block.py --prelude 'from golden import make as _mk_golden, START as _G_START' "# --- #1 null control and directional shift at the solver"`: the base reads `ok` for the flat-fee null control on SkylakeX, Haswell, Sandybridge and Nehalem. The head reads `ok` on the first three and `FAIL ... [day 42.97 -> 41.97 kWh, night 18.78 -> 19.35 kWh under a uniform fee]` on Nehalem. Every kernel run then stops on the block's later `NameError: name '_Coord'`, which the prelude does not import (as in #4174).
- F2 `OPENBLAS_CORETYPE=Nehalem`, the block's `_fee_plan` solve reproduced (scratch driver): the fee-0.25 objective is 109.396637 at base (day 41.990, night 18.723, total 60.713 kWh) and 109.347722 at head (41.968 / 19.348 / 61.316). The head's fee solve is the lower-objective plan, which is carry 1's property.
- G1 `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/env_drift.py --all 44bcd608243a2333aecde2f6be61460c67f2bc58`: rc 0. Claimed: away_setback and mild_windy_rain. May-drift moved: shoulder_two_zone, tariff_plus_two_zone and winter_two_zone_dhw.
- G2 `golden.capture` objective per moved fixture, base -> head: away_setback 90.746806 -> 90.494591, mild_windy_rain 29.904430 -> 29.900871, shoulder_two_zone 10.692443 -> 10.691328, tariff_plus_two_zone 96.428956 -> 96.311509, winter_two_zone_dhw 88.534453 -> 87.776365. None is higher. confidence_margins, precip_snow and wood_coil are equal to the base.
- A1 `python3 tools/audit/archscore/score.py --diff 44bcd60824`: `Architecture score: dS +0.0000 NULL`.
- T1 `python3 tests/structure.py`: rc 0. module_excess_loc and class_excess_loc were re-recorded down, from the commit that pays optimizer.py's lines.

## Red checks

- `tests / fast (3.14)`: predicted red on CI's Nehalem draw, from `tests/features.py`'s flat-fee null control (F1). The cheapest detector is the one that found it here, `cloud-setup.sh --kernels` on the block, run before any push. No countermeasure is owed. The red is the question this stop asks.
- `replay` cycle_cost: owner cpu_ratio over its budget (P4), the other half of the question.
- `tests / mutation` at da351f7544cc: red by construction on the 6 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

- Carry 0 (D0-s1-01): closed at the head (null control and figures above), pending the ruling. Carry: R11-D0-SOLVER-BASINS-P2 (pending owner ruling)
- Carry 1 (the flat-fee finding): reproduced at the head on Nehalem (F1, F2). The wider set's fee solve is the lower-objective plan. Carry: R11-D0-SOLVER-BASINS-P2 (pending owner ruling)
- Carry 2 (the `warm` residual and the coordinator non-monotone stage): coord_all_features and coord_dhw are byte-identical at the head, so the recorded +0.4400 stage is unmoved by this diff. The same class reads at 0 degC on the arm scan (S1: equal first solve, shipped +0.0557), from a later stage's re-solve. R11-OUTSIDE-RUNS-RESIDUE is done, so this group keeps it. Carry: R11-D0-SOLVER-BASINS-P2 (pending owner ruling)
- Carry 3 (the `stress.py` budget ruling): the same question as P4's raise. Carry: R11-D0-SOLVER-BASINS-P2 (pending owner ruling)
- Carry 4 (two-descent solve above one arm alone): the instrument lands as `dev/audit/harnesses/r11_two_descent_arm_scan.py`. On the priced-stops cell production branches on every scanned day, and `_lowest_arm` ships the lowest arm. At the base and at the head the both arm is never above an arm alone (excess <= 0 on all 11 days). It was above on the six-start tree, +0.2914 at -8 degC. Days with no branch (pin releases, cap repairs) are excluded by `_first_solve_branches` by design. Carry: dismissed: `_lowest_arm` ships the lowest arm on every branched cycle the scan reads, and the unbranched cycles are R11-SEAM-solver-coopt's recorded scope

## Friction

- fixer.md-step-2: cost: the drawn LINE_REVERT at optimizer.py:5942 kills by a shifted positional argument, not by the seed set, so the reason-bearing proof is a hand mutant the instruments do not draw. Carry: dismissed: the hand mutant is recorded under `## Mutation proof`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
