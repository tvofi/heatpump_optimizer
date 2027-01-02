Second reading done

# Second reading of the chain: R13-SEAM-SOLVE-RECORD and R13-ONE-ENGINE-END

Second, independent reading under dev/governance/roles/fix-review.md, 2 January 2027. The first readers' refs were not opened. Three of the first reader's notes in the record builder's inbox were seen, first lines only, when I checked that my own note had arrived; my findings 1 to 4 were sent before that.

Heads. Read and measured at kernel 696222f63b, record 7e852f6f08, engine 1bd25d5d7f, speed 10b2321257. All four moved during the reading. The deltas to kernel 8cf2bee50b, record ba4e525720, engine 3e0d30ef30 and speed 5622f51bc1 were read whole and merged into the same throwaway tree: record and speed add tests, budgets and one detector change; the engine adds three fixes of 11 production lines; the kernel adds one fix in valve_store.py and zone_physics.py. The plan comparisons below were run at the first heads and not repeated at the second; the findings harness was run at both.

## Decision

As they stand the two cannot land one after the other: no link of the chain merges without a hand merge, and in one file neither side of the conflict is right. With the resolutions below they can. On the merged tree the record moves the kinds of house it says it moves and no other, the engine moves no plan, and the speed branch on top moves no plan.

## Findings by weight

### Blocking the landing (code and tests)

1. The solve record does not stand on the step kernel. Its merge base with kernel, engine and speed is main at 4989674191, and the kernel's harness r13_step_kernel_equal.py is not in its tree. Kernel and record conflict in valve_store.py (direct_limits: the kernel rewrites the sure limit by circuit and keeps the parameter held, the record removes held), tests/closures.json, tests/structure_budgets.json and, at the new heads, tests/guard_pins.py. Sent to the record's builder, note 6.

2. emitter_learning.py: record and engine conflict, and neither side can be taken whole. The record deletes make_sample and has build_cycle_sample fill exchange_kw_per_k from _exchange_matrix(params). The engine deletes _exchange_matrix and fills make_sample from zone_arrays(p.zones).conductance. The engine's side whole leaves build_cycle_sample calling a function that is gone: NameError on every cycle sample. The record's side whole keeps a second conductance matrix in the learner (the last declared value of a pair, where the engine takes the mean of the two), and the engine's check in tests/features_model.py calls a make_sample that is gone. Resolution: neither function survives, and build_cycle_sample passes exchange_kw_per_k=tuple(map(tuple, zone_arrays(params.zones).conductance.tolist())). Sent to both builders, notes 5 and 6.

3. tests/profiles.py make_sample, which the record adds for tests, imports _exchange_matrix from emitter_learning. git merges the file without a conflict, and once the engine is in, every check that builds a sample through it raises ImportError. The helper also fills the sample by lines of its own beside build_cycle_sample, so a check through it reads the helper's filling and not the production one's. Sent to the record's builder, note 10.

### Notes

4. Claims after the merge. On top of kernel and engine the record moves 0 of 50 goldens, so cool_rainy_summer, which the record claims on main, did not move there. The kernel alone moves 4 golden plans on the machine used: capacity_tariff and horizon_48h, which it claims, and narrow_band (cost 80.6894 to 80.9063, objective 94.5006 to 94.5925) and flat_prices (cost 76.31165124 to 76.31165003), which no branch claims. That machine is not the canonical environment, so this says only that tests/golden/claimed_drift.txt has to be taken again on the merged tree there, not that a claim is wrong. Sent to the record's builder, note 10.

5. How starts run has two rules once record and speed meet. The record's _multi_start_minimize runs the starts in turn where there are 64 bounds or more and together below that, in a line of its own. The speed branch's lockstep.side_by_side runs them in turn only under a work budget, and its _multi_start_minimize calls run_in_order, which the record deletes. They conflict in optimizer.py (three hunks) and lockstep.py. Resolved here as the record's body for the starts, with side_by_side kept for the continuation: every plan equal to the bit over 50 goldens and 134 houses against the tree without the speed branch, at 0.565 of its CPU time. The speed branch's check of run_in_order in tests/features_plan.py then has no subject, and the record's new pin of _multi_start_minimize (a run that spent its cap is not polished) holds on the record's body only. Whoever lands second has to choose one rule; the other resolution was not measured.

