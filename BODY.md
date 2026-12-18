Builds both carries of `dev/programme/carries/carry-4001.json` (roster group R11-OUTSIDE-HYBRID-SOURCE-P6, issue #4001) and deletes the file, so the stage has one destination.

1. `wood_fuel.wood_fuel_from_parts` now prices pump heat at `heat_price.space_heat_cops`. That is the solve's `space_cop`, derated at the step's space draw, and the same COP the hybrid source sensor and the chart's space heat price read. Before, the wood advisor computed `compute_cop(outdoor)` with no flow temperature and no humidity, derated at the total draw (space plus hot water). Behind a throttling valve that COP is not the one the plan bought heat at.
2. The chart's hot-water heat price (`dhw_plan.forecast[].heat_price`) is now `heat_price.dhw_heat_cops`: `dhw_cop` derated at the step's hot-water draw alone. `dhw_charges` prices a level the same way (`heat_per_cop_kw(self.params, level)`). Before, it was the bare `dhw_cop`.

`derated_cops` moves from `wood_fuel` into `heat_price`, which owns the plan's COP pricing. `wood_fuel` now imports `heat_price`, and `heat_price` no longer imports `wood_fuel`. `wood_fuel._cops` and `wood_fuel.plan_partload` lose their last caller and are deleted. `wood_fuel_from_parts` drops its `thermal_model` parameter, and the coordinator no longer passes it.

Alternatives considered, and why each lost:
- Keep `plan_partload` (total draw) for wood. That leaves two COPs for one step's pump heat, the duplicate the carry names.
- Have the coordinator compute the COP list and pass it in. That puts computation in `coordinator.py`, which orchestrates (fixer.md step 17).
- Leave `derated_cops` in `wood_fuel`. Then `wood_fuel` importing `heat_price` would be an import cycle.

## Head

`0fad659ac3c828a2a8eef4d011525565e7918e65` on origin/main `88f91c73b84722dd7296e08ee3b7695c35e15279` (its tip at 2026-12-18T13:58Z, #4301 merged). Repairs over the previous head `843f3434df`:

- `ed05ccd4e6` merges origin/main. `git merge-tree --write-tree origin/main 843f3434df` reported a content conflict in `custom_components/heatpump_optimizer/coordinator.py` at the `wood_fuel_from_parts` call. #4301 reflowed that call onto three lines and kept `thermal_model=self._thermal_model`. This branch removed that keyword, because `wood_fuel_from_parts` no longer takes it. The resolution keeps #4301's three-line layout and its new `room_source.view` lines below the call, and drops `thermal_model`. Read back: `git diff origin/main HEAD -- custom_components/heatpump_optimizer/coordinator.py` prints exactly this branch's two hunks, the chart's hot-water line and the dropped keyword. #4301 does not change `wood_fuel.py`, and no caller outside `dev/audit/harnesses/` names the deleted `wood_fuel._cops`, `plan_partload` or `wood_fuel.derated_cops`.
- `0fad659ac3` restores `tests/structure_budgets.json` to main's copy. The ledger merge driver applied this branch's -1 to class_excess_loc, max_class_loc and module_excess_loc. That -1 came from deleting the `thermal_model` keyword on its own line. After #4301's reflow, the keyword shares a line with other arguments, so deleting it saves no line. With the driver's values, `python3 tests/structure.py` printed `FAIL class_excess_loc 16415 > 16414 (+1)` and the same +1 on the other two rows. With main's copy it prints no `FAIL` line. That is no raise and no re-record. The commit message states the reason.

The figures under `## Mutation proof`, `## Figures` and `## Null control` that name `cea551316c` or `88962284d8` were measured on the earlier base. The lines below marked "at `0fad659ac3`" were taken at this head.

## Mutation proof

- At `0fad659ac3`, merge base `88f91c73b8`, both of the diff's coordinator `LINE_REVERT` sites: `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 88f91c73b8...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:4944 LINE_REVERT' --cmd "python3 tests/features_model.py"` printed `PROOF custom_components/heatpump_optimizer/coordinator.py:4944 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`. The same command with `coordinator.py:8066 LINE_REVERT`, which restores the `thermal_model=` keyword on the resolved line, printed `PROOF custom_components/heatpump_optimizer/coordinator.py:8066 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`.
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

- At `0fad659ac3`: `python3 tests/closure.py select --diff 88f91c73b8` prints `MODE: FULL`, because no recorded closure mentions the deleted carry file. CI runs every script. With `PYTHONPATH=tests/hastub`, `features_model.py` printed `ALL 256 FEATURE CHECKS (MODEL SEAM) PASSED`, `wood_advisor.py` printed `ALL 28 wood-advisor checks PASSED`, `typing_ruler.py` printed `ALL 12 typing-ruler source checks PASSED` and `doc_claims.py` printed `ALL 475 checks PASSED`. `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_model.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`. `mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin`. `score.py --diff 88f91c73b8` printed `Architecture score: dS +0.0000 NULL`. `python3 tests/structure.py` printed no `FAIL` line. `GOLDEN_MODE=drift python3 tests/golden.py` printed `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main` (origin/main is the merge base) and exited 0, so no golden moved and none is claimed. `entities.py` printed `ALL 3222 ENTITY CHECKS PASSED`.
- Carry 1's control, as the carry states it, from the tree's root: `for m in manual none; do PYTHONPATH=custom_components:tests/hastub python3 -c "...m.compute_cop(x)..., hp.space_cops(...)"; done` (the carry's command verbatim). At the merge base it printed `manual [2.7125, 2.625, 2.5375, 2.45] [2.7125, 2.566..., 2.5375, 2.45]` and `none` with equal lists. It reads the model's two COP laws, which this diff leaves alone, so it is flat at both ends. The companion that reads the defect is the wood check above: `[0, 0]` at the base and `[1, 0]` at the head.
- Carry 2's control: `grep -n 'result.dhw_cop))' custom_components/heatpump_optimizer/coordinator.py` prints the chart's bare hot-water line at the merge base and nothing at the head. The route moved to `heat_price.dhw_heat_cops`. `grep -n 'heat_per_cop_kw(self.params, level)' custom_components/heatpump_optimizer/dhw_charges.py` prints at both ends (the planner's rule, unchanged).
- Scope: `python3 tests/closure.py select --diff 88962284d8 --workdir $D` named 37 scripts in `scope.run`. Each ran green at `cea551316c` with `PYTHONPATH=tests/hastub` except two. `stress.py` is left to CI's mutation check (fixer.md step 5). `entities.py`'s failures are repaired at this head (`## Red checks`). At `cc5cbbc53a` the same select prints `MODE: FULL`, because no recorded closure mentions the deleted carry file, so CI runs every script. `doc_claims.py` printed `ALL 474 checks PASSED` at `33d23cfecf`. `mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin`. The round's `vacuous_probe.py` printed `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0`. After the repairs, `features.py` printed `ALL 6488 FEATURE CHECKS PASSED`, and `features_model.py`, `wood_advisor.py`, `typing_ruler.py` and `doc_claims.py` exited 0.
- Structure: before the merge, class_excess_loc, max_class_loc and module_excess_loc were each one lower and recorded with `--record`. At `0fad659ac3` all three are flat against main (`## Head`).
- Architecture score: `python3 tools/audit/archscore/score.py --diff 88962284d8` printed `Architecture score: dS +0.0000 NULL`.
- Carry file: `node tools/policy/brief_lint.mjs` with `carry-4001.json` deleted printed `TOTAL: 0 error(s) across 43 file(s)`.

## Unpinned sites

- `custom_components/heatpump_optimizer/wood_fuel.py:4` LINE_REVERT (re-adds `Iterable` to the `collections.abc` import): equivalent mutant. An unused imported name changes no behaviour, so no check can kill it.

## Red checks

Each red of workflow run 50275992783 at `b6bef8dfcd` passed at merge base `88962284d8`. Main's run there shows fast 1/4-4/4, closures and instrument-self-tests `success`, so this diff caused each one:

- `tests / closures`: `PHANTOM ... tests/entities.py: dev/programme/carries/carry-4001.json`. Fixed by `33d23cfecf`. Cheaper detector: the phantom scan reads `tests/closures.json` against the tree and needs no recording, so it takes under a second. `PREPR_SKIP_CLOSURES=1` skips it along with the recordings. The previous pass did see the stale entry, but routed it to closures-autofix, which repairs only UNDER-SCOPED and INERT. No detector would have changed that routing, so none is built here.
- `tests / closures-autofix`: red because the closures job failed on neither UNDER-SCOPED nor INERT. Same cause and fix.
- `tests / fast (3.14, 3/4)`: `closure.py selftest`. At `ae6482b25f` (not yet pruned) it printed `2 of 118 closure shrink pins FAILED`; at `33d23cfecf` it printed `ALL 118 closure shrink pins PASSED`.
- `tests / fast (3.14, 2/4)`: `entities.py` printed `3 of 3217 ENTITY CHECKS FAILED` in CI (`inert_reads ...`, `and is accepted when it does`, `null control (laundering) ...`). At `33d23cfecf` it printed `1 of 3219 ENTITY CHECKS FAILED`, with only the laundering arm left. That arm measures the working tree's `tests/features.py` (106226 lines) against the manifest's `lines` (106242), which `cc5cbbc53a` re-records. At `cc5cbbc53a` it printed `ALL 3219 ENTITY CHECKS PASSED`. Cheaper detector: `features_freeze.measure` against the manifest runs in under a second, and `tests/structure.py`, which prepr runs, does not read this manifest. No standing check is built here: the stale cap reached CI once, and entities.py, the gate that caught it, already runs in the scoped set this diff selects.
- `governance / instrument-self-tests`: at `b6bef8dfcd`, `prepr.sh --self-test` failed four 6b arms on the phantom closure. At `33d23cfecf` it printed `608 passed, 0 failed`.
- `tests / nightly-status`: not in `merge_train.py owed-reds`, so it is owed nothing.

## Forward-carry

none

## Friction

- `ci-autofix.md`: stale: the previous pass left a deleted file's closure entry to closures-autofix, which repairs UNDER-SCOPED and INERT only. For a PHANTOM, CI's closures job names `python3 tests/closure.py prune`, a sub-second local repair. Carry: dismissed: repaired at this head, and the closures job's own refusal names the repair

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

Part of #4001 (roster group R11-OUTSIDE-HYBRID-SOURCE-P6).


