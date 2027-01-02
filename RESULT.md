Fix done: d8cb414b84bde148b48dd60f5c19b8a7ff3d11c7
Code: refs/heads/handoff-wip/r13-step-pass. Group R13-SEAM-STEP-PASS, issues 5083, 5092, 5103, 5104, 5186, 5210, 5211, 5236. BODY.md and TITLE.txt beside this file.
Bases merged: hold ledger 9e4fa3f13fad, frequency split with its repair 22d6a213f683. Then three commits, coordinator.py alone in the last.
Whole at that head, exit 0: features 6456, features_actuation 867, features_cycle 124, features_surface 1406, entities 3528, doc_claims 493, typing 15 (mypy strict), structure (no raise, three rows fall).
Scoped gate (GATE_SCOPE=auto) at that head: 43 scripts passed, 2 scoped out, exit 0.
mutation_table --scope changed --max 0: passed; also pins 15 sites the two bases had left unpinned.
Loop calls per cycle: 236 below the merged bases on all five labels.
Before and after: own checks for 5083, 5210, 5211; the finders' harnesses for the other five and 5210. All fail or count there, 0 here.
Null control, 432 houses: the same calls in every minute, but for the 72 houses with hot water off under Control (5092 itself).
Frequency control, nine arms: as before in eight; after a person's Cool no later step's frequency is sent.
prepr, scoped (code steps skipped): two refusals, both expected: the licence box is unticked as ordered, and main does not merge cleanly.
Main against this head conflicts in off_restore.py, tests/entities.py and tests/features_actuation.py; the joined hold ledger (a08a1e1f5718) against it only in tests/entities.py. Carry: dismissed: the join on that base is the orchestrator's
The finder's two s2-twin harnesses are on no ref; own checks cover their cases. Carry: dismissed: no evidence is missing for the eight issues
Frequency in an idle step under the frost hold without a water set-point. Carry: R13-SEAM-POWER-LOOP
The pause that starts the pump, the extra start without a mode select, the two leads on the power loop. Carry: R13-SEAM-POWER-LOOP
No blocking point.
