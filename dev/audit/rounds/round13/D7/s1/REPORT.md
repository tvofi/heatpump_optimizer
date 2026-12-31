# D7-s1, audit round 13: the ratchet's metrics (D7.M1)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Universe 25 rows (`universe.py`), examined 25, not reached none. C1 and C2 examined.

## Method

Every ratchet row was measured and recounted by a second census: recount.py (15), writers.py (4), members.py (2), unread.py (3), seam_recount.py (1). The seat's cells (check_scopes.py --seat D7-s1) are 160 lines of M1; each package module among them is parsed by every census. name_kept_members is explained row by class, not reproduced: this seat's engine keeps 9 to the ratchet's 33. C2 names no item, so it is answered by covering all 25 rows.

Two harnesses run the real coordinator over the six `tests/golden.py` scenarios, one update cycle each with the price fetch stubbed. `tables.py` caches the ratchet's tables in the temp directory; delete `d7s1_tables.json` there after a tree change. Outputs are in `RUNS.txt`.

## Findings

### D7-s1-01 coordinator_module_reach misses private reads spelled as dotted strings

Severity low, hygiene, class guess N-structure-blind.

Of the 8 (function, private member) pairs CoordinatorDiagnostics reads off the coordinator at run time, module_reach_sites lists 3; respelling those 3 constant getattr reads through the class's own _read(coord, name) drops the row from 9 to 6 with no reach removed.

Mechanism: The census sees an attribute access or a getattr with a constant name. CoordinatorDiagnostics.LEARNERS and _read walk constant dotted paths ('_learned.cop_scale'), so those reads carry no member name the census can see.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/reach_runtime.py --perturb` gives 5 unlisted reader/member pairs.

Perturbation: Spell the three constant getattr reads of CoordinatorDiagnostics.of as cls._read(coord, name), in memory (--perturb): coordinator_module_reach 9 -> 6.

Control: 0, observed_outside_pairs: the same hook over other modules sees no private read, agreeing with coordinator_private_reach=0.

Property: A private coordinator member read by a class beside the coordinator is counted however the constant name is spelled. Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/reach_runtime.py`.

Fix scope: tests/structure.py: read a constant dotted path handed to a reader with the coordinator, or listed in a table such a reader walks, as its first member; re-record the row deliberately. Or give the coordinator a public snapshot for diagnostics.

### D7-s1-02 name_kept_members counts Protocol declarations: 24 of its 33 rows

Severity low, hygiene, class guess N-structure-blind.

24 of the 33 name_kept_members rows are members declared in the bodies of four typing.Protocol classes, and declaring one more member on _Horizon raises the row by 1 although nothing untyped was added.

Mechanism: live_census treats a Protocol-typed receiver as untyped (it reaches no implementer), so a load through it reaches the Protocol's own declaration by name only. The row's stated remedy, type the receiver or delete the member, is unavailable: the receiver is typed and the declaration is the type.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/protocol_rows.py` gives 24 rows.

Perturbation: Declare one more existing name (params) on the Protocol _Horizon, in memory: 33 -> 34 (on Protocol declarations 24 -> 25).

Control: 0, with the Protocol bodies emptied no row sits on a Protocol; the row reads 7, two implementers' members having become unique names.

Property: A member a Protocol declares is not counted as possibly dead when a receiver typed as that Protocol loads it. Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/protocol_rows.py`.

Fix scope: tests/structure.py: let a load on a Protocol-typed receiver mark that Protocol's own declaration typed-live while implementers stay name-reached; re-record the lower row.

### D7-s1-03 No ratchet row sees members that are written or declared but never read

Severity low, hygiene, class guess N-structure-blind.

19 members (10 dataclass fields, 9 instance attributes) are loaded by no package code; the ratchet's dead rows count 3 of them, and ten more unread fields on OptimizationResult move none of its five dead rows.

Mechanism: live_census leaves record-class bodies out of its class constants and has no node for an attribute stored on self, so a field with no reader is invisible. OptimizationResult.space_drivers and .store_flux are neither written nor read by the package.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/unread.py --perturb --ratchet` gives 19 members.

Perturbation: Append one load of the first unread field to const.py, in memory (--perturb): unread record fields 10 -> 9.

Control: 0, run-time reads by package code over six cycles; 7 of 8 owner classes driven, DhwPlan was not (read by nothing at all), and _ThreadHandle was not watched.

Property: A field or instance attribute that no package code reads is counted by a dead row. Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/unread.py`.

Fix scope: tests/structure.py: a row for unread fields and attributes. Then delete the members nothing needs. Kept on purpose and to be exempted by name: _ThreadHandle.library (keeps the library handle alive) and the ThermalModel step ledgers the tests assert on.

### D7-s1-04 The encapsulation row covers one class: 37 private reaches into others unpriced

Severity low, hygiene, class guess N-structure-blind.

37 sites in 10 modules use a private method or property of a class defined in another module on a receiver other than self; coordinator_private_reach reads 0 and stays 0 when one more is added.

