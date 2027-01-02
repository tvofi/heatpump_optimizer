The plan of a house behind a mixing valve started from the heat its radiators and floors would give if they matched the pump's rating. That figure describes the pump, not the emitters. Radiators on a large pump were believed several times stronger than radiators sized for the house, and the plan then asked for water too cool to hold the rooms. This change implements ADR-R13-008 (design `a0d1ee4bdd`, reviewed).

- **What an emitter starts at.** Before a house has shown anything, each floor or zone group runs on the weaker of two figures: the pump's rating, and a first figure sized on the configured heat loss at a 36 K design difference. A size the owner gave stands. Learned strengths are still multiples of the first figure.
- **A stored value that no sample stands behind gives way.** The rule is R13-SEAM-LEARN-EVIDENCE's `taught`; here the emitter record takes it. A seed from an earlier store keeps its value, and so does a record with no count beside it.
- **Whose loop a return sensor sits in.** A house of two floors with a return sensor is asked ("Floor return sensor sits in", six languages). The reading goes to that floor's slab. Unanswered, it is the lower floor's as before, and it is used nowhere where that floor has no slab.
- **A written flow keeps its ceiling from the start**: 55 °C, and 45 °C where a slab sits behind the valve. For zone groups that is now judged by each group's own slab.
- **Cold water at the valve's probe** lowers the learned valve shift only where the loop is seen to run, and not in a cycle with a defrost. It ends a shift upwards in every house; without a pump entity such a shift could before only rise.

Houses without a mixing valve plan as before, to the bit.

## Who gets another plan

Predecessor against this change, 384 houses from the configuration (one and two floors, radiators, floor heating and fan convectors, no tank, 35 l, 750 l and a wood tank, four valve modes, with and without hot water), one day at -10 °C and 3 kW:

| valve | houses | changed |
|---|---|---|
| none | 96 | 0 |
| manual, read, written | 288 | 288 |

Of the 50 golden plans the nine with a mixing valve move and 41 are identical. The direction is claimed in `tests/golden/claimed_drift.txt`: more planned heat (`valve_storage` 50.5 to 75.5 kWh), a higher predicted cost (40.3 to 67.1) and a higher baseline cost (128.7 to 148.9), except `valve_storage_low_target`'s baseline (128.1 to 127.1).

**This costs money where the rating was right.** The design review puts a cold day at 83.7 against 43.0 for a house whose emitters do match the pump, until samples show it. The other way round, today's plan leaves the rooms at 14.9 °C where 16.9 was promised. One house has been measured (#5067): the rating gives 22.4 °C, the first figure 20.5, the house 22.2 to 22.4. Without samples that house starts at the first figure.

## Pending owner confirmation

- Hotter water at once, or over some days? Built: at once, as the design has it and its review recommends. Over some days would need a stored start date. No ruling was found in `dev/programme/RULINGS.md` or the plan.

## What a reviewer will meet

