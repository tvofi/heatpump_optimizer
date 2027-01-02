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

## The learned heat loss beside unmeasured emitters

The loss learner replays each dark quarter on what the emitters are believed to give. Under a wrong belief it takes the blame: on 12.0.0 it grew to its cap of 3.0 where the emitters were weaker than the pump's rating, and on a first build of this change it fell to 0.51 where they were as strong as the rating, which took a house 1.2 K under its minimum. Two parts settle that:

- **The replay reads the delivery from the tank.** Where one tank with its own probe feeds emitters nobody has measured, what the tank lost beyond the replay's loss went into the house (`thermal_learning.replay_step`). In the trials the loss then comes out at the house's own, 1.0 or 1.5, whichever figure is true, also with a probe that reads half degrees.
- **A loss learned before this start moves freely again.** The first load of a store without the new mark (`house_heat_loss_emitters`) keeps the learned value and starts its count over, in houses whose start changed. It is not reset to 1: a house that leaks would then be under its minimum on the first day.

Five days of plans on a 24 h horizon, solved each 6 h, production's own solver, replay step and fold; radiators, 5 kW, 0.15 kW/K, a valve nobody writes, no outlet sensor; cost per day, the coldest room (minimum 18 °C) and the loss learned at the end (`ev/update_loop.py` on `probe/pre-t-fix-r13-emitter-known`):

| real house | on 12.0.0's figure | after this update | a fresh house |
|---|---|---|---|
| loss 1.0, emitters as the first figure | 56 to 60, 20.3 °C, 3.0 | 81, 43, 36, 37, 35, 18.3 °C, 1.05 | 32 to 35, 18.0 °C, 1.0 |
| loss 1.5, emitters as the first figure | 74 to 77, 18.4 °C, 3.0 | 84, 61, 63, 63, 63, 18.0 °C, 1.5 | 53, 68, 64, 63, 63, 17.6 °C, 1.5 |
| loss 1.0, emitters as the rating | 25, 18.0 °C, 1.0 | 30, 28, 28, 27, 28, 18.6 °C, 1.0 | 33, 28, 28, 26, 27, 18.5 °C, 1.0 |
| loss 1.5, emitters as the rating | 41 to 43, 17.9 °C, 1.5 | 56, 51, 52, 52, 52, 19.0 °C, 1.5 | 52 to 53, 18.6 °C, 1.5 |

On the first day after the update a house whose loss had grown pays more, and less than before from the second day on. In these trials emitters that match the rating cost 10 to 25 % more than on 12.0.0 until they are measured. Kept settled, the loss of the first row would have cost 82, 80, 80, 79 and 62.

**What stays open:** without a tank probe there is no balance to read. The loss is then learned as before, and where the emitters match the rating it comes out near 0.71, with the coldest room 0.2 K under the minimum on the fifth day.

## Pending owner confirmation

- Hotter water at once, or over some days? Built: at once, as the design has it and its review recommends. Over some days would need a stored start date. No ruling was found in `dev/programme/RULINGS.md` or the plan.

## What a reviewer will meet

- The first figure leaves a plan's quarter-hour steps longer against a small tank, because weaker emitters seem to drain it slower; the first build was up to 12 K off on 20 to 50 l. The step count now never falls under the one the pump's rating gives. The worst difference between quarter-hour and half-minute steps, 48 houses, predecessor and now: 35 l 0.1 and 0.4 K, 50 l 2.1 and 0.9, 100 l 2.4 and 2.7, 300 l 2.5 and 1.5, 750 l 1.4 and 1.5.
- With a tank the hold schedule of the valve is proposed as before and loses more often: weaker emitters cannot make good the held hours. In the fixture of `tests/features.py` the objective is 162.3 held against 161.8 not held. On emitters that match the rating the schedule is adopted as before, which that fixture now states.
- A large tank pays where prices spread, more than before when it starts at the temperature the emitters ask for: 8.2 and 17.2 SEK a day on the typical and the extreme day of `tests/backtest.py`, and nothing at a flat price (2.2, 5.0 and 1.3 from 25 °C before). From 25 °C it now loses 5.8 and 15.8: the emitters need about 40 °C, so the first hours are a warm-up at any price. The backtest's tanks start at 40 °C for that reason.
- The written ceiling can now lie under what the rating's curve asks. `tests/features_model.py` states it. In the six such cells of the design review's grid the pump gives out first.
- A combi store whose small slab is fed around the valve: the plan now keeps the store hotter for the radiators, and that slab's room takes the same water. Each plan run on each real house, coldest large room and hottest small room over a day at -10 °C:

  | real emitters | plan before | plan now |
  |---|---|---|
  | as the rating | 19.5 and 21.2 °C | 21.1 and 22.2 °C |
  | as the first figure | 18.1 and 24.4 °C | 19.5 and 25.7 °C |
