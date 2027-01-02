Fix review: request-changes 8efefaa3be32f3729c4862ba60804e2f641d3f4d

R13-SEAM-LEARN-EVIDENCE, final review, delta over 184677f31d. One blocking finding, small to repair; everything else I tried holds. A repair only: no new setting or entity. Homes notice that a replaced meter starts its learners again and that a settled heat loss moves more slowly.

## Blocking
**1. In frost a room under the comfort floor no longer ends the learned lowering of the heat curve.** `learning_freeze.py:99` puts `Sample.COMFORT` among the instant kinds, so `ThermalLearning.track_comfort` refuses every read up to 30 minutes after a defrost. That read also gives the lowering up ("safety reacts at once", `curve_learning.py`, `CurveLearner.observe`), and `coordinator.py:5173` adds the lowering to the written offset after the plan.
House: curve learning on, a heat curve the integration writes, a defrost sensor; lowering 2 K, room 0.3 K under its floor, +1 C. Hours until it is given up, median / worst of 10 runs over two days (`curve_floor.py`):
| interval, defrost every | v12.0.0 | head |
|---|---|---|
| 30 min, none (null) | 0.5 / 0.5 | 0.5 / 0.5 |
| 30 min, 40 min | 0.5 / 1.0 | 3.5 / 13.5 |
| 30 min, 35 min | 0.8 / 1.5 | 14.0 / never in one run |
| 30 min, 30 min | 0.5 / 2.5 | never in all 10 |
| 60 min, 60 min | 1.0 / 4.0 | never in 5 of 10 |

The same kind drops a person's own set point change as evidence (`coordinator.py:7776`; by lines, share of reads refused measured): 97 % at a defrost every 35 min, 79 % at 45, 50 % at 60; v12.0.0 18, 13 and 0 %.
Remedy, run: `COMFORT` only in `_STANDING_KINDS` gives v12.0.0's figures in every cell above. Add a check that a miss soon after a defrost is heard. The approved design asked for this kind and did not measure this. Carry: R13-SEAM-LEARN-EVIDENCE

## Notes
- `docs/configuration.md` ("Replacing or adding a sensor or meter ... resets that learner") is wrong for an added meter: none of the 7 added meters I tried voids anything. `how-it-works.md` has it right. Correct it with point 1. Carry: R13-SEAM-LEARN-EVIDENCE
- "A change of 30 % takes up to five days" (guide and body) holds only without sensor noise. After 5 / 10 days, 1.30 being right: noise 0.05 K 1.218 / 1.277, 0.1 K 1.141 / 1.218; base 1.300 / 1.291 and 1.289 / 1.274. Say "one to two weeks". Carry: R13-SEAM-LEARN-EVIDENCE
- The body leaves the roster carry on the coldest measured zone in `track_comfort` unanswered (on the roster at 03:27Z, frozen 05:35Z), and the carries on point N12 and on the line between the two learners. Carry: R13-SEAM-LEARN-EVIDENCE
- A heat power meter exchanged for a heat energy meter, in two different slots, voids nothing, as on the base. Carry: R13-COP-LEARNER
- `coordinator.py:3566`, `or m.unplanned_charge(split)`, can no longer decide anything: `attribution` already answers such an interval as hot water. Carry: dismissed: harmless leftover condition

## Choices to judge
- 0.3 an hour: keep. An 8 h opening moves the loss 0.028 after a day (base 0.095, at 0.2 0.019); 0.2 follows a real change slower still (1.171 after 10 days at 0.1 K noise).
- Came and went between two reads: keep. Dropping out every 1 or 4 h costs no sample; short stove fires 1109 samples for 1263, and a better value.
- Meters void by replacement only: keep. Ratio settled at 99 %: keep (lower floor 1.028 after 30 days, base 1.197, true 1).
- No COP reading without metered heat just after a defrost: keep. Only houses with a power meter, a defrost sensor and no heat meter lose samples: in 30 days 411 for 1069 (every 45 min), 94 for 872 (30), 78 for 447 (60 min interval); none only where each interval holds one. They keep the last COP scale, or the setting, and the heat loss takes up the rest: asked over needed power is within 0.005 of the base in those three.

## Runs
- A season of mine (`season.py`; loss 1.2, COP 0.85 of the settings): 24 houses, 30 days, v12.0.0, base and head; two of them 90 days. v12.0.0 and base agree. Asked over needed power is at most 0.007 further from 1 than on the base in any house; with a manual valve it is 0.892 for 0.602, after 90 days 0.902 for 0.608. With a power meter and a defrost sensor the house loss ends at 1.21 to 1.36 and the COP at 1.00, where the base runs to about 2.0 and its bound 1.6. Without a power meter my rig holds the slab still: there only "equal to the base" is shown.
- Null, no event, 6 other houses, 4 days: every stored value equal; new are only the sensor ids. Commands were not compared by me: the builder's goldens hold them.
- Stores of 4 houses from v12.0.0 to the head and back: nothing lost. A restart inside an interval, with a defrost, drop-out or stove before it: equal to the base.
- Finders at both ends: m3 13, 6, 6, 15, 15 to 1, 0, 0, 0, 0 (its call to the removed listener replaced by events); h71 9 to 0; h72 1 to 0. `idle_charge.py` ran out of time here; m3_open_window and m5 not run.
- 25 mutants of mine, at least one per changed rule: all killed by the group's section, a no-op survives.
- The builder's open sites: the older suites kill 7038, heat_energy:631, thermal_learning:123, dhw_learning:275 and :309, zone_learning:361 and :400; 3566 is a leftover; heat_energy:236 survives two suites (a change stamped ahead of its read, minor). Not settled here, as `features.py` takes over 20 minutes each: pump_signals:693 and :743. **743 matters**: with its condition gone, one online drop-out of 5 minutes reads as a defrost of 67 % duty (none at the head). Add a check in the group's section. Carry: R13-SEAM-LEARN-EVIDENCE
- `tests/entities.py` (3535 checks) and `tests/doc_claims.py` (493) finished whole at this head. Main merges without a conflict. The head must be rebuilt on the base's repaired branch.

Decided in the owner's place: v12.0.0's answer to a cold room stands over the approved design, by the rule of 24 December.