- The first figure leaves a plan's quarter-hour steps longer against a small tank, because weaker emitters seem to drain it slower; the first build was up to 12 K off on 20 to 50 l. The step count now never falls under the one the pump's rating gives. The worst difference between quarter-hour and half-minute steps, 48 houses, predecessor and now: 35 l 0.1 and 0.4 K, 50 l 2.1 and 0.9, 100 l 2.4 and 2.7, 300 l 2.5 and 1.5, 750 l 1.4 and 1.5.
- With a tank the hold schedule of the valve is proposed as before and loses more often: weaker emitters cannot make good the held hours. In the fixture of `tests/features.py` the objective is 162.3 held against 161.8 not held. On emitters that match the rating the schedule is adopted as before, which that fixture now states.
- A large tank pays where prices spread, more than before when it starts at the temperature the emitters ask for: 8.2 and 17.2 SEK a day on the typical and the extreme day of `tests/backtest.py`, and nothing at a flat price (2.2, 5.0 and 1.3 from 25 °C before). From 25 °C it now loses 5.8 and 15.8: the emitters need about 40 °C, so the first hours are a warm-up at any price. The backtest's tanks start at 40 °C for that reason.
- The written ceiling can now lie under what the rating's curve asks. `tests/features_model.py` states it. In the six such cells of the design review's grid the pump gives out first.
- Hand-computed valve checks in `tests/features.py` compute with the rating. They now name it (`emitters_rated`), and no expected number in them changed but four digests of the savings' reference.
- The thermostat the savings are compared with runs on the same emitters, so `REFERENCE_BASIS` goes from 7 to 8. As at each such step, a month that opened under the old basis keeps its two columns and states no saving, in every house.
- `emitter_evidence_p1.py`, `r12_emitter_rows.py` and `r12_emitter_coverage.py` under `dev/audit/harnesses/` drive the retired position between the two figures. They run on older trees only, and are left as evidence of their rounds.
- The check that the settlement credits no fixed tank charge more than it cost stands as on main. It failed on the design's prototype (0.080 on 4.114 paid, at 7 °C) because the prototype took the coarser steps; with the step count above the worst is -0.2466.

## Head

`@HEAD@`

## Mutation proof

Each of the 77 new guards, bounds, clamps and returns was broken on its own. Every one turns a check of `tests/guard_pins.py` red (`_emitter_known_pins`, 31 checks), and the ledger rows are in `tests/mutation_ledger/killed_by/`. Examples:

- the weaker figure replaced by the nameplate in `start_uas`: "emitters.start_uas: the whole zone on the figure that sums to less ..."
- the count rule off in the emitter record's load: "emitter_learning.load: a record nothing counts behind gives way ..."
- cold water folded without a running loop: "valve_store.ValveCurveShift.observe: cold water folds only where the loop runs ..."
- the nameplate left out of the step count: "zone_physics._worst_substep_rate: a small tank's steps never under the nameplate's"

## Null control

The table above: 96 of 96 houses without a valve are the predecessor's to the bit, and so are 41 golden plans. A floor that fits its pump is planned as on the rating, to the bit, where the radiators of the same check are not (`tests/features_model.py`, "null: a floor that fits its pump ..."). The curve the pump's supply bias is learned on is the rating's in every house, before a sample and after.

The finding's own harness, a two-floor house with the return sensor in the upper loop: 0.00 kWh booked at 9b111749abb5, 16.54 kWh here and in the same house without the sensor.

## Architecture score

Architecture score: dS +0.0000

No budget is raised. `class_excess_loc` and `module_excess_loc` fall and are recorded.

## Figures

- golden plans: `python3 tests/env_drift.py --all`
- structure: `python3 tests/structure.py`
- architecture score against the predecessor: `python3 tools/audit/archscore/score.py --diff`
- mutants: `python3 tests/mutation_table.py --scope changed --max 0`

## Red checks

@REDS@

## Forward-carry

- Straight-line zone groups: behind a valve the groups take the weaker figure on a straight line, while a house's emitters bend with the water. Carry: R13-NZONE-ROOM-LAW
- The supply temperature used where no meter reads it stays on the rating's curve, in front of the COP learner. Carry: R13-COP-LEARNER
- A step is charged at the COP of the tank it opens on, so the coarser the step the more a large charge is undercharged. Carry: R13-SEAM-STEP-KERNEL
- Roster edge `after: R13-SEAM-LEARN-EVIDENCE` is missing for this group. Carry: R13-SEAM-LEARN-EVIDENCE
- If R13-SEAM-LEARN-EVIDENCE moves `taught`, `adopt_house`, the defrost window or `zone_learning.replay_params`, `emitter_learning.py`'s load, `thermal_learning.observe_valve_shift` and `_apply_replay_open` follow. Carry: R13-SEAM-LEARN-EVIDENCE
- Without a pump entity warm noise at the probe still lifts the valve shift, until cold water ends it. Carry: dismissed: bounded by the next cold reading

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
