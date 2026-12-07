R11-REINTAKE-dhw-seeds (D0-s1-01, verified medium, class P4; judge record `dev/audit/rounds/round11/J/reintake1/JUDGE-reintake-b1.json` at 1ae846ba9a). The two-zone DHW solve's first space multi-start (`HeatPumpOptimizer._solve_space` through `_relaxed_plans`) anchored its bang-bang seeds on the smooth price guess, while the space-only path anchors on the reference thermostat's demand (`_compute_baseline_power`). It shipped plans 1.043 (winter_typical) and 1.066 (winter_moderate) objective units above a feasible plan the same call reaches from extra seeds.

The `stress.py` budget ruling lands here: a raise to the measured allowance values under mandate 6893738184, with one row above DETECTION_TARGET 2.0, shoulder/tariff+pv at 2.10 evaluations and 2.11 simulate steps (the orchestrator's answer, 2026-12-06T22:25Z, option 1). This head repairs the reds of #4174 at 88ea84178d (board CONTINUATION 2026-12-07T03:10Z). Four rulings are open, in BLOCKED.md on refs/heads/handoff-wip/r11-reintake-dhw-seeds: the flat-fee null control, the owner replay cost, the seven sub-2.0 allowance rows, and the CPU ceiling at the merge push.

- `tests/stress.py`: `work_channel_factor` generalises `simulate_work_factor` to both count channels. A budget-table row may carry `evals_allowance` and/or `simulate_allowance`, each `{factor, baseline_below}`, which expires once the live baseline reads the post-change count. `budget_table_problems` refuses a factor at or above DETECTION_TARGET on either channel. Self-test (e2) runs per channel: excused pre-change, inert post-change, no other scenario widened, malformed refused (NaN, missing `baseline_below`, factor = DETECTION_TARGET). All of (e2) passes at the head.
- `tests/stress.py`: `OVER_TARGET_ALLOWANCES` names the only (scenario, channel) pairs the table check admits at or above DETECTION_TARGET, each with its ceiling: shoulder/tariff+pv, `evals_allowance` 2.10 and `simulate_allowance` 2.11. Its comment carries the expiry: the row is live only while the baseline reads the pre-change count, then the scenario is judged at 1.80x again. The self-test checks that the named rows are admitted at their ceilings, are refused 0.01 past them, and that any other row at 2.0 or 2.10 is refused on either channel.
- `tests/stress_budgets.json`: eight allowance rows. Each factor is the largest ratio measured on a byte-equal plan across SkylakeX, Haswell, Sandybridge and Nehalem, rounded up to 0.01. Each expires at the geometric mean of the highest pre-change and lowest post-change count. The rows: flat/2z/dhw 1.89/1.91, shoulder/tariff 1.89/1.89, shoulder/tariff+pv 2.10/2.11, shoulder/tariff+pv+cycle 1.88/1.90, winter/tariff and winter/tariff+pv 1.90/1.93 (evals/simulate), and summer/2z/dhw, summer/2z/dhw/pin-off, summer_negative/2z/dhw 1.86 (evals only).
- `tests/stress_budgets.json`: every `ratio`, `rss_peak_mb`, `rss_attrib_mb` and `traced_peak_mb` leaf is main's again (578ebe43c3). `SOLVE_BUDGET_RATIO` 244.07 and `SWEEP_BUDGET_RATIO` 52.44 are main's again. 88ea84178d's whole-table re-record on this cloud box wrote `rss_attrib_mb` 0.0 on every row, which `budget_table_problems` refuses, and raised every CPU and peak cap.
- `tests/stress_budgets.json`: main's expired wood-two-tank `simulate_allowance` (3.25, below 68093) stays as recorded. `OVER_TARGET_ALLOWANCES` names it as main's own row, so the table check admits it. Main's baseline reads 141504 on all four kernels, so it is inert.
- One seed builder, `optimizer._space_starts` (renamed from `_space_only_starts`), serves both paths. The DHW path passes `headroom`, the space power its fixed hot-water plan leaves: the thermostat reference is read inside it, and every seed is cut to it. The DHW path's earlier guess-energy seeds (bang-bang at the guess's energy and at `_LOW_ENERGY_START_FRACTION` of it, and the half-headroom start) stay in the set beside the thermostat's. A warm-started call keeps its one start.
- `_optimize_with_dhw` computes the reference thermostat once, before the space solve. The same arrays serve the savings baseline, which used to recompute them after the solve.
- The space-only path calls the builder with no `headroom`, so its start set is unchanged. Every DHW-off golden fixture is byte-identical to the merge base.
- Ledger: `_space_only_starts.RETURN_DEL.a961eef1` moves to `_space_starts.RETURN_DEL.a961eef1` (the digest hashes the unchanged `return list(unique.values())` line). `HeatPumpOptimizer._solve_space.CLAMP_DROP.3e70cd99` and `.GUARD_OFF.e07892d4` are deleted: their lines, the old inline seed block, are gone (`ci_predict.py` STALE PIN).
- `tests/features.py`'s stubbed `_solve_space` block hands the new argument, and its cold-start check is rewritten. It now asserts that the starts are `_space_starts`' own, that one of them is the reference cut to the headroom, that each lies inside the call's bounds, and that the all-off start comes last. The file's line count is unchanged (frozen at 106452).

