INCOMPLETE

# Trial for R13-STEP-INPUT: the step takes one record and returns what it booked

Everything here holds for one head, the speed branch at 10b2321257fb (2027-01-02, step kernel included); the script alone was also run on two later branches (answer 7).
"Booked figures" are the side results a step leaves on the model today (`model._step_*`). "The walk" is `simulate_trajectory_with_dhw`.

## The script
`python3 step_input_move.py <clean tree>`, with `definitions.py` beside it, moves the tree in place in 27 s (25 s of processor time).
At this head it moved 219 calls of the step, 47 of the walk and 72 reads of a booked figure, and found every definition it replaces.
The new tree differs in 44 files, 565 lines in and 717 out.
It prints two kinds of line for a person. `ANCHOR` names a function somebody else has changed since; its new text is then written by hand.
`HAND` names a call no rule can move, with file, line and reason. There are 65: 30 x the step named, not called, 10 x booked figure read where the step is not called, 8 x star in the step's arguments, 6 x star in the walk's arguments, 5 x booked figure read after other code held the model, 4 x a stand-in for the step, 2 x the step and its figures in one expression.
`--compare <old tree> <new tree>` checks that every argument stands in the field it had: 278 calls are the same. One differs on purpose: the
coupled walk's own call now passes the pump meter's default, `None`, by position.

New shape: `simulate_step(state, StepInput(power, outdoor, ...), dt, house_heat_kw=, limits=)` returns `StepResult(state, booked)`. `booked`
carries the two tanks' refused heat, the second source's heat, the emitters' heat, the wood tank's draw and loss, and the house meter's
correction. The walk takes `DhwWalk(step_hours, dt_hours, draw_rates, valve_targets, trail)`. `replay_step` takes the record, returns the state.

## Questions and answers
1. **Are the figures equal to the last bit?** (run) `same.py` builds random houses: one or two floors, zone groups, no valve, a fixed and a
   steered one, wood tank, combi tank, second source. It compares every float of the two trees in hex, on one machine, with one BLAS thread.
   - 12 houses: 0 of 12 step runs of 16 steps, 0 of 8 walks and 0 of 179 learner results moved (9,164 floats).
   - 60 houses more: 0 of 992 results of these three kinds moved (49,425 floats).
   - Solved plans: equal, 0 of 548 result fields moved over 9 houses of 24 steps (4,693 floats). Left out because two runs of the old tree differ in them: predictive_info, run_why, solve_time_ms.
   - Control: with the old tree's heat losses 1e-12 larger, 108 of 199 results move.
   - Not covered: joined tanks without a valve, and the replay's trip through the worker process. In the old tree the wood tank's draw and
     loss and the house meter's record were cleared before each step, because the old step does not always do it (trap 1).
2. **Does the approved design fit what has been built?** Not in four places. (read; c is arithmetic)
   a. The prototype py-5 moves the input only. Returning the booked figures also changes `valve_store.metered_step` and every test that reads them.
   b. The group lists 6 package files. The move changes 13; not listed are away, dhw_planner, diagnosis, optimizer, sysid, topology, valve_store.
   c. The promised +2.00 needs three parameter lists gone, the walk's among them, with R13-SOLVE-RECORD and R13-INPUT-RANKING already landed.
      Neither is in the group's `after`. Without the walk's list it is +1.00; before those two groups it is +0.81.
   d. "About 250 test call sites" is 194 calls of the step and 55 of the walk.
   Smallest change: name the returned figures, the walk's list and the missing files in the group, and add the two groups to `after` or promise +0.81.
