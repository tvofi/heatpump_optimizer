# Trial join of the Python branches of waves 0 and 1 (poc-r13-join-python)

Written 01:36Z on 2 January 2027. Base handoff-wip/r13-repairs-joined c30f79a4c50. The 22 heads are those of heads.tsv, pinned at 00:44Z; the heads move, and every line holds for the pinned ones only. Order: order.txt, from HOT-FILES.md, ties in the brief's order.
Joined by hand, region by region: 15 of 22, through SEAM-FEEDS (commit d12b1a693c9, sent as probe/pre-t-poc-r13-join-python-tree). The last 7 are joined by rule alone, the incoming side taken unread where no rule fits (coarse.txt): for counting, not for reading. No test has run on either tree; what was measured is named at each line.
Beside this file: resolutions.txt (every region: file, line, rule or hand pick, why), dropped.txt (edits a move swallowed), A.txt B.txt C.txt (each head alone on the base; in order; every pair), the scripts.

## Who clashes in text, and how it resolves
git merge-tree of every pair of raw heads: 136 of 231 pairs conflict, 5 more are stacked (LEARN-EVIDENCE on LEARNER-LAWS, ONE-ENGINE-END and SEAM-SPEED on STEP-KERNEL, SOLVE-RECORD on COMFORT-MONEY, HOLD-LEDGER on WRITE-DOOR). Control: each head alone on the base is clean, but for tests/features_surface.py in four. Conflicting pairs per head: EMITTER-KNOWN 17, SEAM-FEEDS 17, SEAM-NOTICES 16, MESSAGE-PATH 16, ONE-ENGINE-END 16, NUMBER-DOOR 16, SEAM-LEARN-EVIDENCE 15, SEAM-SPEED 15, SYSID-ONE-FIT 13, HOT-WATER-STEP 13, DAY-RECORD 13, SEAM-ENTITIES 13, SEAM-LIFECYCLE 13, LEARNER-LAWS 12, SEAM-STEP-KERNEL 12, SEAM-SOLVE-RECORD 11, SEAM-READINGS 11, COP-LEARNER 9, COMFORT-MONEY 8, SEAM-HOLD-LEDGER 7, SEAM-WRITE-DOOR 6, SOLVE-INPUTS 3. Package files by pairs: coordinator.py 32, valve_store.py 12, pump_arbiter.py 8, __init__.py 5, thermal_learning.py 5, accuracy.py 5, emitters.py 4, repairs.py 4, thermal_model.py 4, fabric_learning.py 4, emitter_learning.py 4, optimizer.py 4.
1. Sections appended to the end of tests/features_model.py, features_surface.py, features_cycle.py, entities.py, guard_pins.py (most pairs): both kept, the earlier branch first. STEP-KERNEL moved its own section from features_model.py to features_surface.py, so it leaves features_model.py.
2. Import lists: the union, less what either side removed (utc_elapsed_seconds now comes from drift, finite_float and stored_count from const).
3. Counted literals in tests/features_surface.py, len(_sf_keeps) and len(_sf_slows): 9 and 11 on NOTICES, 7 and 7 on MESSAGE-PATH. The trial wrote 8 and 10 unmeasured; they are counted on the joined tree, never added.
4. A move against an edit in place: SEAM-FEEDS takes the weather feed, the price feed and the immersion watch out of coordinator.py and swallows 8 blocks of earlier edits (dropped.txt); each is owed again inside the moved code. _settle_defrost came back with FEEDS' old signature and was set to LEARN-EVIDENCE's by hand.
5. Hand picks that keep both meanings (file and line in resolutions.txt, lines with HAND): __init__.py async_remove_entry and the unload path (DAY-RECORD x NOTICES); coordinator.py watch_plant beside watch_booster, and the at-rest return beside draw_with_element_kw (LEARN-EVIDENCE x COP-LEARNER); the stored-number readers in comfort_learning.py:296, dhw_learning.py:287, thermal_learning.py:246 (NUMBER-DOOR x COMFORT-MONEY and LEARN-EVIDENCE); sysid.py:452 (ONE-ENGINE-END x SYSID-ONE-FIT).
6. Still open in the last 7, closed by rule only: SEAM-LIFECYCLE: __init__.py, coordinator.py x4, debugger.py; SEAM-WRITE-DOOR: circulation.py, early_cutoff.py, repairs.py; EMITTER-KNOWN: accuracy.py x3, coordinator.py x2, dhw_learning.py, emitter_learning.py x3, emitters.py, fabric_learning.py, slab_seed.py x2, thermal_learning.py, zone_learning.py; SEAM-SOLVE-RECORD: emitter_learning.py, valve_store.py; SEAM-SPEED: cop_law.py x3, optimizer.py, zone_physics.py; HOT-WATER-STEP: thermal_model.py x3; SEAM-HOLD-LEDGER: fault_hold.py x3, store_schema.py. One of them is known: _apply_comfort_weight (COMFORT-MONEY x SEAM-LIFECYCLE) is CoordinatorContext.publish_config(self, comfort_weight=self._comfort_learner.weight_in_force(...)).