Alternatives measured (`r11_dhw_seeds_sweep.py cells`, 64 DHW cells, shipped `objective_value` against the merge base):
- A. The thermostat seeds replace the guess-energy ones: 20 cells down, 12 up, sum -1.864, CPU x1.17. flat/dhw-48h rises +0.505 and the flat two-zone null +0.1185. `stress.py`: 4 of 123 fail. A re-plans 21 scenarios (33 of 54 judged, floor 40), and the sweep costs 53.28x against 52.44x.
- C. Thermostat seeds plus the half-headroom start: 19 down, 8 up, sum -2.585, CPU x1.27. The flat null still rises +0.1185.
- D. B without the half-headroom start: against B, 1 down, 5 up (flat/dhw-48h +0.386).
- B (this head): 18 down, 2 up, sum -2.642, CPU x1.70. The first call's candidates are a superset of main's on every unpinned cell, and no flat cell moves.
- The per-seed winners: each first-call candidate was refined alone, over the 40 optimizer.py cells. Every seed in B is the unique best on some cell (low_E winter_typical 2z, deep_E winter_moderate 2z, ranked_E winter_extreme 2z, seed_power winter dhw-48h, half shoulder dhw-48h, lower flat dhw-24h). So no subset keeps the objective at a lower descent count.

## Head

`6d04ae288f426bc05d8c5ba9304512ad6535371b`. It is #4174's head `88ea84178d` plus `5fe9fcccfb` (stress table and constants restored to main's, allowance rows kept) and `6d04ae288f` (four mutation pins). origin/main is `578ebe43c3` (the merge base, 0 commits behind; nothing to merge) at 2026-12-07T05:35Z (`date -u`).

## Mutation proof

