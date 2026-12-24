Group `R12-MOVE-M2-SOLVE-PIPELINE` part P3 (`ADR-R12-041`), the group's last part: the pipeline, its write buffer, the solve record and the fuse advisor leave the coordinator. No behaviour changes.

- `solve_pipeline.py` (new). `SolvePipeline` owns the order of one solve: gate, horizon, record, solve, commit, cut, experiment, tail, end. It is the only caller that commits a plan and the only one that cuts an action from it. It is handed what it reads (11 callables) and what it causes (14) and never holds the coordinator. `HubWriteBuffer` is the only writer of what a solve leaves: the plan, its instant, the failure count, the next run and the running action. On the coordinator the old names are read-only views.
- `solve_record.py` (new). `SolveRecord`, the tariff fields, the solve's band and the fuse ceiling. Pure: the coordinator hands in the readings and the instant.
- `fuse_advisor.py` (new). `FuseWatch` holds the monthly what-if's verdict and its instant and is their only writer.
- `tests/solve_state.py` (new) gives the suites a setter for the read-only names.

`_solve_hubs` and `_solve_record` stay in the coordinator, as the design rules.

What differs from the approved patch (`design/r12-move-m2-solve-pipeline` at `4c03bf2c`, `proto/P3.patch`), which was cut before batch C:

1. Batch C's changes to the moved function are carried: the issued-forecast record and its weather provenance, `peak_today` in the tariff fields, the next cycle's interval in the tail, the per-entry issue, the horizon log line, and a released entry that neither announces nor runs again.
2. That gives one more read (`provenance`) and one more effect (`issued`). The experiment is an effect of its own, not the tail's first line. With it inside the tail, `tools/audit/classes/n_stale_step_actuation.py` counted one seam more than its ratchet holds.
3. **`SolveRecord` no longer builds the optimizer**; the wiring does, as the read `optimizer`, and `solve_band` is handed its instant. The approved patch made `solve_record.py` load the solver, which `tools/audit/classes/n_leaf_imports_solver.py` refuses (1 against 0). This is a departure from the design that the class ratchet forces, raised here for the review. It makes the module what the design calls it: pure.
4. Names are specific where the approved ones were common words: `run_solve`, `_plan_and_commit`, `review`, and the callables `build_record`, `note_release`, `run_solver`, `stored` and `may_solve`. Two of the tree's censuses join calls by bare name, and `run`, `record`, `release`, `load` and `admit` made the solve read as a writer of learned state or of a device.
5. The types mypy refused at the port are named: the verdict is a `FuseAdvisor`, the fuse ratings are floats, and the warm-started optimizer is `Any`, as its parameter was.

One thing a reviewer should weigh: **a forecast listener that raises.** Only the debug collector registers one. The base had taken the plan by then but not its instant, and did not reset the failure count. Here the commit is whole, so the plan keeps its true age and the count reads 1 after each such cycle instead of growing. Both report `solve_failed`. The atomic commit is the design's own rule. This case is read from the code, not run.

Four censuses follow the code to its new place: the causes an adopted action names (`tests/features.py`), and the action's producers, the fenced steps and the learner seams (`tests/entities.py`). The first was run against two planted defects and refuses both. In the learner census `_pipeline` takes the row `async_run_optimization` had, `HubWriteBuffer.commit` gains one, and three rows go (the optimize button, its service and `solve_gate.async_optimize_now`): they reached the meter only through calls the wiring now makes.

