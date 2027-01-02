Fix review: request-changes 96c6c4320ebd1a0d3bd94c9d22481dce5433b217
Delta 8f403f067946 to the head, without main and late heat. Last head seen: the same. Instruments in `harness/` are this reviewer's, on the final reviewer's `rig.py`. Base: late heat, afed7816750f.

## Blocking
1. **Finding 1 is repaired for a signed-in person, not for the switch's own button** (any change that names no user). The cycle repeats a command the switch already shows; where that repeat raises, `write_door.call` (`already`) answers OWED, no change of state follows to settle it, and the next minute sends it over the change. Boost at 59, ON raises and arrives 59 and 61, button off at 62: base off 62 to 91, head **on again at 62, no pause** (`d2.py`). Plan ON raises and arrives 180-190, button off 183: on at 193, base 211; OFF, button on 33: off at 43, base 61 (`d1.py`, switch, climate and input boolean alike).
   Carry: R13-SEAM-WRITE-DOOR
2. **New in this delta: a power switch call still under way counts as owed, so the tick sends it again each minute, without a bound.** `tell_switch` sets `asked` ahead of the call and `supply_owed` reads it; a call that hangs never raises, so the 15 a day do not count it. Every call hangs from 30, 5 hours: 94 calls, base and 8f403f0679 3; from a boost at 45: 112, base 6. Calls of 3 minutes, boost 45, person off at 49: base off 49 to 61, head **on throughout**, as a later copy lands over the change; the cycle's OFF at 61, person on at 65: the change is lost (`d3.py`).
   Carry: R13-SEAM-WRITE-DOOR

Repair tried for both, `harness/repair.patch` (3 files, 9 lines): a count of calls under way keeps `supply_owed` false until they return, and a switch that reads the value told is not owed. All rows above are the base's again and the gains stay (OFF refused 30-34 off at 35, away 29-34 off at 44). `features_actuation.py` passes whole with it, 820: **no check holds either point**, so one for each is owed.

## Asked
- Finding 1 by a person: all rows as base, three kinds of switch. Finding 2: closed, both lines have a check; 12 own mutants of the delta, all killed (`fmut.py`).
- Power switch: a call shown late, one dropped without an error and a reload in the middle end as base (`d1.py`). Valve and both circulation pumps: calls that hang, take 3 minutes, or raise and arrive are sent as often as base or less (`d4.py`). The table of outages and changes by hand: 111 rows, none moved. Two writers in one cycle: point 2 only. A crash was run for valve, thermostat and pump, not for the power switch; its record is not stored.
- Null: 60 houses of my own draw, boosts and hand changes in them, 4957 calls: same calls, order, values and minutes; only number text differs (45 for 45.0).
- Coverage marker: the machine's, as far as it can be shown. The check is green here whole at the head and 8 of 8 alone at 3e772162f00f. It reddens where `python` is not on the path or HEAD moves during the run; which of them the builder met is not in his logs.
- Typing error: the hold ledger's own. `off_restore._shows` is its function since a7838d0513 and is not in this tree; `typing_ruler.py` passes here.
- Whole at the head, exit 0: entities.py 3534 checks, features.py 6456, features_actuation.py 820, features_cycle.py 112, doc_claims.py 493, structure.py passed.

## Notes
- Note: main at 463533c559 conflicts in `tests/closures.json` (`tests/assistant.py`); the hold ledger's branch has it resolved. Carry: R13-SEAM-WRITE-DOOR
