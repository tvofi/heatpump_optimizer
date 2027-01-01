Fix review: merge fcb785fcfbbd3efe6fbb8d0d56af622e1afa1ae7

Round 5: the difference from aa24efccfdfe6ebc84bedca15d3d89e182d42c05 only. Nothing blocks. The body of #5540 has four statements to correct, listed below. Points marked "carried" were measured at aa24efcc and not run again here.

## 1. The head

- **Production.** From aa24efcc to a7dc99815fb, the merge's first parent, no file under `custom_components` changes. From there to this head the added and removed production lines are the same as main's own from 2c64fe34c45 to 371bff4f1b40, line for line.
- **Commits.** Between aa24efcc and the merge there are three more, which the order did not name: two that retire and add mutation pins, and one that lowers two structure budgets. Tests and records only.
- **Ledger files.** Merging a7dc99815fb with main again through the drivers gives the merge commit's tree exactly, no file different. So `structure_budgets.json`, `closures.json` and `closures_recorded` are what the drivers give.
- **Budgets.** `structure.py` passes here and measures `class_excess_loc` 13936 and `module_excess_loc` 16638, equal to the merged budgets. Main has 13976 and 16666: both fall, none is raised.

## 2. The new check

`features.py`, "the plan tells the control that no step has room for hot water in such a mode, and that every step has without it". Its section was run alone; the whole script did not finish in the time there was.

| `room_kw` in `optimizer.py` is given | Check |
|---|---|
| `dhw_blocked`, as written | passes |
| `False` (the value that survived round 4) | fails: room 6.0 kW in both |
| `space_blocked` | fails: 6.0 in both |
| `True` | fails: 0.0 in both |
| No stamp at all | fails: empty in both |

Round 4's second note is settled.

## 3. The body of #5540

The Head line names the right commit, and the limit paragraph is right. Corrections:

- **Forward-carry.** "runs of 2 and 6 minutes; none at the default 30-minute replanning" joins two cases. The 2 and 6 minutes are hot water blocked by a person at 17:16 and released at 17:18. That needs no new plan, so it happens at any replanning interval. Only a limit read by the plan, the main fuse, needs a new plan inside the ten minutes to restart the charge.
- **Figures, the gate paragraph.** It says the gate and the figures ran on 0d7fc51e1822 and that after it only docstrings, annotations, pins and a recording moved. aa24efcc came after it and changes what the control does (`dhw_charges.py`, `duty_switch.py`, `coordinator.py`, `optimizer.py`, `dhw_planner.py`).
  The #5065 and #5079 rows run again by the reviewer were the same at 25537fa7 and aa24efcc. The full tables and the 390-cell grid were not run again by the reviewer.
- **Architecture score.** It gives 13989 to 13979 and 16677 to 16676. Against the main merged in, it is 13976 to 13936 and 16666 to 16638.
- **Head.** "One more check" leaves out the pin commits and the budget commit named in point 1.

## Carried from aa24efcc

Full text on the probe ref for aa24efcc.

- Minutes of pump on after a limit or an order, where 25537fa7 had up to 14: main fuse, off window and hand-set off all 0. Nulls unchanged.
- One, two and three phases: the charge is held to the room left, or ends where that is under the pump's floor. Blocked, mode off, hot water off, boost off: off at once.
- #5079 table: all 12 rows equal 25537fa7. Shortest run 10, solves of 5 min: 65 and 55 minutes on the base, 5 and 1 here.
- #5065: 8-minute solves with a 9.13 A fuse: 18 min under 45 °C, 20.9 K min, 4 starts, equal to the merge base. Nulls equal.
- Ten of eleven wrong values caught there; the eleventh is caught now.
- Merges clean with buffer-rate 9ab077303b3c, emitter-jump 51faa806ace7, floor-reason 788116a2e0b9 and setpoint-climb 37189b668be2.

## Notes

- Note: behaviour: a charge that a limit or a block ended goes on again if that is gone before its 10 minutes are over.
  Carry: R13-HOTFIX-LIVE-1
- Note: body: the four corrections under point 3.
  Carry: #5540
- Note: `stress.py` at 25537fa7, one scenario far cheaper than recorded: the coordinator answers that it is load against a recorded figure, with the same evaluations and objective on both trees. Taken from that answer, not checked by the reviewer.
  Carry: #5540