- Hand-computed valve checks in `tests/features.py` compute with the rating. They now name it (`emitters_rated`), and no expected number in them changed but four digests of the savings' reference.
- The thermostat the savings are compared with runs on the same emitters, so `REFERENCE_BASIS` goes from 7 to 8. As at each such step, a month that opened under the old basis keeps its two columns and states no saving, in every house.
- `emitter_evidence_p1.py`, `r12_emitter_rows.py` and `r12_emitter_coverage.py` under `dev/audit/harnesses/` drive the retired position between the two figures. They run on older trees only, and are left as evidence of their rounds.
- The check that the settlement credits no fixed tank charge more than it cost stands as on main. It failed on the design's prototype (0.080 on 4.114 paid, at 7 °C) because the prototype took the coarser steps; with the step count above the worst is -0.2466.

## Carries answered

- RCA-R13-1, a stored figure with 0 samples: the hot-water rate and the house heat-loss scale both give way, by R13-SEAM-LEARN-EVIDENCE's `taught`; the emitter record does here.
- The valve's false shift: fixed here. Water under the curve lowers the shift only where the loop is seen to run, never in a cycle with a defrost, and ends a shift upwards only where the tank is warmer than that water.
- A slab fed around the valve: confirmed for the savings' thermostat. On `valve_upper_direct_slab` it holds the house's mean at 21 °C with the floors at 20.6 and 23.6 °C, where the rating gave 21.2 and 21.0, and its day costs 172.5 for 127.8. If the emitters match the rating, that saving reads too high until they are measured. Carry: R13-NZONE-ROOM-LAW
- A changed answer on the loop voids nothing that was learned while the reading fed the other slab; the next dark hours correct it. Carry: R13-SEAM-LEARN-EVIDENCE
- A tank limit under the new curve: with 38 °C as the limit, a house whose emitters match the rating stays between 19.8 and 20.7 °C, at 35 a day where the rating's plan paid 24 (`CAP=38`). Carry: dismissed: no room falls cold
- The question about the loop shows once the sensor is stored, as every field that depends on another. Carry: dismissed: the form's common rule

## Head

`cfba701a852f7885f54ee2f053daa8bca3ed265f` (parent `ac48ebb63f27a3b4b29eafe1f5cad791f16b171c`; `README.md:1033` drops the radiator exemption sentence after `e803a8d39c4501b571c394154faa886718d260a3`)

## Mutation proof

Each new guard, bound, clamp and return was broken on its own. Every one turns a check of `tests/guard_pins.py` red (`_emitter_known_pins`), and the ledger rows are in `tests/mutation_ledger/killed_by/`. Examples:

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

- `tests/doc_claims.py`: `env -u PYTHONDONTWRITEBYTECODE PYTHONPATH=tests:tests/hastub:custom_components python3 tests/doc_claims.py` (`ALL 493 checks PASSED`, `rc 0` at `cfba701a852f7885f54ee2f053daa8bca3ed265f`)
- `tests/entities.py`: `env -u PYTHONDONTWRITEBYTECODE PYTHONPATH=tests:tests/hastub:custom_components python3 tests/entities.py` (`6 of 3535 ENTITY CHECKS FAILED`, `rc 1` at `cfba701a852f7885f54ee2f053daa8bca3ed265f`)
- golden plans, structure, architecture score, changed-scope mutants: measured at prior head `e803a8d39c4501b571c394154faa886718d260a3`; not re-run after deleting the one sentence in `README.md:1033`