Failing test first. tests/optimality.py's section `the DHW path's space multi-start brackets the thermostat and guess anchors (D0-s1-01)` solves each row and races its first DHW-path `_multi_start_minimize` call against the same call with the thermostat and guess anchors added. With the head's file:
- at main `0718b3c629`: `2 of 93 OPTIMALITY CHECKS FAILED`, exactly `DHW winter_typical` (`gap=+0.758088`) and `DHW winter_moderate` (`gap=+0.230915`);
- at the head: `ALL 93 OPTIMALITY CHECKS PASSED`.

`mutant_run.py --probe --diff 0718b3c629...HEAD --mutant '<site>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/optimality.py'`:
- `PROOF custom_components/heatpump_optimizer/optimizer.py:2230 GUARD_OFF: killed by tests/optimality.py, which the diff changed; green on the head and on an inert edit`. Applied by hand, it fails `DHW flat` (gap +0.118517): the guess anchors reach that plan.
- `PROOF ...:2211 GUARD_OFF` and `PROOF ...:2212 STMT_DEL`: the reference is read inside the headroom.
- `PROOF ...:2234 CONST_SWAP` (half-headroom 0.5 -> 1.0): `DHW flat-48h` gap +0.374575. `PROOF ...:2234 STMT_DEL`.
- `PROOF ...:5925 STMT_DEL` (the reference computed before the solve) and `PROOF ...:5665 LINE_REVERT`. `ADVISORY ...:5933 STMT_DEL rule C: the mutant edits no line the diff added`.
- Hand mutant, the predicate itself (`_solve_space` hands `guess` where it hands `reference_power`): `DHW winter_typical` gap +0.740660 and `DHW winter_moderate` +0.230915 fail. The existing ftol check fails too.

The fast block's command reads `env PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude 'import profiles as _mb_profiles' --prelude 'from heatpump_optimizer.optimizer import HeatPumpOptimizer as _MbOpt, OptimizationConfig as _MbCfg' '# The nested closure that priced space around a fixed DHW schedule' 'R.section("#224 stage 4 A-half'`:
- `PROOF ...:2236 CONST_SWAP: killed by tests/features.py, which the diff changed` and `PROOF ...:2236 STMT_DEL` (the headroom cut);
- the hand mutant above fails its cold-start check (no start equal to the reference cut to the headroom).

- The vacuous probe's rule C lines at this head, `mutant_run.py --probe --diff 578ebe43c3...HEAD --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/optimality.py'`:
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:5124 LINE_REVERT: killed by tests/optimality.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:5125 LINE_REVERT: killed by tests/optimality.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:5666 LINE_REVERT: killed by tests/optimality.py, which the diff changed; green on the head and on an inert edit`
- `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/optimality.py,tests/features.py` at `5fe9fcccfb`: `PIN KILLED: 4 pinned, 0 left unpinned`, each `killed by tests/features.py` (`optimizer.py:2215 GUARD_OFF`, `:2216 CLAMP_DROP`, `:2234 GUARD_OFF`, `:2240 CLAMP_DROP`). Null control: `optimizer.py:139 NULL_COMMENT survived tests/optimality.py` and `survived tests/features.py`; both baselines `rc=0 failed=0`. The run over every closure driver, without `--scripts`, timed out at 3000 s on its baselines.

## Unpinned sites

none: the four sites #4174's `tests / mutation` named are pinned in `tests/mutation_ledger/killed_by/optimizer.py/` (`_space_starts.GUARD_OFF.acaf7710`, `.GUARD_OFF.acaf7710~2`, `.CLAMP_DROP.796dc0ca`, `.CLAMP_DROP.a37320b6`).

## Null control

- The flat two-zone row: it passes at main (gap +0.000000), because with no price spread the thermostat anchors open no basin. The finder's harness reads flat at 0.255775 at main and at the head (best `global`).
- DHW off: `env_drift.py --all` reads every DHW-off fixture (`winter_single_no_dhw`, `winter_two_zone_no_dhw`, the `valve_storage*`, `wood_two_tank*` and `valve_upper_direct_slab` fixtures) byte-identical or `did not move here`.
- The D12 rows (`flat-48h`, `combi`, `priced-stops`, `wood-coil`, `wood-coil-unsensed`) pass at main and at the head.
- `stress.py` at the merge base, same box: the five checks the head fails all pass. The worst scenario is shoulder/tariff+pv+cycle at 206.6x, budget 268x.
- The stress table: `budget_table_problems` over the committed table returns `[]`, and `stress.load_budget_table()` loads 54 rows. At 88ea84178d the table returned problems for every `rss_attrib_mb` 0.0 row.

## Figures

This pass, at `5fe9fcccfb` and `6d04ae288f`, merge base `578ebe43c3`, this cloud box (4 cores), OpenBLAS Haswell unless named:
- `budget_raise_gate.file_raises('tests/stress_budgets.json', <merge base>, <head>)`: 30 RAISE lines, every one an allowance leaf (`*.evals_allowance.*`, `*.simulate_allowance.*`) of the eight rows in `## Raise justification`. No `ratio`, `rss_*` or `traced_peak_mb` leaf. At 88ea84178d it listed 175.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D9/h7_memory_gate.py`: rc 0, `RESULT attrib_fail_threshold_mb=20.55 MiB`, `RESULT traced_fail_threshold_mb=5.145 MiB`, `clean_attrib_rule_fires=False`, `inject2x_attrib_rule_fires=True`. At 88ea84178d (CI job 146341097456) it exited 1 at line 209.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED` (88ea84178d: 12 of 112 failed).
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 449 checks PASSED` (88ea84178d: comment ratchet `tests/stress.py long units 95 -> 96`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 2898 ENTITY CHECKS PASSED`, both budget-table checks `ok` (88ea84178d: 2 of 2898 failed, those two).
- The flat-fee null control (`tests/features.py`, "a flat fee moves no energy INTO either half of the day"), driven alone through its own arithmetic (golden flat scenario, `optimize()` with and without +0.25 on every price, kWh per half-day). Rule: day and night each at most 0.5 kWh over the no-fee plan.
  - Head: day 42.97 -> 46.65 on SkylakeX, Sandybridge and Nehalem (FAIL); 42.97 -> 43.06 on Haswell (PASS).
  - Main `578ebe43c3`: 42.97 -> 41.99 on all four kernels (PASS).
  - SkylakeX objectives with the fee: main 109.396637 (60.713 kWh), head 109.328011 (63.285 kWh). Without the fee both read 91.208254. Not repaired: BLOCKED.md question (A).
