The slab estimate, the fabric learners and the settled cost now read the power meter's mean over the cycle, not the one reading at its end. This is part 1b of `R12-SEAM-actuation-feedback`, stacked on `4a44a6f34277cbe03b5208247b718418bf136c6e`, batch D's checks head. It was built on `72bbd506`; batch D was merged in twice since. This round adds checks and rows and changes no production line.

**Plan deviation.** The group's plan has parts 1 and 2. Part 1b is added by the orchestrator's decision, from the first point of the design review of part 2 (`design-verdict/r12-seam-actuation-feedback-p2`).

Refs #4402, #4403, #4654, #4747: this part closes none of them.

### The fault, on the base

A real refresh every 30 minutes, a pump that draws 2.0 kW or 0.05 kW, two cycles, `72bbd506`:

| Pump | True mean, kW | Booked, kW | Slab after two cycles, °C | With a steady meter of the same energy, °C |
|---|---|---|---|---|
| rests at every read | 1.285 | 0.05 | 21.85 | 22.49 |
| runs at every read | 0.765 | 2.0 | 22.85 | 22.23 |

The heat-loss learner got no sample from either pump on the base, because the one reading missed the plan by more than its gate. Here it gets the mean.

### What changes

- `cycle_draw.py` is new and owns the mean. It hears the meter's changes from the coordinator's construction to its release. A reading counts for as long as it held.
- Three readers take it: `_space_interval` (the slab estimate, and the zone groups' slabs batch D carries through the same function), `_interval_space_power` and the settled interval in `_record_accuracy` (kWh, cost, and the sample's `actual_power_kw`, which the defrost derate's delivered ratio and the power windows read).
- A gap in the meter counts for nothing: the mean is of the time it was read.
- A cycle whose closing read fails has no measured draw, as before. The first reading after such a cycle stands for its cycle, as before.
- A change the owner did not hear leaves the closing reading for that cycle, as before. Home Assistant sends an event for every change, so this is the fallback only.
- A constant meter gives its own value bit for bit, because the mean moves towards each reading by its share of the time.

### Limits to know

- **A kWh heat counter does not keep the plan bit for bit when the meter varies.** The brief expected it to. On the base such a house has the same fault: its slab estimate takes the power meter and not the counter, and falls from 22.0 to 21.7 °C in two hours while the counter shows 2 kW of heat. Keeping its plan would keep the fault, so it takes the mean too. A house that measures its heat output in kW keeps plan and slab bit for bit.
- **A floor-return sensor keeps the slab bit for bit, and not always the plan.** Its heat-loss learner is one of the three readers, and it now takes intervals it refused before. In a two-hour run the learned scale moved from 1.00 to 1.01.
- The immersion latch still reads the meter once a cycle. An element that ran only between two reads is now in the mean, unlabelled, where before it was not seen at all. The resistive line is what the mean holds above the latch's level.
- The mean holds the pump's standby draw in its resting minutes.

### Each supported setup

Every row: a pump at rest at the read. Each has its own `matrix` check in `tests/features_inputs.py`. "Slab" says the carried slab ends where a steady meter of the same energy leaves it, within 1 % of the way from the closing reading's.

| Setup | Behaviour |
|---|---|
| one zone, no tank | mean |
| two zones | mean |
| hot water with a probe | mean |
| two zones and hot water | mean |
| a kWh heat counter | mean |
| a floor-return sensor | mean; the slab is the sensor's |
| a house meter beside the pump's | mean of the pump's own meter |
| a meter in W | mean in kW |
| no meter | no draw, no listener, as before |
| zone groups | slab: each group's carried slab follows the mean, also through an interval the learners refuse |
| radiators | mean; slab |
| a buffer tank | mean; slab |
| hot water without a probe | mean; slab |
| an element on the pump's meter, on only between two reads | mean; not seen as an element, as the limit above says |
| an element on at every read (the latch) | mean in the settled draw; the slab is as before bit for bit, because a known element's draw is no heat of the pump's |
| an element named by a backup heater's flag | mean in the settled draw; the slab as before bit for bit |
| cooling | as before bit for bit: plan and slab. The slab takes no draw, the learners are frozen and nothing is settled |
| **null control**: a constant meter | plan, slab and cost bit for bit |

`golden.py` in drift mode against the base finds no drift, so neither claim file is touched.

### Ledger and structure rows

- The killed-by row of `device_naming` in `entity.py` goes, in a commit of its own. It is batch D's: that line is no longer there, and `mutation_table.py` refuses the base on it too.
- The killed-by row of the settled cost's condition in `_record_accuracy` goes, because this branch rewrote that line.
- The merge driver's sums for `tests/structure_budgets.json` were 2 and 6 lines under what the joined tree measures. The file is recorded from batch D's, and each changed row falls.

### No setup worse

The reviewer's own plant compared the two heads for every row but cooling, at `a038757e` (`probe/pre-cycle-mean-draw-8ad7219f-local`), and found none worse. It was not run again: the production lines of this part are the same. Cooling is driven here on the real solve, and its plan is the same bit for bit.

### Alternatives refused

- Averaging in the peak guard's listener: it runs only with the capacity tariff or the fuse guard, and on the house meter where there is one.
- Deriving the mean from the energy counter: it is a second optional sensor, so a house with only a power meter would keep the fault.
- Limiting part 2's rule to houses with a heat counter or a return sensor, the review's other option: the fault is in today's code whatever part 2 does.

## Head

ea7c31a7c2b128e4dbf9ca697ad85f329abd8597

Stacked on `4a44a6f34277cbe03b5208247b718418bf136c6e`.

## Mutation proof

```text
PROOF custom_components/heatpump_optimizer/coordinator.py:1167 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
```

From `python3 tools/audit/seat/mutant_run.py --probe --diff 4a44a6f342...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:1167 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_inputs.py'`, before the last commit, which edits one stand-in in `tests/features_cycle.py`.

The reviewer's surviving mutant gives only zone-group houses the closing reading again. A second gives it only to the carry through an interval the learners refuse. In `mutant_run.py`'s spec mode, against the same script:

```text
SURVIVED NULL
KILLED zone-groups-reading
KILLED planned-carry-reading
```

`mutation_table.py --base 4a44a6f342`: 1139 unpinned sites at the base, 1150 with this diff before its pins, 1139 now. `--pin-killed` pinned all 11 sites this diff adds, with `tests/features_inputs.py` as the driver.

From the first round, `mutant_run.py --list` drew 52 mutants of the changed lines. All were killed but these:

- `coordinator.py`, `interval_paid_price(pending, parts, drawn or 1.0)`: equivalent. It differs only for a draw of 0 or none, whose cost is 0 or absent.
- `cycle_draw.py`, the default of `CycleDraw._at` deleted: equivalent. `note` reads it only once `_kw` is set, and sets both.

## Null control

- A constant meter: plan, room trajectory, slab and cost equal bit for bit to the closing reading's.
- A house that measures its heat output, varying meter: plan and slab equal bit for bit.
- A floor-return sensor, varying meter: slab equal bit for bit.
- The meter's changes unheard: every cycle reads as before. `boost_drift_replay.py` drives its meter that way and passes as on the base.
- Cooling, varying meter: plan, slab, learners and settlement equal bit for bit.
- An element the coordinator knows of, varying meter: slab equal bit for bit.
- The positive control beside them: the resting pump's plan differs from the one on the reading alone.

## Figures

`PYTHONPATH=tests/hastub python3 tests/features_inputs.py` holds every row above.

The reviewer's replay, its one-hour set, with one arm added that feeds the same minute logs to this branch's `CycleDraw`. It rests on the script published with the part 2 design verdict and on that design's harness at `759bdfd6`, neither of them in this tree, so these rows are stated without a command. Share of a run's draw the solver is told, 96 runs a row:

| Pump | One reading: least, most | Told under half | Mean: least, most | Told under half |
|---|---|---|---|---|
| 5 | 0.21, 1.29 | 4 of 96 | 1.00, 1.00 | 0 of 96 |
| 8 | 0.00, 1.42 | 8 of 96 | 1.00, 1.00 | 0 of 96 |
| 6b | 0.00, 1.35 | 5 of 96 | 1.00, 1.00 | 0 of 96 |

The review's own run printed 5, 4 and 4 for the first count; the difference is not explained here. `tests/features_inputs.py` carries 96 one-hour runs of its own as a check, with the one reading as its null control.

Every reader of the power reading, `git grep -n "_measured_power" -- custom_components`:

| Reader | Disposition |
|---|---|
| `_space_interval`, `_interval_space_power`, `_record_accuracy` | closed here |
| `_detect_immersion`, `_power_headroom`, `_baseline_house_load`, `_track_realised_peak`, the wood-heat detector, diagnostics | asks for the draw now: right as it is |
| `draw_range.fold`, `_ceiling_frozen`, the frequency map, the capacity curve, the lift coupling, the room record | asks for a running level at an instant, which a mean with rests would blur |
| `_fold_measured_cop`, and `cycle_elec_kwh` for a COP sensor beside a heat counter | one reading for a cycle, as before: outside the three readers of this part, and its effect is not measured here. Part 2 makes a pump draw hard and then rest, so its designer decides them |

Architecture score: dS -0.0070 over batch D. `coord_footprint` rises 2469 to 2481 and nothing else moves: the attach, the detach, the close and the three reads of the new owner. The arithmetic is outside the coordinator. It is measured with the scorer as it stands at `a038757e`, `python3 tools/audit/archscore/vector.py` on each tree and `score.py --delta` between them. The scorer batch D now carries did not finish; see `## Red checks`.

`python3 tests/structure.py` passes. Over batch D, `class_excess_loc` falls 15445 to 15441, `max_class_loc` 6817 to 6813 and `module_excess_loc` 19974 to 19970.

Run with `PYTHONPATH=tests/hastub` on this head or on the commit before it, which differs by one stand-in in `tests/features_cycle.py`:

- Green: `features.py`, `features_inputs.py` (336 checks), `features_model.py`, `features_actuation.py`, `features_cycle.py`, `features_surface.py`, `features_plan.py`, `features_dhw.py`, `boost_drift_replay.py`, `guard_pins.py`, `structure.py`, `typing_ruler.py`, `class_ratchet.py`, `cycle_lane.py`, `finite_boundary.py`, `config_flow_steps.py`, `deployment_shape.py`, `doc_claims.py`, `assistant.py`, `block_duty.py`, `boost_duration.py`, `debug_collect.py`, `manual_plan.py`, `plan_view.py`, `solar_alignment.py`, `wood_advisor.py`, `card.mjs`, `card_drift.mjs`, `md_tables.mjs`, and `golden.py` (`GOLDEN_MODE=drift GOLDEN_REF=4a44a6f342`, 57 scenarios, no drift).
- The freeze check of `tests/entities.py` refuses nothing: `tree_refusals` of `dev/audit/harnesses/features_freeze.py` returns an empty list.
- `python3 tools/pr/ci_predict.py --base 4a44a6f342` predicts no red.
- Red or not finished, and answered under `## Red checks`: `entities.py`, `harness_headers.py`, `arch_score_head.py`, `mutation_table.py`.
- `stress.py` is left to CI. The red history was not read in this box; the lint prints it as unchecked.

`tests/features_cycle.py` has one stand-in edited: batch D's new check of the interval's power drives a plain namespace, which the new owner cannot hold weakly, so the check now stands in for the mean as it does for its other inputs.


`boost_drift_replay.py` was red on an earlier state of this branch: it changes its meter without an event, and the mean then lagged one cycle. The fallback to the closing reading is the repair, and a check pins it.

`features.py` has one check edited at the same line count: with a frequency sensor and a meter, the running signal listens to the frequency alone. It now names the running signal's listeners, because the mean's listener on the meter stands beside them.

`dev/audit/harnesses/features_freeze.py` names `cycle_draw` in the inputs seam, beside `running_signal`.

## Unpinned sites

None: the 11 sites this diff adds are pinned under `tests/mutation_ledger/killed_by/cycle_draw.py/`.

## Raise justification

This part raises no budget over batch D. The lint compares with `main`, where batch D's head edits `tests/features_frozen_budgets.json`; that edit, its justification and its approval are batch D's to bring, and none is claimed here.

Payments tried: none by this part, which moves no row of that file.
This part alone, over batch D: dS -0.0070. The line below is the whole stacked head against `main`, as measured in the first round at `a038757e`; it was not measured again.
Architecture score: dS +5.7400 WORSENS

## Red checks

Every red below but the architecture score's own figure is on batch D's head `4a44a6f342` too.

- `tests / entities`: the unpinned total, 1139 sites against a cap of 779; the base has the same 1139. It is the only failure of 3341 checks, in a scratch copy of this head whose `hub_solve_writes` metric was stubbed, because the unstubbed script did not get past it here.
- `arch-score / arch-score` and `tests/arch_score_head.py`: the metric `hub_solve_writes` of `tools/audit/archscore/` did not finish here, on this head or on batch D's. One run was ended by the box's memory limit after 1205 s. Both heads were still inside that metric after 110 s, in a traced run of `vector.py`. It came to batch D with the merge of `main` at `88b4b39842`; whether it ends on a larger machine was not measured. The body of `handoff-body/r12-fix-archscore-recalibration` reported the same of #4862 before it landed and asked for a ruling; no repair was found on a published ref. This part's own figure is dS -0.0070, explained under `## Figures`. The cheaper detector is `vector.py` under a time limit on batch D's head.
- `tests / harness_headers`: 1 of 119. `dev/audit/rounds/round4/D10/qs_rules.py` prints `declared_mismatch=1` where its header says 0, for the rule `devices`; batch D's head prints the same. That script alone, in seconds, is the cheaper detector.
- `tests / mutation`: the same total over its cap. `python3 tests/mutation_table.py --base 4a44a6f342 --max 0` is the cheaper detector.
- `budget-raise-gate`: red from batch D's edit of `tests/features_frozen_budgets.json` until tvofi approves it at the head. `node tools/policy/policy_lint.mjs --pr-body` is the cheaper detector.

## Forward-carry

Two findings for part 2's designer, from this part's review:

- `_fold_measured_cop`, and `cycle_elec_kwh` for a COP sensor beside a heat counter, still take one reading for a cycle, in `custom_components/heatpump_optimizer/coordinator.py`. Carry: R12-SEAM-actuation-feedback
- The sensor-gap advice (`peak_miss_sek` in `custom_components/heatpump_optimizer/topology.py`) subtracts the pump's highest window, now a mean, from the house's, still a reading, so the advised saving can read higher. No plan reads it. Carry: R12-SEAM-actuation-feedback

## Approval

None is claimed. This diff over batch D raises no budget and touches no policy file.


## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