Mechanism: private_reach_sites counts only receivers that hold the coordinator. Code moved out of a large class can keep calling its privates (DhwPlanner 19 sites, HeatPumpOptimizerOptionsFlow 12) while the class and module size rows fall.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/foreign_private.py` gives 37 sites.

Perturbation: Add one planner._dhw_shortfall read to whatif.py, in memory: 37 -> 38; coordinator_private_reach 0 -> 0.

Control: 0, the ratchet's own row over the same trees.

Property: A private member of any package class used from another module is counted, not only the coordinator's. Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/foreign_private.py`.

Fix scope: tests/structure.py: a package-wide private-reach row recorded at today's value; then make the members other modules need public, DhwPlanner's and the options flow's first.

## Non-findings

- All 25 rows measure exactly their budget at the baseline. `baseline.py`: 25 rows, 0 DIFF.
- 15 size, complexity, clone, import and const rows recounted from the stated rules agree. `recount.py`: 15 of 15.
- dead_top_level_symbols, dead_nested_functions: every name no code loads is a Home Assistant entry class, one of the 4 exempted constants or an aliased import; no nested def. `unread.py`: 0 and 0 unexplained.
- dead_class_constants: the 4 rows are real; 3 are in this census, the fourth (_step_house) is stored on a parameter, not self, in valve_store.py and never loaded. `unread.py`: 3 of 4 matched, 1 explained.
- coordinator_attrs: every one of the 101 is stored at run time and no other but _ctx, which the rule exempts. `writers.py`: 102 observed = 101 + _ctx, 0 run errors over 6 scenarios.
- coordinator_multiassigned_attrs: the second role engine agrees; the 5 further names it lists are matched by method name only and are not attributes of a built coordinator. `writers.py`: 70 = 70.
- coordinator_private_reach is 0: the second role engine's 2 hits are a planner and a draw range, not the coordinator, and no outside read is observed at run time. `writers.py`: 2 false matches of this engine, 0 observed.
- coordinator_module_reach is 9 by its stated rule. `writers.py`: 9 = 9.
- dead_methods is 0 by a second receiver-type engine, which reads 1 when one dead method is added. `members.py --perturb`: 0, then 1.
- seam_cut_total: a second flow engine matches all call pairs and owned counts and reads 303; the 3 missing pairs are named: _grid_fee_cache handed back through an argument (2) and _unsub_peak_guard stored by a setattr loop (1). `seam_recount.py --pairs`: 303 + 3 = 306.
- C1's open reading: one unit need not move seam_cut_total. The cut counts distinct pairs, so a relabel is silent when seam-mates already read the same names. _dhw_confidence_band is no longer a unit; 38 of 268 units move for no relabel, and for each every name it reads is also read by a seam-mate. `seam_recount.py`: 230 of 268 units move for some relabel; 350 of 1340 relabels are silent.
- Growth of functions already over cc 15 is unpriced: 96 decision points fit with no row moving. tests/structure.py states that a max row bounds only the worst function and that a sum row was refused (#374), so this is a reading, not a finding. `bands.py`: 96 added, 0 rows moved, excess 222 -> 318.
- Clones below the 30-node window: 73 copies at 20 nodes, 16 at 25. `recount.py`: 0 at 30, 16 at 25, 73 at 20.

## Harnesses

- `dev/audit/rounds/round13/D7/s1/universe.py`
- `dev/audit/rounds/round13/D7/s1/lib.py`
- `dev/audit/rounds/round13/D7/s1/tables.py`
- `dev/audit/rounds/round13/D7/s1/baseline.py`
- `dev/audit/rounds/round13/D7/s1/recount.py`
- `dev/audit/rounds/round13/D7/s1/bands.py`
- `dev/audit/rounds/round13/D7/s1/seam_recount.py`
- `dev/audit/rounds/round13/D7/s1/writers.py`
- `dev/audit/rounds/round13/D7/s1/members.py`
- `dev/audit/rounds/round13/D7/s1/protocol_rows.py`
- `dev/audit/rounds/round13/D7/s1/unread.py`
- `dev/audit/rounds/round13/D7/s1/read_sentinel.py`
- `dev/audit/rounds/round13/D7/s1/reach_runtime.py`
- `dev/audit/rounds/round13/D7/s1/foreign_private.py`

## Unfinished

Nothing.

## Exposure

The export was not the baseline: tank_memory.py, defrost.py, comfort_band.py, silent_mode.py and dhw_draws.py each differed from 9b111749 by one line, and five macOS ._*.py files made tests/structure.py stop with UnicodeDecodeError. This seat found that by comparing the export with the commit and saw the five changed lines; they are not reported as findings, because comparing is not auditing. Every number was measured on a git archive of the baseline commit. Contract texts read: COMMON.md, D7.md, dev/audit/README.md; a helper searched governance files for rulings on the ratchet's rules. No earlier round's report was read.
