Fix done: 5adcbc5fd0599f47608dd18b95fe731cc71ae302

R13-QUICK-SOLVE e: a quick answer that lost a part to an error is not sure. Pushed, fast-forward from 122b46b233, to handoff-wip/r13-quick-solve-d.
- Cure: Work.lost counts a descent and a commit of runs an error took, and an unscorable start; _sure reads it. Counts sit in lockstep.py (both places that drop), not optimizer.py: as written, module_excess_loc broke by 3.
- Paid: the help of _sure is shorter; class_excess_loc 13923 to 13922, recorded. No raise.
- Two checks in features_plan.py (broken descent, broken commit of runs; asked and not): False at the head, both True on 122b46b233.
- parts.py: wrong sure signs 40 to 3 (hurt 252 both ends); the 3 replace the whole search function and so its count.
- Null: 84 of 84 asks, seven kinds, same status, sure and plan digest as on the base.
- At the head, in the scoped gate (rc 0, 45 scripts passed, MODE SCOPED): entities 3536, features 6452, features_plan 725, guard_pins 1304, doc_claims 493, structure RATCHET PASSED.
- entities.py first read 1 of 3536 failed on this box's shallow clone; 3536 passed after unshallow.
- mutation_table --scope changed --max 0: passed; two old ledger rows dropped, two pinned. BODY.md updated. No PR; red history not read.

Notes:
- The _sure line's new pin is killed by typing_ruler.py, not a behaviour check; guard_pins.py and features_plan.py read its answer too. Carry: dismissed: behaviour checked elsewhere
- The duty-switch candidate pass swallows an error outside its searches uncounted; it drops no start and no budget drops it. Carry: R13-WHAT-IF-PAGE
