Fix review: merge 94c26a12f483601548fd569f0e57822ca9e401bb
Seat: 4243fcc6da17
R13-SETTINGS-TABLE, delta 8864de170fb6 to the head. Nothing blocks. Bases: main 463533c559, the merge commit edf73cf654, v12.0.0. All by run, with harnesses this reviewer wrote.

1. Values: every one of the 243 parsed fields (244 with the raw mapping) has the same default, type included, before and after the 145 moved. So do 4,860 odd stored values, their repairs, and 405 saves built from v12.0.0's own form (parsed fields, thermal model, factory reset; 51 of them migrated). Against main and v12.0.0 nothing in the defaults moves but the added mark comfort_weight_old_scale, which is main's. Control: one table default turned moves that default and 228 saves.
2. Limits, steps, units and required marks: 294 settings in kronor and in euro (588 drawn fields) equal main and v12.0.0. The keep-list is equal before and after the move (114 keys; the six more than main are the group's own).
3. The two action cases: both red with options and data swapped, and only they of 1466. 80 combinations of stored and asked values answer as on main.
4. Recorded figures (125 fields): a coarser step, a wider limit, another unit, a money step, a dropped and an added "required" are each red.
5. Merge: the conflict was one import line, rightly joined. The head merges cleanly into main 307d9a2dff. Comfort weight on load over 2,592 cases: always within 0.1 to 20, and differs from main only as the body says, but for note C.
6. Rerun whole at the head: features_surface 1466, config_flow_steps 1448, structure, all passed. Three of the four new ledger rows re-proven red. The bench ref agy-bench-settings-table was not there: entities, features, golden drift, typing and the gate are the fixer's word and were not rerun. Recorded bug causes were not read.
Docs: none: the delta moves where a default is read, not its value | none | none

Notes
- A. harness: `tools/audit/enumerate.py d1-inputs` lists 71 inputs on main and refuses at the head (config_flow.py:1256, an entity selector outside an `_F` row), already so at 8864de170f. The delta adds a second fault behind it: the keep-list is now imported, so `wiring_slots` returns 70 of 71 and drops CONF_COMPRESSOR_FREQ_SENSOR without a word. No check runs this census on the tree. It must read `setting_ranges.OPTION_ROWS` and `WIRING` before the next audit round uses it.
  Carry: R13-CHECKS-SAY-RED
- B. test gap: a wrong default in the table now moves form and integration together. With the price surcharge's row turned, config_flow_steps was red before the delta and no longer names it; the recorded figures of point 4 leave defaults out. Frost hold and tank room are still caught. Other suites were not tried for the surcharge. Adding the default to the recorded figures closes it.
  Carry: R13-CHECKS-SAY-RED
- C. A typed comfort weight of 0.5 that v12.0.0 had raised to 1 is put back on load, but not on a roll-back to a record from before the update where the currency is not near the krona: in Danish kroner 1.5 instead of 0.8, in zloty 2.5 instead of 1.3. Main gives the same 1.5 and 2.5.
  Carry: dismissed: no worse than main and only on a roll-back to an old record
