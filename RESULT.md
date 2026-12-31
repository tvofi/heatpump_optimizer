INCOMPLETE: head for review pushed and green so far; entities and features still running whole

# brc-on-m2-final: the late repairs joined with Batch R + Combi

Joined head **3f286166e34caf34bce32f161815b12ccc64668c** on refs/heads/handoff-wip/r12-brc-on-m2-final. One merge commit; its parents are every head that is in it, so nothing is doubled once the late repairs are on main:

| part | head |
|---|---|
| late repairs (pull request 5031) | 9d8268147f |
| batch, all on the frozen 948da55b12 | tests 4fed66ae6f, last five b4297b96ab (with the settled-bend repair), hot-water hold cf0a003d54, seven checks 543e81aec6, claims 3d54748ca9, size payment 3754bdc440, survivor pins 32083ae9d3 0b402045ab 11ce550fde, combi houses 7dbfc07429 |

Built by way 2 of brc-on-m2-early: `git cherry-pick -m 1 8cf2c9488e`, then the later commits one by one.

## Needs someone

1. **Pull request 5031 is red on tests/entities.py** (check "every InputReader key is an options-flow entity field"): the scan takes `LiveRead.read`, new in 36ae0e8c42, for a sensor reader. Cure: rename the method. The join calls it `LiveRead.kept`. Read from the source of 9d8268147f, where the call and the scan both stand; I did not run entities.py whole on that head.
2. `dhw_charges.hold_steps` is 0 for every combi store: it reads `getattr(store, "limited", False)` and the field is gone. v11.3.5's rule kept a disinfection charge on for 2 more steps of 15 minutes. features_plan.py calls 0 intended; then the branch is dead code. `repro/hold_steps.py`.
3. For Round 13: 49f6d69ba0 (`store_over_need_k`) raises TypeError where the plan has no tank track and there is no curve: `max()` of one number.
4. Not taken, not there yet: brc-card-drag.

## What the join had to decide

- **tank_memory.py**, the one production conflict of the first step: the batch's `store_probes` stays the one rule, with its callers and its test. `probe_readings` applies it to two readings, for the cycle and for the arbiter's live read.
- **The once-a-minute live reading** (36ae0e8c42, 91c379088d) read `combi_tank_active`, which the batch removed. It now takes `probe_readings`, and both settings of that rule are in its key. Three mutants of that line are red.
- **pump_arbiter.py**: the batch's `combi_heat_stop_c` in all four places, as in the trial. The combi limit is the store maximum; the bound of combi-stop-rule was put on, then taken out again by your note 12.
- **features.py did not compile on 8cf2c9488e.** `params=` stood twice in three stand-ins, one line from each side. `ast.parse` does not see that; every Python file is now compiled in full.
- `_gwy_*` checks: tests-last moved the section to features_model.py, so the hot-water hold's new check stands there.
- `running_cycle.judge` had eleven parameters (tests/arch_score_head.py). It takes the pair of ceilings that `legionella._cycle_limits_c` already returns, so no row was needed.
- Structure caps: the text merge gave sums no tree had (13991 where the tree has 13994; later 13989 where it has 13991). Recorded by measurement, below both parents.

The five clean merges that were wrong in the trial are right here (`arbiter_inputs`, `_plan_stay_reason`, the store guard of `_async_learn_emitters`, `RUNNER_CONDITIONAL_5030`, the class pin over repair notices). `repro/audit.py`: 29 differences, each traced to a replacement above. No use of a removed production name is left but `limited` (point 2).

## The 25 batch-E checks (277b32a5ae)

All 25 are back in guard_pins.py. 18 hold unchanged. The other 7 ask the function that does the work now:

| check | was | now |
|---|---|---|
| L3699, L3865 | call count of `opened_house`; `_substeps_and_loss` | the step equals the step of the state `opened_house` fills in; one stiff step equals two halves |
| L626, L640 | `_settled_two_zone` | `_settled_groups`, same figure to 1e-6 |
| inactive source, coldest floor | `single_valve_rates`, `valve_two_zone_batch` | `simulate_step`, `simulate_trajectory_batch` |
| throttled exo, wood | `buffer_exo_kw` | `store_below_kw` |
| 2z flow target; 1z slab flow | `two_zone_flow_set`, `valve_flow_set` | `nzone_flow_set` |
| wood at dt 0 | `_step_legacy_throttled` | `simulate_step` at dt 0 |

The lost L626 check found a fault in 948da55b12: `_settled_groups` left out the radiators' bend, and its steady house stood about 0.5 K too warm. Repaired by brc-last-five (eba4b396f8). `repro/settled_bend.py`.

