Tests-only pins for the learners seam's surviving mutants (#3755, class I1), judged at a826f55f8c (`handoff/audit-r11-judge-D3`), in the shape `dev/audit/rounds/round11/PLAN/ADR-011-survivor-pins.md` (at e8aefbb452) fixes and the group's approved architect note (`design/R11-D3-PINS-fabric` fabdb28000, `Design review: approve` at `design-verdict/R11-D3-PINS-fabric` c6e8f51dcc) narrows. Of the group's 47 findings, 34 get one check each in `tests/guard_pins.py` (one block `# --- R11-D3-PINS-fabric`, helpers `_lrn*`, reported as `R11-D3-PINS-fabric <key8> ...`), and 13 are returned to the judge as non-findings at this base (part F). No file under `custom_components/` is edited; no budget file, `tests/features.py` or golden fixture is touched. Refs #3755, #3916.

Each pin drives its finding's own coordinator entry point on a live `HeatPumpOptimizerCoordinator(FakeHass(...), FakeEntry(data=...))`, configured as the finding's probe was, feeds the probe's moving input and asserts the outcome the probe measured at the unpatched tree as a literal (a sample count, a restored learner value, `None` against an array, a log record's level, a job count). Each pin also asserts the probe's own null input in the same function, so a pin that passes for the wrong reason on the null side fails. No pin recompiles a method or restates the production expression; the proof mutates the file.

`tests/mutation_ledger/killed_by/` gets 28 new `coordinator.py` rows, one per anchor whose every inventory site the pins kill. Of the 41 rows #3947 left naming `tests/features.py`, 40 are re-pointed to the script that holds their check now (38 to `tests/features_surface.py`, 2 to `tests/features_plan.py`), each only on a measured kill; one is held (below).

## Head

