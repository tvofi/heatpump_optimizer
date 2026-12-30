COMPLETE: joined; every red left in the nine scripts is also on the preview alone; one decision open (what limits heat into a combi store)

# brc-on-m2-early: the late repairs merged into the big-batch preview

Merge commit **8cf2c9488edd7a284e672a4261573b1179b5685a** (parents d3371c25c8, the preview, and 3321d46ddb, the late repairs; base a5b4956115). RESULT.md and its files lie on top of it.

## In short

- The two join. Eight files and three ledger entries conflicted; no repair of either side is lost in production code. `repro/audit.py` compares every line each side added or deleted with the join: 25 differences, all of them the replacements listed below.
- **Five clean merges were wrong**, and are repaired in the merge commit (see "Clean merges that were wrong"). The worst: the arbiter read `combi_tank_active`, which the batch removed, so every pass with a known state stopped with an AttributeError.
- The combi stop holds: 45 written five times. **One decision is open:** in the batch the limit is the store's own maximum. A house that set only its hot-water set-point to 45 is written 46, 48, 50, 53 and 55 again, as before the repair.
- Every red left in the nine scripts is also red on the preview alone. None comes from the join, none from the late repairs.

## Decision for the owner: what limits heat into a combi store

| tree | limit given as | written at a supply of 45, 47, 49, 52, 54.5 |
|---|---|---|
| base a5b4956115, without the rule | hot-water set-point 45 | 46, 48, 50, 53, 55 |
| late repairs 3321d46ddb | hot-water set-point 45 | 45, 45, 45, 45, 45 |
| preview d3371c25c8 | store maximum 45 | 45, 45, 45, 45, 45 |
| merged | store maximum 45 (`buffer_max_temperature`) | 45, 45, 45, 45, 45 |
| merged | hot-water set-point 45, store maximum left at 70 | 46, 48, 50, 53, 55 |

`repro/r33.py` cannot run as it is on the merged tree: it builds `ThermalParameters(dhw_combi_tank_enabled=...)`, a field that is gone. `repro/r33_batch.py` is the same script with that call in the batch's terms; on the old trees it makes the reviewer's own call.

- The late rule: `pump_heat_stop_c`, the hot-water limit, or the water the emitters need where that is hotter.
- The batch's rule: `ThermalParameters.combi_heat_stop_c`, the store's maximum capped by the pump's outlet limit. The curve does not lift it.
- I kept the batch's rule, since its store is two layers and only the lower one takes room heat. `store_as_two_tanks` does not carry an old hot-water limit over to the store maximum. So the late repair's effect ends for a migrated house that never set that maximum. If that is not wanted, the change belongs in `combi_heat_stop_c` or in the migration, not in the arbiter.

## Conflicts, and what was kept

| file, function | preview wanted | late wanted | kept |
|---|---|---|---|
| `emitter_learning.py` `_cycle_stop_and_refused` | `one_store` for the removed combi flag | refuse on `store_frozen` | both |
| `pump_arbiter.py` `_flow_target`, `_combi_heat_stop_c`, `_map_inputs`, `_feedback_bounds` | the stop from `combi_heat_stop_c`, a plain attribute | the stop from `combi_store_limited` through `getattr` with a default | the preview's, in all four places. Late's form would have switched itself off in silence |
| `valve_store.py` imports | engine names removed, `steepening` added | `loop_stopped` added | the preview's list with `loop_stopped` |
| `valve_store.py` `_step_series_lift` | shorter docstring | precomputed lift, adaptive substeps, `spread` gone | late's code, the preview's docstring |
| `features_model.py`, hybrid-source, steady-mean and one-slab checks (7 hunks) | the same checks on the new engine | new figures on the old engine | the preview's; it already has late's figures |
| `features_model.py`, frost mark, tank health, floor return (6 hunks) | the old checks | stronger checks with a null control; the notice is retired | late's |
| `features_model.py`, end of file (2 hunks) | the script runs past an early exit; new sections | the same; one new section | both |
| `features_surface.py` `_why_solve` | outdoor and room moved to avoid a tie | pump of 1.35 kW, which removes the tie | late's |
| `guard_pins.py` | 3 pin functions removed, 13 added | 4 pin functions added, fixes in 7 | the preview's file with late's changes put in by function |
| `optimality.py` `_CERT_CLAIMS` | one claim closed, two added | the same two added | the preview's file; both sides' copies made two checks red |
| `claimed_drift.txt` | claims of the new engine | two claims of the old engine | the preview's claims, once each. Late's figures stay as comments |
| ledger `ship_charges` ec53c45b, `_zone_diag_row` 3c9f7c08 | one renamed from 433166cf | the other renamed from it | both, whole. Git had left conflict markers inside the JSON |
| ledger `_map_inputs` CLAMP_DROP 1bb26200 | deleted | added | added; its line stands in the join, and the mutant still turns the pin red |

