Fix review: merge b570a55da75661b9d9bc6a610a07a7251110a6a1

bus-nonce: 780b01c6c1a2b937d990ea40daf9e3a6

**Condition: this head lands only inside the merge of #4853 at 27de281a295b, after #4852 at ba97b02c870c and #4851 at 6e8539285c92. It is never merged alone.** Alone it turns main red, for the first reason below. #4853's head contains this one, so that merge brings it in.

Confirms, at the same head, the round 3 merge verdict on `probe/pre-4857-b570a55d`. Another reviewer wrote it and ran its suites and mutants. The head has not moved since. That verdict did not run `tests/features.py` and had no mutation result; both have since come back red.

## The two reds of this head, and what clears them

I built the tree of the stated order on main 219b6b722fb1 and checked both there.

1. `tests/features.py`, red in the cloud test `ciproxy/4857-b570a55d`: this pull request makes `pump_arbiter._leased` read `inp.mode` and `inp.action`, and the lease check's stub in `tests/dst_checks.py` has neither. On this head the stub as committed raises `AttributeError`; with both fields the check gives the expected answers (`ev/leased.txt`). The one-line repair, 9954ac84afb3, is in #4853 only, and it is in the ordered tree. The script passes on batch da7d20be5edd (part c), and in the cloud test of #4853's own head it is not among the failures.
2. `tests / mutation` on GitHub, and `gate` with it: 24 unpinned sites. #4852 pins 23 of them and #4851 the last one, `sensor.py:1411 RETURN_DEL`. The ratchet step of `tests/mutation_table.py`, run without driving any mutant (`ev/ratchet.txt`):

| tree | unpinned | at its base | added |
|---|---|---|---|
| this head (control) | 656 | 632 | 24, the same as GitHub's log |
| the stated order | 558 | 632 | 0 |

## The merge order

#4852, #4851 and #4853 merge in that order, with one conflict: #4852 and #4851 each pin three of the same `thermal_model.py` sites, naming a different killing test. Both records are true, so either side resolves it; I kept #4852's. The conflict is new since a bot added pins to #4851. #4842 is also inside #4853.

## Other checks

- `tests/stress.py`: over its whole-sweep budget on batch da7d20be5edd (70.89x and 71.10x against 68.54x). On batch a19c1343a92f, which contains this head, it passes at 66.16x, and at 0.91x of its same-host baseline. The cloud record `ciproxy/4857-b570a55d-r2w1b` therefore reads FAIL on that one check. It cites tvofi's order of 2026-12-23 to land wave 1's product group before the calculation count is in, with a minor speed regression fixed in a follow-up.
- Closures: PASS on batch da7d20be5edd (5d1c27de).
- Batch da7d20be5edd carries #4852 without its last pins, so no cloud test has run the exact ordered tree. The difference is pin records and the tests that kill them.
- Not run here: any full test script, the gate, the earlier verdict's mutants.

## Notes

- Note: the local-time conversion of the return instant in `away.comfort_lookup` is unpinned. Carry: R12-SEAM-solver-dhw-legs
- Note: `supply_hold.tank_reason` and `boost._dhw_floor` compare a combi store with the raw tap minimum; both predate this pull request. Carry: R12-SEAM-actuation-lifecycle
- Note: the three body notes of round 2 stand. Carry: dismissed: paperwork on this pull request's own body