- `OPENBLAS_CORETYPE=SkylakeX PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json`, main and head side by side. Main: `cpu_ratio` 576.38 (ref_ms 29.41, 1535.8 s). Head: 1575.08 (ref_ms 22.95, 3023.9 s). That is 2.73x the ratio and 1.97x the wall clock. CI job 146341097441 read 1330 against the 589.7 budget. Not raised: BLOCKED.md question (B).


The fix's figures, measured at `b108652129`, merge base `0718b3c629`, `date -u` 2026-12-06T17:09:57Z, OpenBLAS Haswell unless named. Kept from #4174's body; this pass changed no line under `custom_components/` and re-took none of them.
- Finder's harness `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D0/s1/race.py --cell optimizer.py/<p>/twozone-dhw-24h` (in tree). Rule: gap = f_prod less the best feasible challenger of the same call.
  - At main: winter_typical 1.04297 (best `seeds`), winter_moderate 1.06599 (best `warm`), flat 0.255775 (best `global`), equal to the judge's.
  - At the head: winter_typical 0.0580915 (f_prod 88.534453 -> 87.776365); winter_moderate 1.12748 (f_prod 107.087218 -> 106.856303); flat 0.255775 (f_prod 108.632169, unmoved).
  - winter_moderate's harness gap rises because `warm` polishes from the best challenger, and the challengers start from production's now larger candidate set. `warm` now reaches 105.729 (main: 106.021). Against main's recorded best, the shipped plan's gap is 0.835.