## Clean merges that were wrong

1. `coordinator.py` `arbiter_inputs` (from late, repair 39) read `combi_tank_active`, removed by the batch. It also gave both tank fields one level, while the batch's cycle reads two layers. The probe rule is now one function, `tank_memory.store_probes`, used by `tank_levels` and by the arbiter's live read.
2. `emitter_learning.py` `_plan_stay_reason` (late) read the removed `dhw_combi_tank_enabled`: now `one_store`.
3. `thermal_learning.py` `_async_learn_emitters`: the store guard stood twice, once from each side. Late's stays (through `CycleFlags.store_frozen`), the preview's second question is gone.
4. `env_drift.py`: late's `RUNNER_CONDITIONAL_5030` exempts `valve_storage_low_target`, which the preview claims; the gate refuses both together. The constant says "remove when Batch R + Combi lands", so it and its check in `entities.py` are gone. That fixture may still differ between processors: watch it when the fixtures are recorded.
5. `entities.py`: late's class pin over repair notices could not resolve the preview's `ISSUE_COMBI_STORE_LAYERED`, imported from `const.py`. It now looks there too.

Also repaired: two census rows in `features_model.py` for removed functions; nine ledger entries for lines that no longer exist; late's test stand-ins that lacked the batch's fields (`features_actuation.py`, `guard_pins.py`).

## Two faults in late's own pins

- **The pin of the feedback loop never ran the loop.** In `_r12_safety_s0_pins` the loop is on in 0 of 13 calls, on 3321d46ddb too; with the stop taken out of `_feedback_bounds` it stays green on both trees. The join has a pin that calls the loop at the five supply readings, with a separate tank as null control. The mutant turns it red. **Late's own branch needs the same.**
- `features_actuation.py` "P2 (#7/#10) ... exactly 1 HW start" passes because its stand-in has a tank maximum of 55 over a set-point of 50, and the real `dhw_max_temp` is the set-point. With 50 both trees give the same figures: 2 starts at 2.0 K hysteresis under a 4 kW draw. The join keeps late's cell (target 55), so it is green; the 2 starts at 50 are open.

One repair of late has no home in the join: `pump_off_confirmed` in `_r12_batch_e_v13_pins`. The preview deleted that function (e9e40a3857).

## Mutants of the resolved lines

Ten runs of `repro/mut.py`, judged by three pin functions: the unchanged copy is green, all nine mutants turn a pin red.

## Whole runs

Return code, with the red checks counted. All with one BLAS thread, `PYTHONPATH=tests/hastub`. The merged column is the published merge commit.

