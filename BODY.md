Builds both carries of `dev/programme/carries/carry-4001.json` (roster group R11-OUTSIDE-HYBRID-SOURCE-P6, issue #4001) and deletes the file, so the stage has one destination.

1. `wood_fuel.wood_fuel_from_parts` now prices pump heat at `heat_price.space_heat_cops`. That is the solve's `space_cop`, derated at the step's space draw, and the same COP the hybrid source sensor and the chart's space heat price read. Before, the wood advisor computed `compute_cop(outdoor)` with no flow temperature and no humidity, derated at the total draw (space plus hot water). Behind a throttling valve that COP is not the one the plan bought heat at.
2. The chart's hot-water heat price (`dhw_plan.forecast[].heat_price`) is now `heat_price.dhw_heat_cops`: `dhw_cop` derated at the step's hot-water draw alone. `dhw_charges` prices a level the same way (`heat_per_cop_kw(self.params, level)`). Before, it was the bare `dhw_cop`.

`derated_cops` moves from `wood_fuel` into `heat_price`, which owns the plan's COP pricing. `wood_fuel` now imports `heat_price`, and `heat_price` no longer imports `wood_fuel`. `wood_fuel._cops` and `wood_fuel.plan_partload` lose their last caller and are deleted. `wood_fuel_from_parts` drops its `thermal_model` parameter, and the coordinator no longer passes it.

Alternatives considered, and why each lost:
- Keep `plan_partload` (total draw) for wood. That leaves two COPs for one step's pump heat, the duplicate the carry names.
- Have the coordinator compute the COP list and pass it in. That puts computation in `coordinator.py`, which orchestrates (fixer.md step 17).
- Leave `derated_cops` in `wood_fuel`. Then `wood_fuel` importing `heat_price` would be an import cycle.

## Head

cea551316c75925edd4c72e992b8c6558e7282ab on merge base 88962284d8fda02333bde8b3f56a22a9222710ce (origin/main's tip at 2026-12-18T08:19Z).

## Mutation proof

- Carry 2, the fix's own revert: `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 88962284d8...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:4935 LINE_REVERT' --cmd "python3 tests/features_model.py"` printed `PROOF custom_components/heatpump_optimizer/coordinator.py:4935 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`. That run was at 4617b9f2d7; `git diff --quiet 4617b9f2d7 HEAD -- custom_components/heatpump_optimizer/coordinator.py` exits 0.
- Carry 1: the wood route spans several lines, so no 1:1 `LINE_REVERT` exists. The revert is the whole production diff, measured by stashing `custom_components/` and running the same test file. `PYTHONPATH=tests/hastub python3 tests/features_model.py` at the merge base's production code printed `3 of 236 FEATURE CHECKS (MODEL SEAM) FAILED`. The three are the two carry checks and the D12 P6 matrix (wood count `[0, 0]` where `[1, 0]` is wanted; hot-water prices bare at derate 0.2). The same file at the head prints `ALL 237 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `mutant_run.py --diff 88962284d8...HEAD --cmd "bash -c '...features_model.py && ...wood_advisor.py'"` over the diff's 13 listed mutants left 3 `SURVIVED`, each now answered:
  - `heat_price.py` `_heat_cops` `finite_float(p, 0.0)` -> `1.0`: killed by the new check "a non-finite draw prices at 0 kW ...". By hand, that mutant gave `1 of 237 FEATURE CHECKS (MODEL SEAM) FAILED`.
  - `heat_price.py` `_heat_cops` `out = list(cops or ())` STMT_DEL: killed by the same check's no-COP-list arm. By hand it raised `TypeError: 'NoneType' object is not iterable`.
  - `wood_fuel.py:4` LINE_REVERT, which re-adds the `Iterable` import: equivalent. An unused name import changes no behaviour (see `## Unpinned sites`).
- `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: 5 pinned, 0 left unpinned`.

## Null control

- Valve mode `none` (no throttling): `space_cop` equals `compute_cop(outdoor)`, so the wood count reads 0 at both ends, base and head (`_p6_flip[1]`). Derate 0: the hot-water price is the bare `dhw_cop` price at both ends (`[0.2, 0.6, 0.15, 0.8]`). A plan without a hot-water COP publishes `None` at every step at both ends.
- Unconfigured keys behave exactly as before: `GOLDEN_MODE=drift tests/golden.py` against the merge base exited 0, so no golden moved and none is claimed. The wood view prices COPs only on a wood-ready install, and the hot-water price derates only at a non-zero derate (default `DEFAULT_HEAT_PUMP_COP_PARTLOAD_DERATE` 0.0).
- D12 matrix (`tests/features_model.py`, "D12 P6 matrix"): valve mode (manual, smart_read, smart_write, none) x hot water (absent, 3 kW on steps 1-2) x wood (absent, present) x derate (0, 0.2), 32 rows. With wood, every row's `cheaper_hour_count` equals the count of running steps whose chart heat price is above the wood price. Without wood it is not ready and counts 0. The hot-water price is `dhw_cop` over the hot-water draw's factor, or `None` with no hot-water COP. All 32 rows pass at the head. At the merge base the matrix fails on the throttled-wood rows and the derated hot-water rows.

## Figures

- Carry 1's control, as the carry states it, from the tree's root: `for m in manual none; do PYTHONPATH=custom_components:tests/hastub python3 -c "...m.compute_cop(x)..., hp.space_cops(...)"; done` (the carry's command verbatim). At the merge base it printed `manual [2.7125, 2.625, 2.5375, 2.45] [2.7125, 2.566..., 2.5375, 2.45]` and `none` with equal lists. It reads the model's two COP laws, which this diff leaves alone, so it is flat at both ends. The companion that reads the defect is the wood check above: `[0, 0]` at the base and `[1, 0]` at the head.
- Carry 2's control: `grep -n 'result.dhw_cop))' custom_components/heatpump_optimizer/coordinator.py` prints the chart's bare hot-water line at the merge base and nothing at the head. The route moved to `heat_price.dhw_heat_cops`. `grep -n 'heat_per_cop_kw(self.params, level)' custom_components/heatpump_optimizer/dhw_charges.py` prints at both ends (the planner's rule, unchanged).
- Scope: `python3 tests/closure.py select --diff 88962284d8 --workdir $D` named 37 scripts in `scope.run`. Each ran green at the head with `PYTHONPATH=tests/hastub` except `stress.py`, which is left to CI's mutation check (fixer.md step 5), and `entities.py`. Run alone at the head, `entities.py` fails two closure checks (`inert_reads: the audit-hook record files LICENSE ...` and `and is accepted when it does`). Run alone at the merge base it prints `ALL 3217 ENTITY CHECKS PASSED`. The cause is `tests/closures.json`'s `tests/entities.py` closure, which still lists the deleted `dev/programme/carries/carry-4001.json`. `./tests/derive_closures.sh --single tests/entities.py` was stopped by its 3000 s bound (rc=124) with no table written, so closures-autofix re-derives that entry on the pull request (see `## Friction`). After the repairs, `features.py` printed `ALL 6488 FEATURE CHECKS PASSED`, and `features_model.py`, `wood_advisor.py`, `typing_ruler.py` and `doc_claims.py` exited 0.
- Structure: `python3 tests/structure.py` showed class_excess_loc, max_class_loc and module_excess_loc each one lower, recorded with `--record` in the commit that says so.
- Architecture score: `python3 tools/audit/archscore/score.py --diff 88962284d8` printed `Architecture score: dS +0.0000 NULL`.
- Carry file: `node tools/policy/brief_lint.mjs` with `carry-4001.json` deleted printed `TOTAL: 0 error(s) across 43 file(s)`.

## Unpinned sites

- `custom_components/heatpump_optimizer/wood_fuel.py:4` LINE_REVERT (re-adds `Iterable` to the `collections.abc` import): equivalent mutant. An unused imported name changes no behaviour, so no check can kill it.

## Red checks

none

## Forward-carry

none

## Friction

- `gate-scoping.md`: cost: `timeout 3000 ./tests/derive_closures.sh --single tests/entities.py` ran 50 min in this container and was killed (rc=124) before it wrote the closure. The only edit the entry needs is dropping a deleted carry file, so it is left to closures-autofix (brief: `PREPR_SKIP_CLOSURES=1`, triage s6-batch194 P616). Carry: dismissed: the brief already routes a closures step this environment cannot finish to closures-autofix

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

Part of #4001 (roster group R11-OUTSIDE-HYBRID-SOURCE-P6).