6. Budgets. tests/structure_budgets.json conflicts at every link with three different recordings (module_excess_loc and seam_cut_total: kernel 16620 and 306, record 16331 and 303, engine 16615 and 306), so it is recorded again at each landing. tests/work_budgets.json on the speed branch holds exact counts that may only fall, at its new head also the function calls of each kind of house. They were recorded on a tree that still has the lifted-ceiling descent and the hot-water work savers the record removes (walk_to_shortfall, _COP_COLUMNS). Whether a count rises on the merged tree was not measured; one that does is a raise under the budget gate.

7. The kernel's newest commit 8cf2bee50b conflicts with the speed branch in valve_store.py. It gives _at_one_water a required argument held at its call in nzone_valve_delivery; the speed branch has moved that call into _lifted_delivery. The kernel's line names T_buf and floor_temp, which in _lifted_delivery are tanks[0] and np.minimum.reduce(node). Copied as it stands the line compiles and raises NameError at the first capped second source that falls behind its curve. The engine merges with that commit cleanly. Sent to the speed branch's builder, note 7 in its inbox.

8. One save and restore remains in the solve. _with_continuation sets _breach_width_k on the optimizer and puts 0.0 back in a finally, and the cost terms of the objective row read it from there, so the row is not yet a function of its arguments. Four more attributes are written on the optimizer for the length of a solve: _approach, _initial_buffer_temp, _price_known, _pv_surplus. The record's own harness reads leaked_state=0 (control 2) on its head and on every merged tree.

9. The zones' walk is outside the record. _PlayedPlan.walk is the house's tracks. The per-zone tracks travel beside it as _Solved.zone_walk, and on the hot-water path they come from a second walk of the shipped plan.

10. Two things are called a solve record: solve_record.SolveRecord, the record of a solve's inputs, and optimizer._PlayedPlan inside _Solved, the record ADR-R13-005 describes.

## What was measured

Plans: the record builder's dev/audit/harnesses/r13_solve_record.py at its defaults, one repeat, 50 goldens and 134 houses, before and after in one environment. It is the builder's instrument. I found no finder's harness for these two groups and wrote none.