| script | preview | late | merged | where the merged reds come from |
|---|---|---|---|---|
| features_model | 1 (4) | 0 | 1 (4) | the preview, the same four checks |
| features_dhw | 0 | 0 | 0 | |
| features_inputs | 1, stops | 0 | 1, stops | the preview: the stand-in of `_ep_row` has no `combi_heat_stop_c`. With it, all 386 checks pass (preview 391; late retired 10 for a removed notice) |
| features_actuation | 0 | 0 | 0 | |
| features_surface | 1 (1) | 0 | 1 (1) | the preview: "without a valve one step serves any house, however stiff" |
| guard_pins | 1, stops | 0 | 1, stops | the preview: `_brc_zero19_pins`, IndexError. Run past it: the same 6 reds on both, of 1079 checks on the preview and 1105 merged |
| physics_metamorphic | 0 | 0 | 0 | |
| entities | 1 (2) | 0 | 1 (2) | the preview, the same two: `features.py` keeps the freeze (span `R12-SEAM-plant-laws` in the wrong script), and the null control that repeats it | |
| structure | 1 (2) | 0 | 1 (2) | the preview: functions_cc_over_15 25 over 23 on both; module_excess_loc +25 there, +19 merged |
| optimality (extra) | 0 | 0 | 0 | |

The four in features_model: two censuses lack `zone_physics.simulate_nzone`; "active combi migrates to unasked"; "every dhw_setpoint read is on the allowlist" (`comfort_band.py` `combi_store_needs`).

The six in guard_pins: `_brc_zero19_pins`, `_brc_last12_pins` and `_brc_v1135_bent_eq_pins` raise; `nzone_flow_set emitter_evidence`, "brc-over-main step and trajectory agree" and "N2 legionella judge knows combi store maximum" are false. `repro/gp_past.py` and `repro/fi_past.py` run the two scripts past their stop.

## When a head has moved

**Way 1, tested.** Merge the new heads on top of the merge commit; git then sees only what is new in them:

    git checkout 8cf2c9488edd7a284e672a4261573b1179b5685a
    git merge <new batch head>      # its new commits only
    git merge <new late head>       # its new commits only

| head | result on top of the merge |
|---|---|
| r12-cloud-brc-ledger-hygiene ff56539147 (from the preview) | clean |
| r12-cloud-m2-houses-456 7175ebbb1d (from the late repairs) | clean |
| r12-cloud-m2-rest-3-5 277b32a5ae (from the late repairs) | `tests/guard_pins.py`: it calls `_r12_batch_e_kill36_pins` and `_r12_batch_e_v13_pins`, which the preview deleted. Decide first whether they return, on the new engine |

Clean means no text conflict; no suite was run on these.

This works where the frozen head descends from d3371c25c8 or from its four parts and f24cf262ab. For a clean history, take the tree and give it the two real parents: `git commit-tree HEAD^{tree} -p <batch head> -p <late head> -F <message>`.

**Way 2, tested, for a batch head that does not descend from the preview.** Put the whole resolution on it as one change, then late's new commits:

    git checkout <new batch head>
    git cherry-pick -m 1 8cf2c9488edd7a284e672a4261573b1179b5685a
    git cherry-pick 3321d46ddb..<new late head>

Tested on ff56539147 with 7175ebbb1d: clean, and the first step gives the same tree as way 1. That head does descend from the preview; a rebuilt one was not at hand.

`replay/<file>.patch` shows, file by file, what was changed by hand against git's own conflicted merge. Those are for reading: `git apply` refuses 7 of the 14, because the labels in the conflict markers differ.

**After either way:** run `repro/audit.py` with the new refs, search the tree for the removed combi names, and check `claimed_drift.txt`. Each found a fault here that git did not.

## Not covered

- Of the test scripts only the nine named and `optimality.py`. `features.py`, `features_plan.py`, `stress.py`, `card.mjs`, `setup_*` and the golden fixtures were not run, though both sides changed `features.py`, `card.mjs` and `stress.py`. Several stand-ins in `features.py` have no `combi_heat_stop_c`, so it may stop part-way.
- 905afe72cb and the other late patches of the frozen head are not in this tree.
- No plant simulation; nothing here says how warm a real store gets.
- New lines have no ledger entries yet.