One other pin has a new figure: the warm-night half width is 0.5975 on the one engine, 0.6033 before; without the clamp 0.6117.

A hand-built `SourceStep` of capacity 0 steps the house otherwise than no source, on the batch alone too. Production never builds one (`SecondSource.at` gives None), and a planned horizon is the same to the last digit: `repro/zero_source.py`.

## Runs

Each script whole, on the last tree it was run on. a924c3d201 to 64bcdc9fa2 changes the test plant, pins, ledger rows and one method's name; from there to the review head only `judge`'s signature, pins and ledger rows. "review head" for guard_pins to mutation_table is this head, or its last commit before the structure record.

| script | tree | rc | last line |
|---|---|---|---|
| block_duty | a924c3d201 | 0 | ALL 286 BLOCK DUTY CHECKS PASSED |
| comment_ratchet | 64bcdc9fa2 | 0 | comment_ratchet: OK |
| config_flow_steps | a924c3d201 | 0 | ALL 1445 checks PASSED |
| cycle_lane | 64bcdc9fa2 | 0 | ALL 30 checks PASSED |
| doc_claims | 64bcdc9fa2 | 0 | ALL 493 checks PASSED |
| dst_checks | a924c3d201 | 1 | 8 of 162 DST / QUARTER-GRID CHECKS FAILED |
| entities | a924c3d201 | 1 | 1 of 3498 ENTITY CHECKS FAILED |
| features | a924c3d201 | 1 | 1 of 6435 FEATURE CHECKS FAILED |
| features_actuation | a924c3d201 | 0 | ALL 740 FEATURE CHECKS (ACTUATION SEAM) PASSED |
| features_inputs | a924c3d201 | 0 | ALL 386 FEATURE CHECKS (inputs) PASSED |
| features_model | a924c3d201 | 0 | ALL 1192 FEATURE CHECKS (MODEL SEAM) PASSED |
| features_plan | a924c3d201 | 0 | ALL 690 FEATURE CHECKS (PLAN SEAM) PASSED |
| features_surface | a924c3d201 | 0 | ALL 1474 FEATURE CHECKS (surface) PASSED |
| harness_headers | a924c3d201 | 0 | ALL 120 HARNESS HEADER CHECKS PASSED |
| optimality | a924c3d201 | 0 | ALL 116 OPTIMALITY CHECKS PASSED |
| physics_metamorphic | a924c3d201 | 0 | ALL 38 PHYSICS METAMORPHIC ORACLES PASSED |
| setup_outcomes | 64bcdc9fa2 | 0 | SELF-TEST passed (88 arms) |
| typing_ruler | 64bcdc9fa2 | 0 | ALL 12 typing-ruler source checks PASSED |
| guard_pins | review head | 0 | ALL 1198 GUARD PIN CHECKS PASSED |
| features_dhw | review head | 0 | ALL 217 FEATURE CHECKS (DHW SEAM) PASSED |
| structure | review head | 0 | STRUCTURE RATCHET PASSED |
| arch_score_head | review head | 0 | ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED |
| boost_duration | review head | 0 | ALL 75 BOOST DURATION CHECKS PASSED |
| mutation_table, base 9d8268147f | review head | 0 | no unpinned site; ledger agrees |

Drift, `env_drift.py --all`, on a924c3d201: drift 91c379088d rc=0; drift origin/main rc=0. No unclaimed drift, no stale claim. Not repeated on the review head.


`dst_checks.py`: 8 of 162 red here, the same count on the batch alone and on the late repairs alone in this box; not looked into.

Mutants of the joined lines: 13 of 13 red, the unchanged copy green (`repro/mutants.txt`, run on an earlier head); the three of the live reading's key on the later one.

## For the pull request, `## Architecture score`

dS +6.0851 against 9d8268147f (duplication 5 to 3, functions over ten parameters 12 to 6). Three rises need a line. The last two are the batch's own:

- coord_footprint 2067 -> 2068: the arbiter's live reading names both settings of the store's probe rule where it named one flag.
- literal_clone_copies 95 -> 97: zone_physics.py 655 and 656 take the last air and the last slab temperature of each zone in the same form.
- reflective_writes 11 -> 13: thermal_model.py keeps the direct heat's COP column on the model and marks the function with it (2135, 2138).

## Not covered

- card.mjs, stress.py, the golden recording and the home-assistant environment were not run here; boxes fin-b to fin-d have them.
- The red history is not read in a box.
- One BLAS kernel, one thread.
