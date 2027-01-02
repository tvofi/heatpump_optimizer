Fix review: request-changes f5163930b9d8a451659efbbb244d2d67c6adce75
Seat: 22c54259562c
R13-SEAM-LEARN-EVIDENCE, delta 03f78fe6c094..f5163930b9. The reported sentence is true now and the join with 463533c559 is right. The same list names a second sensor wrongly, and main has moved into a conflict. Words and one import line; no code question.

Blocking
1. `contract: docs-false docs/how-it-works.md` (:1296-1297, the bullet this delta edited; the group's own text, not on main). It says a temperature sensor resets its learner "also when it is added or removed (... supply, return, ...)". The pump's own "Return water temperature" (heat_pump_return_temp_entity) is in `fabric_learning._METERS` and in no learner's row, so added or removed it resets nothing. Run on the delivered coordinator (flow_meter_reset.py with that slot): 40 samples stay 40 added and removed; nulls: nothing changed 40, the floor loop's return sensor added 40 to 0. The earlier review missed it. docs/configuration.md:2152-2157 says the same of any temperature sensor a learner is fitted on, and its list of what resets nothing leaves out the water flow sensor and this one. Remedy: how-it-works, "floor loop return" for "return", and the pump's return sensor beside the flow meter in the next bullet; configuration, "Adding or removing a power, heat or electricity meter, the water flow sensor, the pump's return water sensor or a COP sensor resets nothing by itself". Carry: R13-SEAM-LEARN-EVIDENCE
2. Conflict with main 307d9a2dff (#5824, merged after the handoff): custom_components/heatpump_optimizer/drift.py, the import block. Keep `date` in the datetime line and main's `from functools import lru_cache`. 8cc5845e0b still merges cleanly. Carry: R13-SEAM-LEARN-EVIDENCE

The brief's points
- House circuit flow sensor: reviewer's harness, 40 to 0 added and removed, nulls 40 to 40 (main: 40 throughout). All 22 learner sensors through `swapped_learners`: the seven of _METERS reset nothing added or removed, the other 15 do. README, strings and the other guides have no such sentence. Carry: dismissed: true as reworded
- Join with 463533c559: against both parents the changes are each side's own, line for line, but for the added-up sizes in structure_budgets.json. features_model.py loses no line of either side beyond the 5 and 15 the sides deleted themselves; checks 1098 + 5 = 1103 call sites. Carry: dismissed: read back whole
- tests/features.py: its syntax tree is identical before and after the 9-line commit, 5876 check calls both; no check lost. Carry: dismissed: comments and blank lines only
- 117 pins: not a block, as briefed. Carry: dismissed: another seat's ledger files

Docs: what an added or removed sensor or meter resets | replac, adding, removing, meter, flow sensor, return, reset, restart | docs/how-it-works.md:1296, docs/configuration.md:2152
Runs at the exact head, whole: features.py did not finish here (no failure in the checks it printed); features_model.py 1331, entities.py 3529, doc_claims.py 493, structure.py passed, exit 0 each. Not run: gate, prepr; red history not read.