- Kernel 696222f63b against main 4989674191: 28 goldens and 46 houses differ. 48 records differ in slab_temp_trajectory alone (the kernel's #5114), 7 more in their baseline as well, and 19 plans move: 4 goldens and 15 one-zone houses. colder=0.4545 (capacity_tariff, 0.029 to 0.484 K h under its floor at a lower objective), cost_up=0.2694, score_up=0.0919.
- Engine 1bd25d5d7f against kernel 696222f63b: 0 goldens and 0 houses differ. cpu_ratio=1.005.
- Kernel, record and engine against kernel and engine: 0 goldens and 17 houses differ. The 17 are 4 floor/floor emitter houses (#5348), 4 with peaks above 3 (#5259), 2 with a learned approach (#5119, savings fields only), 4 with learned gains, and 3 with a low outlet (35 C with and without hot water, 30 C with two zones). colder=0.0084, tank_colder=0, cost_up=0.1984, score_up=0.0858, cpu_ratio=0.933, worst 1.320 (golden summer_dhw_only). No valve, tank, combi, pin, cap, blocked or second-source house moves.
- Kernel, record and engine against the record alone: 28 goldens and 47 houses differ. 19 of the 20 plans that move are the kernel's 19 with the same figures; the twentieth is the house peaks above 3, 1 zone no dhw.
- The speed branch on top, against kernel, record and engine: 0 goldens and 0 houses differ. cpu_ratio=0.565, median 0.871, worst 1.289 (space pins, 1 zone no dhw).

The record's findings harness r13_solve_record_findings.py prints the same six lines on the record's head, on kernel with record and engine, with the speed branch on top, and on the merge of the four new heads: leaked_state=0 (control 2), escaped=0, end_slab_diff_k=0.000000 saving 1.3643 (control 1.3206), fd_down=9.587131 (control 12.131896), upper_slab_gap=0.0 for all four emitter pairs, params_over_10=3.

Names: after the resolutions below the merged package compiles, no module-level name is undefined in it, and no name that one branch removes is used by another branch's production code (an ast and symtable search of my own, names of six letters and more, at the first heads).

Not measured: the engine's eight stated changes for zone-group houses by a harness of their own (none of them shows in these 184 plans); the engine's three last fixes and the kernel's last fix; the gate, the suites and the mutation tables; tests/guard_pins.py and tests/features_model.py on the merged tree. My joined copies of those two files do not parse, and each branch's own guard_pins.py stops on the merged package where it uses what another branch removed (ZoneArrays.node, which the engine removes, in three of the four).

## The conflicts of the merge and their resolution

Kernel and record:
- valve_store.py, direct_limits: the kernel's lines, without the parameter held and without its line that lifts the ceiling when not held. Signature direct_limits(p, dt_hours, house=None). No caller in the merged tree passes held.
- tests/closures.json: both sides' lines. tests/structure_budgets.json: recorded again. tests/guard_pins.py at the new heads: both sides' sections.

Kernel with record, and engine:
- emitter_learning.py: finding 2.
- valve_store.py conflicts only while the record is not on the kernel.
- tests/features_model.py: both sides' appended sections. The engine's check of the sample's conductance calls emitter_learning.make_sample and has to call what is left.
- tests/closures.json: both. tests/structure_budgets.json: recorded again. tests/guard_pins.py: both.

The three, and speed:
- lockstep.py and optimizer.py: finding 5. Here the import is batch_scores, ranked_starts, run_together, scored_outcomes, side_by_side; the speed branch's _moved_start stays; _Descents, run_in_order, evaluations_in_order and _turned go.
- thermal_model.py imports: the speed branch's, which is the superset (Callable, astuple).
- zone_physics.py, _PreparedPlant.__slots__: the kernel adds two_floors and stamp, the engine puts floors for two_floors, the speed branch puts watch and seen for stamp. Result, after the unchanged slots: masses_t, floors, worst_1t, worst_2t, ops_cache, limits_cache, horizon_cache, nzone_active, watch, seen. No reader of two_floors_slabs, plant.two_floors, plant.stamp or _state_tuples is left in the package. tests/entities.py reads _stamp in four places, on the speed branch's own tree as well.
- valve_store.py at the kernel's newest commit: finding 7.
- tests/features_plan.py and tests/guard_pins.py: both sides, less the checks of what finding 5 removes. Two mutation-ledger files renamed on one side and deleted on the other (lockstep.py run_sequentially RETURN_DEL 82a0be71 and run_in_order GUARD_OFF 4cabda1a): removed.
- Record and speed merged directly also conflict in valve_store.py, tests/closures.json and the ledger file of slab_at_rest RETURN_DEL cfc7185a; engine and speed directly in thermal_model.py, zone_physics.py and tests/structure_budgets.json.

## One owner, with all four in

The plan: one owner for the house. It passes as _PlanRecord, then _PlayedPlan (heat, score, walk, end state, hot-water charge and requirement) inside _Solved, to OptimizationResult. _dhw_requirement and _space_avail are no longer written on the optimizer, and the scalar objective is row 0 of the batch. Not yet for the zones' tracks: finding 9.

Its limits: one type, SolveLimits, and two builders in coordinator.py, one for the plan and one for the what-if, which fills the quiet caps only. The one builder belongs to R13-SOLVE-INPUTS, which is none of the four branches.

Its score: one owner, slot_drivers.PlanScore from slot_drivers.scored, with one comfort split by zone (zone_scores; score_groups is gone). Two things stay double. A house with peaks is descended on smooth peaks and ranked on the exact bill, which the record states as its F2. The hot-water shortfall is held once for ranking (_PlayedPlan.dhw_breach_cost) and once along the published track (_HotWater.breach_cost).

Its state: the end state is _PlayedPlan.end and nothing beside it; finding 8 lists what a solve still writes on the optimizer. For a house's temperatures the engine leaves one reader, zone_groups.zone_readings, and one list of slabs, house_slabs.

How a solve runs is the fact with two owners: finding 5, and the pace beside it. work.after_solve books a solve without a budget as Pace(need=spent, speed=speed) and a solve under a budget into short_speed.

So the three next groups can be built on the four without a second copy of the plan, the score or the end state. Each of them meets one of the doubles above and has to remove it, not add to it.

## What the next groups must know

R13-QUICK-SOLVE. Its design stands on the speed branch without the record.
- The plan in hand goes in as the horizon's extra_starts, which the space-only and the hot-water path both put first among the starts. No new field is needed for it. How a caller hands it in was not followed.
- The several-zone continuation it descends with is _with_group_continuation, the one R13-SEAM-OBJECTIVE removes. Whichever of the two lands first, the other's brief has to say so.
- A quick solve booked through work.after_solve without a budget overwrites Pace.need with its own small count, and the next budget is worked out from that. It needs a booking of its own, a third kind beside the full and the shortened solve. Read from the code, not run.
- It meets two rules for how starts run, finding 5, unless one is chosen first.

R13-NZONE-ROOM-LAW. Its trial stands on speed merged with engine, without the record.
- Its hook.patch is cut for that merge. Whether it applies on the record was not tried; the solve it hooks into is code the record rewrote.
- Per-room tracks are not in _PlayedPlan, finding 9. A law that ranks or limits by room needs them in the record's one walk, not from a third walk.
- Each zone's lift is in SolveLimits.zone_lifts already. Each zone's targets are worked out in the optimizer for the score and in zone_solver._own_targets for the zone table; whether the two are one formula was not compared here.

R13-SEAM-OBJECTIVE.
- The width of the continuation has to become an argument of the objective row, finding 8, or the row cannot be one function.
- Both continuations are still there, as the record states. The lifted-ceiling descent is not, so low-outlet houses have moved before this group: 3 of 134 here.
- Plans move in the record (17 of 134 houses on top of kernel and engine) and in the kernel (19 plans of 184) before the group whose plan says that plans move there, once.
- One list of limits is still two builders.

R13-SOLVE-INPUTS. The what-if's builder in coordinator.py is the second builder of SolveLimits; the record does not touch it.

Whoever lands second of record and engine: findings 1 to 4, then the claim file and the budget files taken again on the merged tree.

## Read whole, and not read

Read whole: the record's diffs of lockstep.py, dhw_charges.py, dhw_planner.py, emitter_learning.py, sensor.py, slot_drivers.py, thermal_model.py, topology.py, valve_store.py and whatif.py, its commit 9822f12f91 (no descent lifts the supply ceiling), and its record classes with their readers in optimizer.py. The engine's diffs of zone_solver.py, optimizer.py, thermal_model.py, zone_physics.py, zone_groups.py, work.py, battery.py, tank_memory.py, const.py and config_flow.py. The speed branch's diffs of optimizer.py, lockstep.py and work.py. Every delta to the new heads.

Not read: the rest of the record's optimizer.py diff hunk by hunk, its tariff.py, and the comfort-money commits under it. The engine's learner files (emitters.py, fabric_learning.py, presets.py, sysid.py, thermal_learning.py, zone_learning.py, and emitter_learning.py, learner_progress.py and valve_store.py apart from the conflict and the last fixes) and the card. The speed branch's cop_law.py, thermal_model.py, valve_store.py, zone_physics.py and store_schema.py. The kernel's diff apart from its conflicts and its newest commit.

So this reading carries the merge, the measured plans and the owners of the four facts. It does not carry a line-by-line verdict on the record's optimizer.py or on the engine's learners.

Heads when this was written, a third set: kernel 4f22da566f, record 7638c5c400, engine 3f95b09278, speed 85c1564b12. These were read by their logs, file lists and pairwise merges only, not line by line and not measured. Kernel and speed add tests and ledger rows. The engine has merged the kernel at 4f22da566f, so the conflict of finding 7 in valve_store.py now stands between engine and speed as well. The record was rewritten into five commits and is no fast-forward of ba4e525720; its package differs from that head by one line: tariff.peak_cost no longer holds k to the number of windows before it slices the sorted excess. Run on both heads, peak_cost returns the same figure in 80 cases (four shapes of days, k from 0 to 9, days distinct or not), with no error. It still does not contain the kernel, so finding 1 stands, and every pair conflicts in the files named above, kernel and engine excepted. Findings 2 and 3 stand at these heads: the record still fills the sample from _exchange_matrix and its test helper still imports it, and the engine has no such function. The record's recording of module_excess_loc is now 16340.

Left: the plan comparisons at the four new heads; tests/guard_pins.py and tests/features_model.py joined and run on the merged tree; tests/work_budgets.json and the claim file taken on the merged tree in the canonical environment; the other resolution of finding 5; a line-by-line reading of the record's optimizer.py and tariff.py and of the engine's learner files.