3. **Who uses the booked figures?** (read) Three modules write them, where the plan says two: zone_physics, thermal_model, valve_store. In the
   package they are read by hybrid_source (source, emitters), flow_lift (wood tank's draw and loss), valve_store (emitters) and the walk
   (source). flow_lift copies the whole model only to keep them off the live one; the returned record makes that copy unnecessary.
   The refused heat and the house meter's correction are read by tests alone.
4. **What still lies on the model afterwards?** (read) `_emitter_factor`, which `metered_step` sets while it repeats a step: an input that is
   not in the record. Also the hot-water step's three `_step_dhw_*` figures and the two `*_store_below_refused`. The trial leaves them all.
   To decide: should the factor become a field of `StepInput`? Tests set it in guard_pins 8950 and 8970, features_model 15383-15404 and
   16638-16643, features_surface 696-700.
5. **Who else is changing these lines?** (read) one-engine-end 3e0d30ef3016 (4 package lines, 7 new test calls) and sysid-one-fit 91cbcb5a3d30
   (4 and 9; it keeps the argument `house`, which the step never reads). hot-water-step f7668c0a8009 and solve-record 7e852f6f08f0 only indent
   the walk's call. seam-pins de8c44b61eaf changes 3 lines, owner-setup-tests ec6ef7b42103 2. Run the script after the first two have landed.
6. **Does a step get slower?** (run, `cost.py`) Not by the count of bytecode instructions, which load does not touch. Per step: 2,030 before and 2,050 after with one
   floor and no valve, 4,375 and 4,395 with two floors and no valve, 7,243 and 7,203 with a valve, 7,485 and 7,444 with a wood tank. Best
   processor times, old and new in turn: 21.5 and 21.9, 40.4 and 41.8, 96.9 and 95.9, 113.2 and 110.8 microseconds.
   A walk of 96 steps that calls the step each time: 749,936 before and 746,139 after with a combi tank, 780,766 and 776,873 with the coil in
   the wood tank. Its time in two runs each: combi 10.29 and 10.56 ms old, 10.58 and 10.60 new; coil 12.82 and 13.03 old, 13.16 and 12.57 new.
   So by time the two trees are within 3.5 % of each other either way, and a loaded machine cannot tell that from nothing.
7. **Does the script work on a later head?** (run) Nearly. On sysid-one-fit 91cbcb5a3d30 and on one-engine-end 3e0d30ef3016, each alone, it moves
   220 and 221 calls of the step, 47 of the walk and 72 reads, with 65 by hand. On both it misses one definition: the line in
   `step_implicit_nzone` that sets the tank's temperature. Neither merges into the speed head without conflicts: sysid-one-fit in
   tests/features_model.py, one-engine-end in thermal_model.py and zone_physics.py, both in tests/structure_budgets.json.

The structure score's own last lines, speed head against the moved tree, not interpreted here:
```
Architecture score: dS +0.8074 IMPROVES
  params_over_10 6 -> 3  +0.8074
```

## First failing tests to write
- A step leaves `vars(model)` as it was, except for the prepared-plant cache.
- Two different steps taken in turn on one model each return their own figures.
- A step that has no wood tank books no draw and no loss, whatever the model stepped before.
- The kernel reads every field of `StepInput`, and `PARAMS_OVER_10_LEFT` in tests/arch_score_head.py is without its rows for the three lists.

## Traps
1. `_step_wood_draw_kw` and `_step_wood_loss_kw` are written on the valved path only and never reset, so a step on the other path leaves the
   last figures standing. The record books 0 there. Whether a home can meet it is not settled: one model would have to change its parameters.
2. Callers pass numpy floats. The conversion to `float` has to stay inside the step, or they reach the state.
3. Three test places build a record by position: guard_pins 12702 and 19657 (`StepInput`), 15296 (`DhwWalk`, whose first field was `hours`).
4. The record's default needs `MeteredStep` when zone_physics loads; valve_store may name `StepResult` for typing only, or the imports go round.
5. Tests patch `coordinator._hybrid_replay` by name, so the trial keeps it although it now only passes its arguments on.
6. features.py 24333 reads the source text of `replay_step`; tools/audit/archscore/planted/perturb/G2_dedupe.py (13, 39, 63) quotes the old
   parameters; the mutation ledger's rows for the changed functions have to be retired or pinned again.

Left, in this order: reading the structure score printed above; a check for names the moved files no longer import, not finished; the 65 places to be moved by hand; the test suite on the moved tree, never run; the time of a step on a quiet machine; the script on the head where speed, one-engine-end and sysid-one-fit stand together.