66feb7a838ea805bb7e73bf7f244830e92aabeb0 (`handoff/r11-d3-pins-fabric`), over origin/main 39c91a61a1. It is 0ca71954a8 plus one comment-only commit in `tests/guard_pins.py` that splits a sentence the 40-word comment ratchet refused (`tests/doc_claims.py`, 447 of 447 checks passing locally at this head). Every measurement below was taken at 0ca71954a8 (merged with #3977, no re-cut, 2026-11-30T21:36Z); the comment edit changes no executable line. The part-C before run and part F ran at the first base 7eb6c6eb4e; `coordinator.py`, `fabric_learning.py` and `price_model.py` are byte-identical between the two bases.

## Mutation proof

The proof is `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh`, which drives each spec beside it through `tools/audit/seat/mutant_run.py` (copy-tree, its NULL mutant first). `guard_pins.json` is the 34 part-C patches of `D3-FOLD.json` (e8aefbb452), re-located by text at the merge base and each widened by neighbouring lines until it occurs once; the two ambiguous texts take the note's sites (2ec5fda2 the first `if day_counted:`, d915157f the second `if 0 < idx < len(trajectory):`).

Failing test first, both runs on macOS against `tests/guard_pins.py`:

- before the pins (base 7eb6c6eb4e, commit-free tree): `SURVIVED NULL`, and all 34 `SURVIVED` (no existing check kills any part-C site, so none is a non-finding by step 2).
- after the pins (6a370cbdcc, and again at 0ca71954a8 after merging origin/main): `SURVIVED NULL`, and all 34 `KILLED`, rc=0, at both commits.

Kill table (part C, before -> after, through `tests/guard_pins.py`):

| finding | anchor | before | after | ledger row |
|---|---|---|---|---|
| 1165914e | `<module> CONST 9dd92b40` | SURVIVED | KILLED | `killed_by` written |
| cf7be12d | `HeatPumpOptimizerCoordinator._apply_learner_payloads GUARD_OFF 11bdc9a3` | SURVIVED | KILLED | `killed_by` written |
| 031dba68 | `HeatPumpOptimizerCoordinator._apply_learner_payloads GUARD_OFF 4de23387` | SURVIVED | KILLED | `killed_by` written |
| 22205dc8 | `HeatPumpOptimizerCoordinator._apply_learner_payloads GUARD_OFF 00ba86b8` | SURVIVED | KILLED | `killed_by` written |
| 355c3d7d | `HeatPumpOptimizerCoordinator._async_learn_house_heat_loss CMP_BOUND f46dde53` | SURVIVED | KILLED | `killed_by` written |
| ec4b6ee2 | `HeatPumpOptimizerCoordinator._async_learn_house_heat_loss GUARD_OFF ee187d81` | SURVIVED | KILLED | `killed_by` written |
| 2ec5fda2 | `HeatPumpOptimizerCoordinator._async_watch_learning_drift GUARD_OFF 384f7966` | SURVIVED | KILLED | `killed_by` written |
| c0ecc8e0 | `HeatPumpOptimizerCoordinator._async_watch_learning_drift GUARD_OFF b45239e0` | SURVIVED | KILLED | `killed_by` written |
| a7dd3153 | `HeatPumpOptimizerCoordinator._confidence_margins GUARD_OFF 789d92ca` | SURVIVED | KILLED | `killed_by` written |
| 7457d714 | `HeatPumpOptimizerCoordinator._confidence_margins CMP_BOUND 4d9403aa` | SURVIVED | KILLED | `killed_by` written |
| c087dc28 | `HeatPumpOptimizerCoordinator._external_heat_config CLAMP_DROP 61545c3f` | SURVIVED | KILLED | `killed_by` written |
| d915157f | `HeatPumpOptimizerCoordinator._file_lead_predictions CMP_BOUND 8a040c32` | SURVIVED | KILLED | unpinned (sibling site survives) |
| dff127b3 | `HeatPumpOptimizerCoordinator._fold_capacity_envelope CMP_BOUND 1f740344` | SURVIVED | KILLED | `killed_by` written |
| 2e4d4a89 | `HeatPumpOptimizerCoordinator._fold_solar_aperture CMP_BOUND 2a38fa48` | SURVIVED | KILLED | `killed_by` written |
| 89a3d25e | `HeatPumpOptimizerCoordinator._fold_solar_aperture GUARD_OFF aba82b00` | SURVIVED | KILLED | `killed_by` written |
| 96fe4cec | `HeatPumpOptimizerCoordinator._fold_solar_aperture GUARD_OFF 97281aaf` | SURVIVED | KILLED | `killed_by` written |
| 1a24365a | `HeatPumpOptimizerCoordinator._fold_solar_aperture BOOLOP 13bad77a` | SURVIVED | KILLED | unpinned (sibling site survives) |
| d3cad40f | `HeatPumpOptimizerCoordinator._fold_solar_aperture CMP_BOUND 13bad77a` | SURVIVED | KILLED | unpinned (sibling site survives) |
| b6ac2d53 | `HeatPumpOptimizerCoordinator._interval_space_power GUARD_OFF 1dc80a7a` | SURVIVED | KILLED | `killed_by` written |
| 21a2563e | `HeatPumpOptimizerCoordinator._observe_cop_health CMP_BOUND 70038ecd` | SURVIVED | KILLED | `killed_by` written |
| 509893a1 | `HeatPumpOptimizerCoordinator._observe_cop_health CMP_BOUND 70038ecd` | SURVIVED | KILLED | `killed_by` written |
| cd6eee1c | `HeatPumpOptimizerCoordinator._observe_cop_health CMP_BOUND 950f898d` | SURVIVED | KILLED | `killed_by` written |
| b2837799 | `HeatPumpOptimizerCoordinator._on_power_event CMP_BOUND ff55e496` | SURVIVED | KILLED | unpinned (sibling site survives) |
| 25fb4eaf | `HeatPumpOptimizerCoordinator._on_power_event CMP_BOUND bbe3b0ca` | SURVIVED | KILLED | `killed_by` written |
| 104db258 | `HeatPumpOptimizerCoordinator._record_quiet_comfort_period CMP_BOUND 7f8eb5db` | SURVIVED | KILLED | `killed_by` written |
| 8daaf4fc | `HeatPumpOptimizerCoordinator._record_quiet_comfort_period CMP_BOUND 3036d119` | SURVIVED | KILLED | `killed_by` written |
| 3cfe3977 | `HeatPumpOptimizerCoordinator._record_quiet_comfort_period CMP_BOUND a3402022` | SURVIVED | KILLED | `killed_by` written |
| 425a9196 | `HeatPumpOptimizerCoordinator._run_system_identification GUARD_OFF df929daf` | SURVIVED | KILLED | `killed_by` written |
| 0c99189b | `HeatPumpOptimizerCoordinator._settle_defrost CMP_BOUND 4069a6cf` | SURVIVED | KILLED | `killed_by` written |
| df697cc0 | `HeatPumpOptimizerCoordinator._settle_defrost CMP_BOUND 4069a6cf` | SURVIVED | KILLED | `killed_by` written |
| c7054b2e | `HeatPumpOptimizerCoordinator._track_curve_comfort CMP_BOUND e00915fb` | SURVIVED | KILLED | unpinned (sibling site survives) |
| ff56936f | `HeatPumpOptimizerCoordinator._track_curve_comfort BOOLOP e00915fb` | SURVIVED | KILLED | unpinned (sibling site survives) |
| f2a191b4 | `HeatPumpOptimizerCoordinator._update_external_heat_detection GUARD_OFF 9e1d8537` | SURVIVED | KILLED | `killed_by` written |
| 738102c9 | `_fold_flow_lift GUARD_OFF a9ba1061` | SURVIVED | KILLED | `killed_by` written |

Part F (`features_surface.json`, the 13 `fabric_learning.py` patches through `tests/features_surface.py` at the base): `SURVIVED NULL`; `KILLED` 622996d7 0e6080e5 021dc214 b3a8cff2 59027d3b 2700e28d 9d324a1d bb1abbfc 59337f7f 4542deee e347b689 72fbe692; `SURVIVED` 74dbcc2e; `SURVIVED CTRL_eqconst` (`0.15` -> `0.150`) and `SURVIVED CTRL_comment` (a comment line in `fold_buffer_cooling`). This reproduces the note's spike at this base.

## Null control

- `mutant_run.py`'s NULL mutant reads `SURVIVED` in every run above: the unedited tree passes each driver, so no kill is a broken baseline.
- Per pin, the probe's null input is asserted in the same function and must hold in both arms: for example a snapshot of non-dicts keeps the fresh learner values (cf7be12d, 031dba68, 22205dc8), 5.9 K is not learned (355c3d7d), an unchanged open-window detector saves nothing (ec4b6ee2), 901 s spacing weighs nothing (b2837799), an armed experiment dispatches one off-loop job (425a9196), a -5 C outdoor folds one flow-lift sample (738102c9).
- For the re-pin, the two equivalent edits of `fabric_learning.py` (`CTRL_eqconst`, `CTRL_comment`) read `SURVIVED` under `tests/features_surface.py`.
- The 74dbcc2e re-pointed probe's off-tie null (`null_off_tie_differs=0` over 2000 inputs at 0.9x and 1.1x the observed rate).

## Figures

- 34 of 34 part-C patches KILLED, NULL SURVIVED: `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh guard_pins`
- 12 of 13 part-F patches KILLED by the existing checks, 2 of 2 controls SURVIVED: `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh features_surface`
- 38 sites over 32 anchors, 34 KILLED: `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins`
- 41 sites over 39 anchors, 40 KILLED: `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface`
- 2 sites over 2 anchors, 2 KILLED: `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_plan`
- 285 guard pin checks pass: `env PYTHONPATH=tests/hastub python3 tests/guard_pins.py`
- scoped gate, 3 scripts: `python3 tests/closure.py select --diff origin/main`

## Red checks

Run 46556633864 at 0ca71954a8:

- `tests / fast (3.14, 3/3)`: `tests/doc_claims.py` failed one check, the comment ratchet (`tests/guard_pins.py: long units 2 -> 3`), on a 47-word sentence in this group's block comment. Caused by this diff and repaired at 66feb7a838. The cheaper detector exists and was not run: `tests/doc_claims.py` is one of the three scripts the scoped gate selects (`closure.py select`), about 31 s. The handoff prepr's steps run no scoped test script, and before the handoff the fixer ran only `tests/guard_pins.py` and `tests/structure.py`. Carry: #3755 (fixer self-check: run every scoped script before the handoff)
- `tests / closures`: `INERT READS UNDER-APPROXIMATED`, `tests/harness_headers.py` reads this diff's new `dev/audit/rounds/round11/D3/pins-fabric/run.sh`, which its committed `inert_reads` does not list. Caused by this diff; `closures-autofix` owns this repair (`ci-autofix.md`) and wrote none on this run (`AUTOFIX: skip-still-fails`) because the `tests/doc_claims.py` recording failed on the ratchet above. With that repaired, the next run's autofix records the read; no hand re-derive off Linux (`gate-scoping.md`). The cheaper detector is `tests/entities.py`/`closure.py`'s INERT classification at write time, which reads only whether a file is classified, not who reads it. Carry: #3755
- `tests / closures-autofix`: the skip above, same cause. Carry: #3755
- `code-scanning alert 70 (py/overly-permissive-file)`: inherited from main, not this diff. The alert is open on `refs/heads/main` since 2026-11-30T18:19Z at `tests/case_select.py:1368`, a file this pull request does not change (`git diff --name-only origin/main...HEAD`). Carry: #3755
- `gate`, `pr-contract / pr-contract`: aggregates of the reds above; `pr-contract` refused the body for not naming `tests / closures`, which this section now does. Main's own `tests / closures` collision (`fault_log._release`, hotfix #3989, open) is a separate red and not what this run reports. Carry: #3755

## Forward-carry

- Part C, the 34 findings pinned in `tests/guard_pins.py` (kill table above): 1165914e, cf7be12d, 031dba68, 22205dc8, 355c3d7d, ec4b6ee2, 2ec5fda2, c0ecc8e0, a7dd3153, 7457d714, c087dc28, d915157f, dff127b3, 2e4d4a89, 89a3d25e, 96fe4cec, 1a24365a, d3cad40f, b6ac2d53, 21a2563e, 509893a1, cd6eee1c, b2837799, 25fb4eaf, 104db258, 8daaf4fc, 3cfe3977, 425a9196, 0c99189b, df697cc0, c7054b2e, ff56936f, f2a191b4, 738102c9. Carry: #3916 (R11-D3-PINS-fabric, built here)
- Part F, returned to the judge as non-findings under ADR-011 step 4 (`handoff/audit-r11-judge-D3`, the D3 wave verdicts). At this base `tests/features_surface.py` (#3947's fabric-folds block) already kills 12 of the 13 `fabric_learning.py` patches: 622996d7, 0e6080e5, 021dc214, b3a8cff2, 59027d3b, 2700e28d, 9d324a1d, bb1abbfc, 59337f7f, 4542deee, e347b689, 72fbe692 (run.sh `features_surface`, above). No pin is written for them. Carry: #3916 (returned to the D3 wave judge, `handoff/audit-r11-judge-D3`)
- 74dbcc2e, returned to the judge as a non-finding: equivalent at the tie `observed == rate`, where the new rate is `rate` for either alpha up to one ULP. Its site already carries the `equivalent` triage `tests/mutation_ledger/survivor_triage/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.43344f55.json` (#3947), whose harness `dev/audit/harnesses/r11_fabric_alpha_tie.py` reads at this base `tie_max_ulps=1`, `nonties_differing=0`; the judge's probe, re-pointed to `fabric_learning.fold_buffer_cooling`, reads `tie_new_rate_differs=2488 count max_ulp=1` over 20000 ties and `null_off_tie_differs=0`. No pin asserts a last-bit float. Carry: #3916 (returned to the D3 wave judge, `handoff/audit-r11-judge-D3`; note item f3b10a01)
- 425a9196 moves no plan action (`behaviour_differs_*=0` at this base); its pin asserts the off-loop job count the probe reads (0 idle, 0 done, 1 armed), as the note's item f3b10a02 directs. Carry: #3916 (R11-D3-PINS-fabric, built here, item f3b10a02)
- f2a191b4's flag does not move; its pin reads the DEBUG record through a `logging.Handler` on the coordinator's logger (`_LrnRecords`), as item f3b10a03 directs. Carry: #3916 (R11-D3-PINS-fabric, built here, item f3b10a03)
- df4b0a01 (the design review's carry): the note's #3907 re-derive rule applied to #3930 and #3933 as well. the plan's function-state enumerator (`--between` the head's merge base and the head, plan export e8aefbb452) reads #3907 (bdaa5d8c74): `_file_lead_predictions`, `_interval_space_power`; #3930 (f5f894fba6): `_update_external_heat_detection`; #3933 (745b777021): `_run_system_identification`. Every mutated line is still present at those heads. With this block applied to each head's own `tests/guard_pins.py`, all 34 pins pass at all three heads, and the four affected pins fail under their patch there (b6ac2d53, d915157f at #3907; f2a191b4 at #3930; 425a9196 at #3933). If either PR lands first and moves its function, only that pin is rebuilt. Carry: #3916 (R11-D3-PINS-fabric, item df4b0a01)
- df4b0a02: decided by the orchestrator: no after-edges on #3930 or #3933. Carry: #3916 (R11-D3-PINS-fabric, item df4b0a02, decided)
- Carry 0 (3d3d23cb, the roster carry moved from R11-ARCH-fabric-learner): the port is done on main by #3947 (fabric folds in `tests/features_surface.py`, the #3795 retention block in `tests/features_plan.py`), so no seam script and no `tests/ci_budgets.json` raise arise. The owed re-pin is done here on measured kills: 38 `fabric_learning.py` rows now name `tests/features_surface.py` and the 2 `price_model.py` rows `tests/features_plan.py`, each on every site of its anchor KILLED (run.sh `ledger_features_surface`, `ledger_features_plan`). Carry: #3916 (R11-D3-PINS-fabric, item 3d3d23cb)
- Four `coordinator.py` anchors stay without a `killed_by` row: their finding's site is KILLED by its pin, but a sibling CMP_BOUND site under the same anchor survives (`run.sh ledger_guard_pins`), and a row asserts every site. 8a040c32 (d915157f; sibling `0 <= idx`, unreachable while `time_step_minutes` is 15), 13bad77a (d3cad40f; sibling `m["var"] >= 1e-6`), ff55e496 (b2837799; sibling `0.0 <= spacing`), e00915fb (c7054b2e; sibling `bias <= 0.0`). The siblings are outside the note's 34. Carry: #3916 (R11-D3-PINS-fabric part 2)
- `fabric_learning.py:learned_zone_temperature GUARD_OFF 3e72e988` keeps its row naming `tests/features.py`: the site SURVIVES `tests/features_surface.py` (`run.sh ledger_features_surface`), and a `mutant_run.py` attempt through `tests/features.py` read `KILLED NULL` (that script fails on the unedited copy-tree), so no kill is measured either way and the row is not moved. Carry: #3916 (R11-D3-PINS-fabric part 2)
- #3930's head moved to c41716e7bb during this work: with this block applied there, all 34 pins pass and f2a191b4's pin fails under its patch (`if state.active:` to `if False:`, line 5173). Carry: #3916 (R11-D3-PINS-fabric, item df4b0a01, re-checked)
- f3b10a04: the re-pointed rows' driver is now `tests/features_surface.py` (or `tests/features_plan.py`), so the sampled pool can draw these sites again instead of passing over `tests/features.py`. Carry: #3916 (R11-D3-PINS-fabric, item f3b10a04, done by the re-pin)
- f3b10a05: `fabric_learning` is in no `SEAMS` list of `dev/audit/harnesses/features_freeze.py`, so its spans vote `surface`. An instrument change under the freeze, not made here. Carry: #3755 (round-end instrument triage, proposal)

## Friction

- features-null-red: cost: `mutant_run.py --cmd "env PYTHONPATH=tests/hastub python3 tests/features.py"` reads `KILLED NULL` (the unedited copy-tree fails `tests/features.py`), so a row still naming it cannot be re-measured through it. Carry: #3755 (round-end instrument triage)
- mutant-run-anchor: cost: `tests/mutation_table.py --anchor <anchor> --scripts tests/features_surface.py` died after 14 min in `clone_tree` (`git worktree add --detach` exit 128) on this shared checkout, where `git fetch` also hit a stale case-colliding ref lock (`refs/remotes/origin/dispatch/fixer-R11-ARBITER-PLANT.lock`). Workaround: the anchors' sites taken from `mutation_table.inventory()` and driven through `mutant_run.py` (the `ledger_*.json` specs). Carry: #3755 (round-end instrument triage)
- probe-drift: stale: three judge probes anchor by line number (2ec5fda2, c0ecc8e0, ec4b6ee2) and two drive `SimpleNamespace` coordinators that #3947's and later edits outgrew (ec4b6ee2, 738102c9: `_commanded_split`, `_thermal_params.mixing_valve_mode`, a weakref meter table). The first two were re-anchored to their current lines and read as the judge measured; the last two are measured by their live-coordinator pins instead. Carry: #3755 (round-end instrument triage)