- `PYTHONPATH=tests/hastub python3 tests/optimality.py`: head `ALL 93 OPTIMALITY CHECKS PASSED`; main with the head's file `2 of 93 OPTIMALITY CHECKS FAILED`.
- `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/optimality.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none`. That run was at the file's 3-row revision; the five later rows ran on Haswell only.
- `python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py cmp <base> <head>` over `... cells` at the merge base and at B. Rule: every DHW cell of `dev/audit/rounds/round11/D0/s1/cells.py`; a delta under 1e-6 counts as same.
  - `cells=64`, `obj_down=18`, `obj_up=2`, `obj_same=44`, `sum_dobj=-2.6423`, `cpu_base=99.0`, `cpu_head=168.8` s (provisional, shared box).
  - Up: coordinator.py/summer_negative/coord_all_features +0.4400 (the first call's gap fell, 0.243 -> -0.045) and optimizer.py/shoulder/pinned-dhw-24h +0.0028. The pinned cell's guess-energy seeds read the pinned guess, where main read the pre-pin one.
  - CPU by arm: twozone x1.80, wood-coil x2.22, dhw-48h x1.47, coord_dhw x1.23, coord_all_features x1.20.
- `stress.capture_work_rows` on origin/main `0dca3ae40a` and on the head, under `OPENBLAS_CORETYPE` SkylakeX, Haswell, Sandybridge and Nehalem. It counts integers, so box load does not move it. Rule: a scenario over 1.80x on a byte-equal plan (objective within 1e-6). shoulder/tariff+pv on SkylakeX: evals 1268 -> 2662 (2.099x), simulate 5826120 -> 12252456 (2.103x), objective 13.031796647591033 on both sides. Every other row is under 2.0: the largest are shoulder/tariff+pv on Haswell (1.913x evals) and winter/tariff on Haswell (1.923x simulate).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all`. Haswell: 4 unclaimed before the claims (`away_setback`, `capacity_tariff`, `horizon_48h`, `mild_windy_rain`), now claimed. `OPENBLAS_CORETYPE=SkylakeX`: the same four `CLAIMED`, `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE`, rc 0.
  - `r11_dhw_seeds_sweep.py fixtures <names>` (the capture's `objective_value`): every moved fixture is lower. away_setback -0.2228, capacity_tariff -0.0712, horizon_48h -0.1641, mild_windy_rain -0.0021; the may-drift movers capacity_tariff_15min -0.0900, precip_snow -0.0070, shoulder_two_zone -0.0011, tariff_plus_two_zone -4.6403, winter_two_zone_dhw -0.7581.
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=0718b3c629 ./tests/run.sh`: `MODE: SCOPED -- 34 script(s) run, 6 scoped out`. That run went red on `features.py`, `entities.py`, `doc_claims.py`, `structure.py`, `harness_headers.py` and `stress.py`; the first five failures were fixed and each script re-run at this head.
  - `tests/features.py`: `ALL 6460 FEATURE CHECKS PASSED`. `tests/entities.py`: `ALL 2896 ENTITY CHECKS PASSED`.
  - `tests/doc_claims.py`: `ALL 449 checks PASSED`. `tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`.
  - `tests/structure.py`: rc 0, with `module_excess_loc` 21670 -> 21668 and `class_excess_loc` 16992 -> 16975 recorded, the reason in the commit.
  - `stress.py` stays red, as above.
- `python3 tools/audit/archscore/score.py --diff 0718b3c629`: `Architecture score: dS +0.0000 NULL`.
- `tests/closures.json`: `tests/derive_closures.sh --single tests/optimality.py` (`ci_predict.py` UNDER-SCOPED: the file now imports `tests/golden.py`).

## Combination matrix (D12)

The change reaches one seam, the DHW path's first space multi-start. Rows are tested by tests/optimality.py's D0-s1-01 race unless named:
- DHW off, any plant: unreached. The space-only starts are unchanged, and the DHW-off fixtures are byte-identical.
- DHW on, single zone: rows `combi` and `flat-48h`; fixtures `horizon_48h`, `mild_windy_rain`, `away_setback` and `capacity_tariff` (claimed, all lower), and `winter_single_dhw` (byte-identical).
- DHW on, two zones: rows `winter_typical`, `winter_moderate`, `flat` and `priced-stops`.
- Buffer and mixing valve: `combi` (smart_write, 504 l) and `wood-coil` (manual valve, 750 l buffer).
- Secondary heat, wood: `wood-coil` with the wood-tank sensor read (`_wood_covered_share` scales the thermostat seeds; 12 candidates), and `wood-coil-unsensed` with it absent (9 candidates).
- Combi hot-water store: `combi`.
- Priced switch stops (`_relaxed_plans`' second descent): `priced-stops`.
- Manual pins: `pinned-dhw-24h` in the sweep (1 cell up, +0.0028); `tests/manual_plan.py` in the scoped gate.
- Control surface (coordinator): `coord_dhw` and `coord_all_features` in the sweep.
- Emitters and optional sensors other than the wood tank: the builder reads neither.
- Cooling: unreached. The optimizer has no cooling solve, and cooling lets the plan go (`pump_arbiter.cooling_mode`).

## Raise justification

Approval: mandate 6893738184 (scope all), declared here and cited. The judgement seat ruled RAISE, scoped to measured values. The orchestrator answered the SkylakeX question under the same mandate (2026-12-06T22:25Z, option 1).

The raise is exactly the 30 leaves `budget_raise_gate.py` lists for `tests/stress_budgets.json`: eight allowance rows, each `{factor, baseline_below}`, and nothing else. Every `ratio`, `rss_peak_mb`, `rss_attrib_mb` and `traced_peak_mb` leaf is main's. `SOLVE_BUDGET_RATIO` and `SWEEP_BUDGET_RATIO` are main's.
- shoulder/tariff+pv: evals 2.10 (below 1896), simulate 2.11 (below 8706035). This is the one row above DETECTION_TARGET 2.0. Kernel premise: CI's runners load SkylakeX (run 47667462020, job 146140583249). On it the scenario measures 1268 -> 2662 evaluations (2.099x) and 5826120 -> 12252456 simulate steps (2.103x). It is pure work: the objective is byte-equal, 13.031796647591033 at main and at the head. `OVER_TARGET_ALLOWANCES` admits this row and main's own wood-two-tank row; the self-test refuses any other at 2.0. The table comment carries the expiry: live only while the baseline reads the pre-change count, then the scenario is judged at 1.80x again.
- Under 2.0, each the largest ratio measured on a byte-equal plan across SkylakeX, Haswell, Sandybridge and Nehalem, rounded up to 0.01 (evals/simulate): flat/2z/dhw 1.89/1.91, shoulder/tariff 1.89/1.89, shoulder/tariff+pv+cycle 1.88/1.90, winter/tariff 1.90/1.93, winter/tariff+pv 1.90/1.93. summer/2z/dhw, summer/2z/dhw/pin-off and summer_negative/2z/dhw carry evals only, at 1.86. On SkylakeX, flat/2z/dhw (1.818/1.826) and the three summer rows (1.857 evals) are over the 1.80x factor. Whether these seven stay is BLOCKED.md question (C).
- Each row expires at the geometric mean of the highest pre-change and the lowest post-change count.

Cost disclosure: across the sweep, DHW space-stage solver work rises x1.556, and up to x2.10 on a single scenario on an unchanged plan. That is real CPU on a Raspberry-Pi-class host. With main's CPU caps restored, the merge push's stress run may read shoulder/tariff+pv+cycle near 300x against the live 268.5x ceiling (CI main 165.4x, job 146325140460, times the head's 1.81x work). That is BLOCKED.md question (D). In return, B lowers the objective by a sum of -2.642 over 64 DHW cells (the finder's cells: -0.758 and -0.231).

Payments tried: (1) seed subsets: all 511 subsets of the 9 seeds, scored exactly on the stress first calls plus 19 of 64 D0-s1 cells. Every seed is the unique winner somewhere, and the best 8-seed subset loses one call at 0.93 of B's work. (2) Endpoint dedup of the second pass saves 0.2-0.3%. (3) A screen-then-refine prototype (a short run of all 9, a full run of the best 5): M=10 loses +1.66 on winter/2z/dhw and +0.20 on winter_extreme/2z/dhw; M=30 loses +0.75 at 0.94 of B's work; archscore NULL. (4) Warm start does not apply (the 9 seeds run only on the cold first solve). (5) Offset elsewhere: the second pass on every candidate (21% of evals) is owner-ruled (#1208) and cannot be cut.
Architecture score: dS +0.0000 NULL

## Red checks

- `budget-raise-gate / budget-raise-gate`: `tests/stress_budgets.json` adds the 30 allowance leaves above, a raise the gate signs only with an approving review at the head under mandate 6893738184. No cheaper detector is owed: `budget_raise_gate.file_raises` and the pr-body lint name it locally, before any push. 88ea84178d's 175 lines came from a whole-table re-record on a box that does not reproduce main's figures. This head restores those rows.
- `tests / fast (3.14, 2/4)`: at 88ea84178d `entities.py` failed the two stress budget-table checks, which reject the re-recorded table's `rss_attrib_mb` 0.0 rows, and `doc_claims.py` counted two over-long comment sentences in `tests/stress.py`. Both are repaired above. The cheaper detector is local and already exists: each script refuses within minutes, against CI's half hour, and the scoped gate selects both on a `tests/stress_budgets.json` diff. The table was committed without them being re-run after the re-record. That is state (b), so no new instrument is owed.
- `tests / fast (3.14, 3/4)`: two causes. `harness_headers.py` (h7_memory_gate.py exits 1 on the refused table) is repaired as above, with the same detector. `features.py`'s flat-fee null control fails at this head on 3 of 4 kernels, and that is not repaired: BLOCKED.md question (A). It is a solver-basin effect of the fix, and the cheapest detector that sees it is the scoped gate that names it, so no countermeasure is owed.
- `tests / mutation`: four unpinned sites, now pinned (`6d04ae288f`). `mutation-autofix` reported `skip-measure-failed`. Its cheaper detector is `prepr.sh` step 6d, which names the sites locally.

## Forward-carry

- The `warm` residual at winter_moderate (`race.py` 1.12748 at the head): a longer polish from the best challenger closes it, a mechanism this group's seed fix leaves alone. Carry: R11-REINTAKE-dhw-seeds (pending orchestrator ruling: route it to D0's next round, or cut a group)
- coordinator.py/summer_negative/coord_all_features: +0.4400 end-to-end while the first call's gap fell. A later stage of the coordinator solve is not monotone in the first solve's quality. Carry: R11-REINTAKE-dhw-seeds (pending orchestrator ruling: measure-first for D0)
- The flat-fee null control, the owner replay cost, the seven sub-2.0 allowance rows and the CPU ceiling at the merge push: four questions in the stop file on refs/heads/handoff-wip/r11-reintake-dhw-seeds. Carry: R11-REINTAKE-dhw-seeds (pending orchestrator ruling)

## Friction

- `seat-dispatch`: `stale`: the dispatch names `tools/audit/seat/seat_comms.sh` for heartbeats, and the tree at `578ebe43c3` has no such file, so no heartbeat was posted. Carry: dismissed: an instrument the dispatch names is absent, no defect in the code
- `prepr-scope`: `contradiction`: the CONTINUATION asked for prepr with the code check, and ROUND-NOTES.md's owner ruling says scoped only (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`); the owner ruling was followed, and the pin run and the scripts in `## Figures` cover the code delta. Carry: dismissed: the owner ruling outranks the dispatch line

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
