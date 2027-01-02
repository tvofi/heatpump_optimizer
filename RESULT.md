Fix review: request-changes 8f403f067946546f05120d521fa65a422a21c96e
R13-SEAM-WRITE-DOOR, final review, round 1 of the frozen head. Base 4989674191b5. Instruments in `harness/` are the reviewer's own; `rig.py` extends the hung-cycle reviewer's rig.

## Blocking
1. **A repeated switch command undoes what a person did in between** (`pump_arbiter.py:1935`, `write_supply`). A call that raised may have arrived, as `Standing` says for the other devices. The power switch stays owed even while it already reads the value told, so the next minute sends it again over a person's change. `harness/b2.py`, `b3.py`, `b3c.py`; the first three rows are the same with the pump's duty off and in Control:
   | house | base | head | with the line below |
   |---|---|---|---|
   | boost at 45, ON raises and arrives 45-49, person off at 47 | on 45, off 47, on 61 | **on again at 47, no pause at all** | on 45, off 47, on 61 |
   | plan ON raises and arrives 180-190, person off at 183 | off until 211 | on at 193 | off until 211 |
   | plan OFF raises and arrives 30-40, person on at 33 | on until 61 | off at 43 | on until 61 |
   | control: OFF refused 30-34, nothing arrives | off at 61 | off at 35 | off at 35 |
   Repair tried: `state_for(coord).supply_owed = sent is Sent.OWED and switch_reads(coord.hass, entity_id) is not on`. `features_actuation.py` passes whole with it. Owed with it: a check for the first row.
   Carry: R13-SEAM-WRITE-DOOR
2. **No check holds the power switch's retry or the hot-water pump's** (mutation-vacuous: supply-not-owed, pump-owed-lost).
   - `pump_arbiter.py:1935` set to `False`: all four test scripts the change touches pass (`features_actuation`, `features`, `features_model`, `entities`). The houses fall back to the base: OFF refused 30-34 lands at 61 for 35, ON refused 180-184 at 211 for 185. That is the larger part of D16-s2-02 (240 and 224 of its 548 minutes). `_wd_supply_tick` (`features_actuation.py:11429`) sets `supply_owed` itself, so it never reads the line.
   - `coordinator.py:3470` without `or owed`: the same four pass. With both pumps, a hot-water pump that refuses 105-107 comes on at 120 for 108 (`harness/b4.py`).
   Owed: one check through `write_supply`, one with both pumps. The 157 pins do not cover either.
   Carry: R13-SEAM-WRITE-DOOR

## The questions
- On where the base held off, or off where it gave back: none beside finding 1. Power by switch, climate and input boolean, two duties, 31 cases each: of 186, 48 follow the plan closer, 138 as base, 0 worse.
- Told twice, lost, against a person: finding 1. Nine other outputs by 13 to 22 faults: none spends more minutes off its plan at the head (`harness/outputs-base-head.txt`).
- Minimum run and pause: kept by the retries in Auto (43 after a return at 33, 193 after an off at 183). A boost passes the gate on both trees.
- Null: 160 houses the builder did not run, 15575 calls, same commands and minutes. One byte differs: the frequency goes out as 45, not 45.0.
- v12.0.1 (pull request 5800 and r13-hung-cycle at 0729969f69) joined: merges clean, all its writes go through the door, the tree check passes, and the switch's history equals v12.0.1's or the head's own gain. To do after the join, or `entities.py` is red: take four lines off `tests/features.py` (105355 against its freeze of 105351; each branch alone is within it); then `structure.py --record` (three rows better).
- The four carried cases, on base, head and joined tree: the door closes none. Pause of 2 minutes: open, comes with v12.0.1. Switch call that never returns: open, and an Off after it leaves the pump off. Comfort with both blocked: open. Crash with the pump off: off for 8 hours. The body names none of them.
- Finders' harnesses at both ends: every figure of the body's table holds. Budgets fall by code that moved; version files, claims and goldens untouched.
- Own mutants: 16, 12 killed by `features_actuation.py`. Beside finding 2: loop-not-booked is killed by `features.py`; freq-booked-unsent changes no command, its two ways in return earlier.

## Notes
- Note: body: the four carried cases and their answer are missing from the known limits. Carry: R13-HUNG-CYCLE
- Note: one device that never answers (valve, curve, topic, pump) stops the power switch for good, on both trees: 180 of 480 minutes wrong. Not in the body. Carry: R13-HUNG-CYCLE
- Note: a device that raises after 4 to 9 minutes delays the others 1 to 15 minutes more in 7 hours than the base, since its retry holds the tail; bounded by 15 a day. Carry: dismissed: bounded and small
- Note: a frequency number that was away and comes back with another value is not told again, 422 of 480 minutes, as on base; the limits do not name it. Carry: R13-SEAM-HOLD-LEDGER
- Note: `entities.py` has one red on r13-hung-cycle without the door: the P2 plant `_p2_step_gone` removes one of now two hand-back calls. Carry: R13-HUNG-CYCLE
- Note: no setting for a second compressor or a script as power control exists, so neither was run. Carry: dismissed: nothing to command

## Decided in the owner's place
Finding 1 blocks although the base also overrides the switch at its next cycle: the restart with no pause is new, and the same fault blocked twice before on the thermostat (W9, W10). The repair is one line. Next round: that delta alone.