## Who clashes in meaning
a. COMFORT-MONEY x SEAM-FEEDS, no text conflict. _async_restate_comfort (coordinator.py:975, commit f4afefc454) reads coord._prices; FEEDS removed it for _price_feed.rows. Measured: the joined package reads ._prices once and sets it nowhere (attrs.py; the base has no such read, the COMFORT-MONEY head has 17 lines with it). The call sits in _best_effort_cycle_step, so each cycle logs that the restating was skipped, and a weight flagged by the 7.4 to 7.5 step is never restated. Solved by reading coord._price_feed.rows. Wrong if FEEDS keeps a _prices property.
b. SEAM-LIFECYCLE x the rest: publish_config becomes a plain function (coord, /, **fields); the base and the 21 other heads define the method (self, coord, /, **fields), so a call in the old form hands two positional arguments. Measured on the rule-joined 22: two callers, both in the new form, and one reads self._comfort_weight(), which COMFORT-MONEY removed (attrs.py names it). Solved as in 6 above.
c. LEARNER-LAWS (also inside LEARN-EVIDENCE and EMITTER-KNOWN) x NUMBER-DOOR: both extract _stored_leads and _stored_pending in accuracy.py from the same 41 lines. One raises on a bad stored figure, the other reads None through finite_float and stored_count. The trial kept NUMBER-DOOR's; one owner has to be named.
d. SEAM-READINGS x SEAM-LIFECYCLE: the replay-home change stands in both as its own commit (03b0099391 of 20:48Z, 5258ae0883 of 22:45Z); each moves the debug bundle's cycle_rows from 2 to 3 and replay from 1 to 2. Between the heads debugger.py differs by 22+/12-, tools/replay/home_download.py by 33+/8-, tests/replay.py by 95+/14-. Solved by one branch carrying it and the other dropping its edition before the merge.
e. Humidity now: READINGS reads covering_forecast_row, LEARN-EVIDENCE the nearest row within HUMIDITY_ROW_MAX_H, FEEDS moves the reader into the weather feed. The trial kept READINGS' rule, then FEEDS' move; HUMIDITY_ROW_MAX_H is left unused.
f. The electric-rescue record: _record_rescue (saves the learned store at once, D17-s1-04) appended to self._immersion_events, which FEEDS moved into ImmersionWatch. The trial keeps _record_rescue as the one callback and lets it call self._immersion.record(at). Not run.
g. The grid fee: READINGS' record_secondary(reader, config) works out live_fee inside; FEEDS hands it from self._grid_fee_schedule(). The trial kept READINGS' call: two places decide whether the fee is live.
h. Goldens coord_grid_fee, coord_minimal, coord_pv_forecast_sensor, coord_two_zone: NOTICES and MESSAGE-PATH empty dhw_windows, SEAM-ENTITIES adds waiting_for in the same lines. Both lines kept, which is a guess: the four are recorded on the joined tree, not merged.
i. A gate both narrow: none at these heads. LIFECYCLE alone changes what solve_gate.py does (end_solve(gate, fixed: bool), setting_up, let_go); SOLVE-INPUTS changes a docstring there; the callers of end_solve and mode_superseded are the same bytes in the base and the 21 other heads. Wrong once another head hands end_solve a mode string, which is truthy.

## Store migrations
- Config entry: v12.0.0 and the base say 7.4. One step is added, COMFORT-MONEY's (minor below 5 and a comfort weight that is not the default sets comfort_weight_old_scale); SOLVE-RECORD contains that head and HOT-WATER-STEP has the same lines. The join has the line once and says 7.5: one step in one update, from v12.0.0 and from the base alike. Its second half is the restate of (a).
- SEAM-HOLD-LEDGER reads off_restore's record as v12.0.0 saved it (hold_migration.older: an armed entry that is null or a bare number), by shape, with no version. off_restore.py is the same file in v12.0.0 and in the base, so both enter alike; the base adds low_stop to the arbiter's record only.
- DAY-RECORD adds a store at version 1. No head changes another store's version. Not run: the chain on stored v12.0.0 data.

