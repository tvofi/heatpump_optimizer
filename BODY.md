**Stopped at P2 step 6 of design/r11-nightly-cold-rank (eba2f64b5f, approved 880b787751); BLOCKED.md on handoff-wip/r11-nightly-slow-lane-4183-coldrank holds the question.** This head merges origin/main `00464f7d18` (#4208's P1) into `7544061f` and carries the design's P2 shape: the cold in-stage rank is deleted and the all-off plan is an undescended arm `_lowest_arm` runs first and ranks last, ties to the descended plan. Natural, P1's coil-wood checks are green on all four kernels; under the reviewer's forced predicate (the all-off arm ships) both are red on all four at 0.0622 K / 0.000580 kW, the published build being the zero-power entry build (`_optimize_with_dhw`), which the design names a stop (item zero-power-builds).

Repairs main's scheduled Nightly `slow` lane, red on `tests/replay.py`'s `owner-2026-10-30-away.json: cycle_cost` (`cpu_ratio` over its one `COST_BUDGETS` budget 589.6842: runs 47725304194 at 605.5 and 47590023953 at 612.3). Cause: #3736 (D0-s3-02) gave every first space solve beside a hot-water plan a fifth multi-start candidate at the lower bound, a full L-BFGS-B descent plus polish per descent arm. On the owner replay those descents are the added work. Per the orchestrator ruling of 2026-12-07T08:23:02Z (mandate 6893738184), the solver change removes that descent, with no `COST_CUTS` entry and no budget raise: `_solve_space` no longer descends from the all-off start. On the first (cold, `warm_start is None`) solve it ranks the all-off plan, as it stands, against the plan `_commit_runs` ships, on that solve's true objective, and ships the all-off plan only where it scores lower by more than 1e-9. `_commit_runs` is main's again: it scores one committed plan per descent and ships the lowest, and an unengaged solve ships the first relaxed plan unscored. The warm re-solves (`_co_optimize`'s re-plan, the combi flux exchange) rank no all-off plan, as on main, so the plan that ships is the one the hot-water planner forecast the coil from.

This head repairs the reds CI read on 2026-12-09 at `da5f85dcff`. That cut appended the all-off plan to the commit stage's list on every space solve. On engaged solves the commit stage then scored three committed plans where two descents ran. On warm re-solves it could ship the all-off plan after the planner had priced the coil against another plan.

## Head

`45822d096a3c5c59dde95cb375e44d81999a34b5` (stop head; not handed off for merge review). It is `7544061ff488bdf568a1498ed7c3c1116c703e47` (blocked at verdict/4183 `0abf9a250a`) merged with origin/main `00464f7d189530109b083af32c4485c156c2e817`, plus three commits: the P2 arm in optimizer.py with the deleted rank's killed_by rows; the test rows and docs paragraph; and the structure payment (`tests/structure.py`: class_excess_loc back to budget, module_excess_loc re-recorded 21552 -> 21550). Measured 2026-12-10/11 UTC against origin/main `00464f7d18`.

## Mutation proof

n/a: a stop head under design.md P2 step 6; the mutation proof of the arm (its `_solve_space` branch, its `_lowest_arm` call, the `_better_objective` argument order with the tie row added to tests/features_plan.py) is owed once the stop is ruled. The deleted rank's three killed_by rows go with it.

## Null control

Unconfigured keys: `env_drift.py --all 00464f7d18` reads no unclaimed drift over 56 scenarios. The forced-red row's pre-existing sibling (constant 8 kW) is red at origin/main and at this head alike, under ## Figures.

## Figures

- (a) natural, `bash tools/audit/seat/cloud-setup.sh --kernels python3 coil_probe.py <head> no fade8` (scratch probe executing P1's `_wf_pair`/`_wf_verdict` from tests/features_model.py on its wood_coil fixture): SkylakeX 0.0000 K / 0.000000 kW, Haswell 0.0164 / 0.000084, Sandybridge 0.0002 / 0.000002, Nehalem 0.0430 / 0.000067; P=B=Q=`_co_optimize`. Red on none.
- (a) forced, same command with `force` (`_better_objective` ships the all-off arm): 0.0622 K / 0.000580 kW on all four kernels; P=B=`_optimize_with_dhw`, Q=`_co_optimize`. Red on all four: the stop. At 7544061f the forced predicate read 3.51-4.24 K (design.md P2).
- Null control, pre-existing: the same fixture at a constant 8 kW external heat reads 1.5657 K / 0.013257 kW at origin/main `00464f7d18`, at the pre-change merge `d5b99183b3` and at this head alike (P=B=`_optimize_with_dhw`, shipped plan descended).
- (b) `python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json`, two draws: head cpu_ratio 521.5125 / 500.6338, pre-change merge 533.2458 / 511.2875, budget 589.6842; cycle_cost results empty in all four.
- Goldens: `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all 00464f7d18`: NO UNCLAIMED DRIFT, 56 scenarios; start_below_band CLAIMED, 218 leaves.
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: ALL 203 FEATURE CHECKS (PLAN SEAM) PASSED; `tests/features_model.py`: exit 0.
- Combi `_SA_ROWS` house, all-off arm against the both arm, objective at 0 / 5 / 9 degC: 16.93 vs 22.77, 20.07 vs 22.62, 21.92 vs 22.14; the combi row ships the all-off plan (asserted by the new features_plan.py row).

## Red checks

At `7544061f` (verdict/4183 `0abf9a250a`): `tests / fast (3.14)` red on the coil-wood pair (job 148304641227: 1.1728 K, 0.009930 kW). Cheaper detector: P1's identity-paired checks in tests/features_model.py, now on main, under `cloud-setup.sh --kernels` with the forced predicate; they read this head's residual 0.0622 K locally. At this stop head CI has not run.
- `tests / mutation` at 901ffaa66c52: red by construction on the 2 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Unpinned sites

n/a: stop head; owed with the mutation proof.

## Forward-carry

- The all-off arm publishes the zero-power entry build when it ships on a wood-coil install (0.0622 K / 5.8e-4 kW, all kernels); the pre-existing const-8 kW reach of the same row at main (1.5657 K); lands in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-NIGHTLY-COLD-RANK (item zero-power-builds)
- The combi store's plan moves to all-off (space schedule zero) under the arm; to be ruled with the stop; lands in `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-NIGHTLY-COLD-RANK (item zero-power-builds)

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