Record after send (the rule of part P4's repair): nothing this part moves sends to a device or records a send.

Issue #3794 is not closed by this group. It is the class of solves run or work repeated without need. This part leaves the number of solves as it was in all nine lives of the table below, and the class's root-cause analysis is still owed. Its enumerator reads 27 here and 28 on the base only because the pipeline's re-run is now called `run_solve`; no seam was closed, so the recorded count is not lowered.

## Head

`2ff318e6d4d9f4a8f18f1231ae3175ef41db54b5`, stacked on `ba17cc459505cc3eb40854731b3d0ea1bb0f255b` (`handoff/r12-fix-m2-p4`, the repaired part P4) and `2566b9b875c265c57adfe1d76c4a1964a90e7d49` (`handoff-wip/r12-batch-c-work`, batch C). Both merge first; until they do, this diff against main carries their changes. Their merge is `7b2942eddc6beb2a832d5fa7df286f9381cea106`, called the base below. This part is one commit on it, with the closures it recorded.

Order with open work: `R12-NZONE-CYCLE-SURFACE` part 1 is not handed off as this is published, so this part comes first. The `rooms.resolve(...)` call the two share stands in the coordinator's `_solve_record`, where it stood, so the later one has no text of it to move. Part P5 (`handoff/r12-fix-m2-p5` at `9d94d8cf`) is not in this stack. A trial merge of the two conflicts in `published_plan.py` and four test files, as P5 does with the base alone, and in one place more that is this part's: the module map of `docs/architecture.md`, where both add lines and both stay. The merge of P5 with batch C at `1cbb0c7a` shows the first.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 7b2942eddc6b...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:3914 LINE_REVERT' --cmd 'python3 tests/features_cycle.py'`:

    PROOF custom_components/heatpump_optimizer/coordinator.py:3914 LINE_REVERT: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit

The reverted line assigns `_current_action` on the coordinator again. The suites' setters would let that pass, so `tests/features_cycle.py` reads the package's source for any such store, and drives the read-only names in a process that does not import `tests/solve_state.py`.

By hand, one copy of the tree per mutant: the 29 sites under `## Unpinned sites`, and these in the order of the pipeline, each killed by `tests/features_cycle.py`: the commit before the released pins are recorded; the cut before the commit; an await between commit and cut; the first announcement outside the fence; the experiment, the preparation, or the fixed mode's action dropped; the issued forecast ahead of the commit; the failure count not reset; the band not stamped; the warm start not copied. An inert edit of `solve_pipeline.py` survives, as it must.

## Null control

No behaviour changes, so the control is the behaviour itself, read on the base and here:

- the nine lives of a solve (answer, plan taken, failures, step the action was cut for, gate, solves) are identical, and stand as a literal table in `tests/features_cycle.py`;
- the fuse advisor's 14 cases (verdict, instant, caps asked for) are identical, and stand there too, the house with no fuse and the failed what-if that keeps its verdict among them;
- the six coordinator captures of `tests/golden.py` (`coord_minimal`, `coord_dhw`, `coord_two_zone`, `coord_grid_fee`, `coord_all_features`, `coord_pv_forecast_sensor`) are equal key for key, so no golden is claimed and both claim files are untouched.

The combination matrix of D12, one real solve per setup and the whole published payload hashed without `solve_time_ms`. The probe is `proto/payload_probe.py` of the design ref (sha1 `3f4f4cb0a7f353045035833063a5da188e1456c1`):

| setup | base | here |
|---|---|---|
| one zone, hot water | `7003a6222dd7c58f` | `7003a6222dd7c58f` |
| two zones | `e1023173680f3681` | `e1023173680f3681` |
| no hot water | `d17279bf93d0e08d` | `d17279bf93d0e08d` |
| combi store | `b830b0fbf6abd64f` | `b830b0fbf6abd64f` |
| heat, power and house meters | `2f4c511b0e68cb59` | `2f4c511b0e68cb59` |
| duty mode observing | `7003a6222dd7c58f` | `7003a6222dd7c58f` |
| fixed mode, released entry, failed solve | nine lives | equal |
| no fuse, smallest fuse, blocked channel | 14 cases | equal |

The probe answers the same on four runs of one tree, and gives five different hashes over the six setups, so an equal hash is not a constant. Observing alone changes no payload, on either side.

## Figures

- `python3 tests/structure.py`: passes. Six rows fall and are re-recorded, none rises: `class_excess_loc` 15622 to 15449, `coordinator_attrs` 129 to 123, `coordinator_multiassigned_attrs` 96 to 89, `max_class_loc` 6860 to 6709, `methods_over_150` 12 to 11, `module_excess_loc` 20241 to 20012. `seam_cut_total` stays 404.
- `python3 tests/typing_ruler.py` with the pinned interpreter: 0 errors, as recorded.
- `python3 tools/audit/classes/n_stale_step_actuation.py`: 26 seams, the ratchet's count, on the base and here.
- `python3 tests/features_cycle.py`: 67 checks pass, 39 of them new.
- `python3 tests/features.py`: all 6488 checks pass. `python3 tests/class_ratchet.py`, `python3 tests/guard_pins.py`, `python3 tests/optimality.py`, `python3 tests/deployment_shape.py` and the other feature, plan, boundary and lane suites pass (23 scripts). They ran at `9d68ff7e`; since then only closures, the score's planted defects with their check, and the line cap of `tests/features_frozen_budgets.json` changed.
- `python3 tests/entities.py`, at `af4f954e`: 4 of 3337 checks fail, and 3 of 3337 on the base. The three are the same on both, all of the mutation ledger: the unpinned total over its cap, a mark that names no mutant of the tree, and `main()` refusing the committed table. The fourth was this part's: `tests/features.py` got four lines shorter, so a planted addition no longer passed its recorded cap. The cap is re-recorded down from 106168 to 106164, and the planted addition is refused again when that rule is run by itself. The whole script was not run again after that change.
- `python3 dev/audit/harnesses/features_freeze.py --check`: holds. The three new modules are named in its `EXCLUDED` set beside `coordinator`, which keeps the cycle's checks in `tests/features_cycle.py`, where the design puts them.
- Three planted defects of the architecture score (`tools/audit/archscore/planted/perturb/`: B4a, B4b, B4c) and the planted hub write of `tests/arch_score_head.py` anchored on lines this part moves. They are anchored anew and move the metrics they moved on the base; `python3 tests/arch_score_head.py` passes at this head.
- Closures: 33 scripts recorded, so every script that reads `published_plan.py` also names the three new modules.

## Architecture score

Architecture score: dS +0.1463 IMPROVES (`python3 tools/audit/archscore/score.py --diff 7b2942eddc6b HEAD`): `coord_footprint` 2446 to 2382, `coordinator_multiassigned_attrs` 96 to 89, no other metric moves. The design read 2483 to 2419 and 99 to 92 on its own base, the same 64 and 7.

## Unpinned sites

`python3 tools/pr/ci_predict.py --base 7b2942eddc6b` lists the sites below. Each was mutated on a copy of the tree and is killed, so `mutation-autofix` is left to record them:

- `custom_components/heatpump_optimizer/coordinator.py:680 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/coordinator.py:5681 RETURN_DEL`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/coordinator.py:7923 CMP_BOUND`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/coordinator.py:7924 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/fuse_advisor.py:43 BOOLOP`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/fuse_advisor.py:43 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/fuse_advisor.py:45 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/fuse_advisor.py:50 CMP_BOUND`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/fuse_advisor.py:52 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/fuse_advisor.py:54 CLAMP_DROP`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/fuse_advisor.py:56 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/fuse_advisor.py:59 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/fuse_advisor.py:66 CLAMP_DROP*2`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_pipeline.py:22 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_pipeline.py:47 RETURN_DEL`: killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/solve_pipeline.py:108 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_pipeline.py:117 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_pipeline.py:124 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_pipeline.py:130 RETURN_DEL`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_pipeline.py:132 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_pipeline.py:138 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_pipeline.py:142 BOOLOP`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_pipeline.py:142 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_pipeline.py:163 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_pipeline.py:166 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_pipeline.py:169 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_record.py:18 GUARD_OFF`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_record.py:86 CLAMP_DROP`: killed by `tests/features_cycle.py`
- `custom_components/heatpump_optimizer/solve_record.py:86 RETURN_DEL`: killed by `tests/features_cycle.py`

The ledger follows the functions: 16 records moved with an unchanged line, and 23 were dropped because their line was rewritten; the rewritten lines are the sites above. Until the bot records them the unpinned total reads 1136 here against 1106 on the base, where it is already over its cap of 779. One dropped record was a triage of `if fuse is None`, now half of a condition that a check kills.

## Red checks

`python3 tools/pr/ci_predict.py --base 7b2942eddc6b` predicts, and none is this part's to repair:

- `ledger STALE PIN`, seven records of `_multi_start_minimize` and `_relaxed_plans`, and `tests / mutation STALE PIN ON MAIN`, three records of `climate.py`, `entity.py` and `switch.py`: batch C edited those lines, the pins are stale on the base already, and this part changes one docstring line of `optimizer.py` and none of the others.
- `tests / closures UNDER-SCOPED` for `tests/solve_state.py` in `tests/harness_headers.py`: a static reading of the import in `tests/rolling.py`. That script was recorded on a clean checkout of this part, passes, and does not open the file. If CI's recording does, `closures-autofix` adds it.
- `governance / wave-script AGREEMENT REFUSED merge-subject-pr`: merge commits of the batches below, none of this part.

The red history of the commits between main and this head was not read here: the body lint prints it as `UNCHECKED` in this box. It is read once per head before the merge.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