## Budgets
tests/structure.py on the two joined trees, with a stand-in seam for _await_first_plan; the lines it does not pass, as it printed them. Each branch alone was not run, so which of these one branch breaks by itself is open.
- Hand-joined 15: rc=1, 16 lines ok, 310 not:
  - class_excess_loc = 13196 (every class's span past 300, summed; the coordinator's 614 helper lines count in its span)
  - inherited_excess_loc = 669 (what in-package bases add past it)
  - max_method_loc = 308 (the worst one, budgeted; a count over a threshold stops pricing growth)
  - custom_components/heatpump_optimizer/optimizer.py:4371  cc=42  optimize
  - custom_components/heatpump_optimizer/defrost.py:471  cc=32  from_dict
  - custom_components/heatpump_optimizer/coordinator.py:3871  cc=31  _update_current_state
  - custom_components/heatpump_optimizer/optimizer.py:6105  cc=30  get_current_action
  - custom_components/heatpump_optimizer/legionella.py:509  cc=25  async_track_cycle
  - max_cc = 42 (the worst one, budgeted; sum_cc is refused -- see the module docstring)
  - custom_components/heatpump_optimizer/config_flow.py: 509  > 50
  - custom_components/heatpump_optimizer/entry_config.py: 228  > 50
  - custom_components/heatpump_optimizer/thermal_model.py: 133  > 50
- Rule-joined 22: rc=1, 11 lines ok, 347 not:
  - class_excess_loc = 12912 (every class's span past 300, summed; the coordinator's 646 helper lines count in its span)
  - inherited_excess_loc = 669 (what in-package bases add past it)
  - max_method_loc = 308 (the worst one, budgeted; a count over a threshold stops pricing growth)
  - custom_components/heatpump_optimizer/optimizer.py:4248  cc=42  optimize
  - custom_components/heatpump_optimizer/defrost.py:471  cc=32  from_dict
  - custom_components/heatpump_optimizer/coordinator.py:3923  cc=31  _update_current_state
  - custom_components/heatpump_optimizer/optimizer.py:5852  cc=30  get_current_action
  - custom_components/heatpump_optimizer/legionella.py:513  cc=25  async_track_cycle
  - max_cc = 42 (the worst one, budgeted; sum_cc is refused -- see the module docstring)
  - custom_components/heatpump_optimizer/config_flow.py: 510  > 50
  - custom_components/heatpump_optimizer/entry_config.py: 228  > 50
  - custom_components/heatpump_optimizer/thermal_model.py: 133  > 50
- The ledger merge driver adds both sides' deltas in tests/structure_budgets.json and tests/closures.json, for a maximum (max_class_loc) too: the joined budget file is a sum, not a measurement.

## Order recommended
The HOT-FILES.md order as computed (order.txt) held for 15 merges. Three changes, none of them run again:
1. LEARN-EVIDENCE directly after LEARNER-LAWS (it contains that head), and NUMBER-DOOR after both: between them it met the stored-number readers twice (6 files at its own merge, 4 more at LEARN-EVIDENCE's).
2. The replay-home change in one branch only before READINGS and LIFECYCLE merge (d).
3. FEEDS and LIFECYCLE stay after the branches that edit coordinator.py in place, and each merges the joined head into its own branch first: the swallowed blocks then fall to the builder who knows where each block went.

## First failing tests
1. An entry at 7.4 with a comfort weight of the old scale and prices held: after one cycle the weight is restated. Fails on the join (a).
2. A stored lead that is no number: one behaviour pinned (c).
3. A rescue in summer: the learned store is saved at once and the immersion watch holds the event (f).
4. A download made by the joined tree replays with cycle_rows 3 and replay 2 (d).
5. A v12.0.0 hold record and a 7.4 entry in one start: both migrated.

## Traps
A file listed as conflicting that carries no markers (tests/golden/claimed_drift.txt, mutation-ledger entries) was committed as its merge driver left it, unread. UNREAD and COARSE lines in the logs are shortcuts of the trial, not resolutions. tests/structure.py stops at the seam map on every tree that holds the NOTICES head: _await_first_plan (97c09b0356) has no seam there; the trial gave it a stand-in to reach the budgets.

Left: the hand join of the last 7 heads (SEAM-LIFECYCLE, SEAM-WRITE-DOOR, EMITTER-KNOWN, SEAM-SOLVE-RECORD, SEAM-SPEED, HOT-WATER-STEP, SEAM-HOLD-LEDGER); every house and suite on the joined tree; the two counted literals and the four goldens; the migration chain on stored data; the notes to the builders (those to SEAM-FEEDS, NOTICES, COMFORT-MONEY and SEAM-LIFECYCLE went out at 01:25Z and their arrival is not confirmed; SEAM-READINGS, NUMBER-DOOR, LEARNER-LAWS and LEARN-EVIDENCE got none, and what each must change stands under a to g above).
