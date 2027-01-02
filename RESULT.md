Fix review: merge 9e4fa3f13fad23d14dd8c097cd3dd1652a8795bb
R13-SEAM-HOLD-LEDGER, delta from a7838d05138e, round 2 of the frozen head. Nothing blocks. `harness/` is mine; own.py, hub.py, swap12.py and back12.py also need the first review's rig.py and p4_upgrade.py beside them.

## The three findings
1. Rename after an update from v12.0.0: 0 entities left in 1926 exits. Crossed: registry kept or none, a pass whose calls all raise (lost, or arrived late), a restart before, after or both, each first restore raising, Off or removal. Control, a7838d05138e: 43 to 45 left in each 32 exits. `own.py rename`.
2. Back to v12.0.0 in a hold: 160 left in 120 exits without Off first; 0 in 240 with Off and one update first, with or without a restart between. The sentence stands in docs/configuration.md. `back12.py`.
3. Off behind a call that never returns, each of 11 entities in turn, one hub for the pump with and without its switch, both pumps, the whole curve: after six minutes 0 other entities left (a7838d05138e: 20, 25, 30, 0, 9; write door with main: 1, 0, 0, 0, 0). Once the call answers, or after a restart, all are back. `hub.py`, `own.py hung`.

## The exception: a replaced device, neither name in the registry
No value outside the new device's own range was sent in 136 runs: `write_setpoint` puts every value on its step and in its range, and a select without the option gets no call. It does lose its own value: 440 entities changed in 60 exits, for example 55 for 40 on a frequency in %. With both in the registry: 0. It cannot command a pump past its limits.

## Null control and join
- 1296 houses against the write door joined with main: 0 moved. My predecessor's 60 other houses: 0 moved in 3420 calls, stores equal to the byte, 36 with the same calls in another order.
- Every conflict read: circulation.py, coordinator.py, off_restore.py, both test files: right. The fault latch is read first and holds stale and stand-down alike. The two dispositions are right (an on/off flag; a comparison in the entity's own unit), and so is the `bool(...)`. The merge of main changes no line of the ledger.
- Whole at this head, exit 0: entities 3528, features_actuation 837, features_cycle 112, features_surface 1405, doc_claims 493, structure PASSED. Budgets fall; version, claims and goldens untouched; merges with main.
- 18 mutants: 15 die in the new section, the two of the order in features_cycle, identify-not-left lives. The builder's 40, the 17 unpinned lines and dS were not re-derived.

## Notes
- Note: body, limit 5 and the account say "as v12.0.0 did". For most entities it did not: 50 changed in the same 60 exits, curve offset and silent switch only. Strike those words. Carry: dismissed: wording of the body, the limit itself is named
- Note: where several entities of one hub hang, the others wait up to a minute for each, not "at once" as the body says. Carry: dismissed: bounded, and nothing stays
- Note: going back: where the plan had the pump off and every first restore raises, one update is too short (36 left in 120 exits). Carry: dismissed: needs a raised call in that one update
- Note: identify-not-left: an id for a hold already in `left` has no check. Carry: dismissed: v12.0.0 stores no such hold
- Note: 17 lines of the write door have no pin. Carry: R13-SEAM-WRITE-DOOR