## Red checks

Red history was not read here: this environment's body lint has no access to it. What is red in the box, each run on this tree and on its base, `handoff-wip/r13-learn-evidence-wip` at 6073032f7b; all but the last two are the base's own:

- `tests/entities.py` at `cfba701a852f7885f54ee2f053daa8bca3ed265f`: `rc 1`, `6 of 3535 ENTITY CHECKS FAILED` (`tests/features.py` at 105364 lines over `105351` in 4 freeze/null-control checks, `policy_lint.mjs` template arm `rc=1` on live tree, and `release.yml` ZIP build check `the build step fails`; all pre-existing on `ac48ebb63f27a3b4b29eafe1f5cad791f16b171c`).
- `mutation`: 112 unpinned sites against main, none of them added here (`--base` at 6073032f7b adds 0). R13-SEAM-LEARN-EVIDENCE pins them.
- `tests/class_ratchet.py`, P7 at 32 of 31; `tests/typing_ruler.py`, one `no-any-return` in `fabric_learning.py`; the comment ratchet in `tests/doc_claims.py` on `draw_range.py` and `drift.py`; the harness contract on `r13_learn_evidence.py`; `archscore.shared_inplace_writes` at 7 of 3.
- `tests/cycle_lane.py`, loop calls: over the limit on the base in five of 30 rows (13013 of 12932 in the first) and 1.8 % higher here. Cheaper detector: none, the lane is the one that counts them.
- `check scopes`: D5 s10 and D6 s6 are over 4500 units on the base (4525, 4507) and higher here (4551, 4530). D6 s8 stood at 4500 and holds 4507 with the new form field. No scope was edited; `dev/audit/config/scopes.json` needs a new split. Cheaper detector: `tools/pr/prepr.sh` step 3f10, which found it.

## Unpinned sites

None added by this change: `python3 tests/mutation_table.py --scope changed --base 6073032f7b --max 0`. The 112 against main are R13-SEAM-LEARN-EVIDENCE's and leave with its merge.

## Forward-carry

- Straight-line zone groups: behind a valve the groups take the weaker figure on a straight line, while a house's emitters bend with the water. Carry: R13-NZONE-ROOM-LAW
- The supply temperature used where no meter reads it stays on the rating's curve, in front of the COP learner. Carry: R13-COP-LEARNER
- Without a tank probe the loss is learned on the believed emitters; see "What stays open". Carry: R13-NZONE-ROOM-LAW
- The comparison of a floor pair with its two zone groups now holds on the rating's straight lines alone: behind a valve their reference temperatures differ by up to 0.9 K and their daily energy by 6 %, the groups having no bend. Carry: R13-NZONE-ROOM-LAW
- Roster edge `after: R13-SEAM-LEARN-EVIDENCE` is missing for this group. Carry: R13-SEAM-LEARN-EVIDENCE
- D5 s10, D6 s6 and D6 s8 are over the cap of text units. Carry: R13-SEAM-LEARN-EVIDENCE
- The loss read from the tank is as good as the pump's heat: where neither a heat meter nor a learned COP stands behind it, an error of the COP goes into the loss, as it does in a house without a valve. Carry: R13-COP-LEARNER
- If R13-SEAM-LEARN-EVIDENCE moves `taught`, `adopt_house`, the defrost window or `zone_learning.replay_params`, `emitter_learning.py`'s load, `thermal_learning.observe_valve_shift` and `_apply_replay_open` follow. Carry: R13-SEAM-LEARN-EVIDENCE
- Without a pump entity warm noise at the probe still lifts the valve shift, until cold water ends it. Carry: dismissed: bounded by the next cold reading

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
