The slab estimate, the fabric learners and the settled cost now read the power meter's mean over the cycle, not the one reading at its end. This is part 1b of `R12-SEAM-actuation-feedback`, stacked on `72bbd506fb82a6de13ddf0c3c8f19e3e35a40bc1` (batch D with the solver join).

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
- Three readers take it: `_propagated_slab`, `_interval_space_power` and the settled interval in `_record_accuracy` (kWh, cost, and the sample's `actual_power_kw`, which the defrost derate's delivered ratio and the power windows read).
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

Every row: a pump at rest at the read, and the settled draw is the cycle's mean. Pinned by the `matrix` checks of `tests/features_inputs.py`.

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
| **null control**: a constant meter | plan, slab and cost bit for bit |

`golden.py` in drift mode against the base finds no drift, so neither claim file is touched.

### Nine ledger rows of the base

A second commit deletes nine killed-by rows in `climate.py`, `entity.py`, `optimizer.py` and `switch.py` whose lines batch D no longer has. They are the base's, not this part's: `body_push.sh` refuses a head that carries them, and no line of the tree matches any of them. If batch D drops them too, the merge is clean.

### Alternatives refused

- Averaging in the peak guard's listener: it runs only with the capacity tariff or the fuse guard, and on the house meter where there is one.
- Deriving the mean from the energy counter: it is a second optional sensor, so a house with only a power meter would keep the fault.
- Limiting part 2's rule to houses with a heat counter or a return sensor, the review's other option: the fault is in today's code whatever part 2 does.

## Head

8ad7219f7772f478fc12df01bfa591d598294702

Stacked on `72bbd506fb82a6de13ddf0c3c8f19e3e35a40bc1`.

## Mutation proof

```text
PROOF custom_components/heatpump_optimizer/coordinator.py:1176 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
```

From `python3 tools/audit/seat/mutant_run.py --probe --diff 72bbd506...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:1176 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_inputs.py'`.

The base's `coordinator.py` beside the new module fails 9 of the block's checks: both pumps' draw, cost, interval power and slab, and the gap.

`mutant_run.py --list` draws 52 mutants of the changed lines; each was run against the block in `tests/features_inputs.py`, those of the simplified step again after it changed. All are killed but these:

- `coordinator.py`, `interval_paid_price(pending, parts, drawn or 1.0)`: equivalent. It differs only for a draw of 0 or none, whose cost is 0 or absent.
- `cycle_draw.py`, the default of `CycleDraw._at` deleted: equivalent. `note` reads it only once `_kw` is set, and sets both.

The mutants of `coordinator.py` ran before its last edits, which put one guard line back as the base has it and changed no value; the revert proof above and the owner's own mutants ran after.

## Null control

- A constant meter: plan, room trajectory, slab and cost equal bit for bit to the closing reading's.
- A house that measures its heat output, varying meter: plan and slab equal bit for bit.
- A floor-return sensor, varying meter: slab equal bit for bit.
- The meter's changes unheard: every cycle reads as before. `boost_drift_replay.py` drives its meter that way and passes as on the base.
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
| `_propagated_slab`, `_interval_space_power`, `_record_accuracy` | closed here |
| `_detect_immersion`, `_power_headroom`, `_baseline_house_load`, `_track_realised_peak`, the wood-heat detector, diagnostics | asks for the draw now: right as it is |
| `draw_range.fold`, `_ceiling_frozen`, the frequency map, the capacity curve, the lift coupling, the room record | asks for a running level at an instant, which a mean with rests would blur |
| `_fold_measured_cop`, and `cycle_elec_kwh` for a COP sensor beside a heat counter | one reading for a cycle, as before: outside the three readers of this part, and its effect is not measured here. Part 2 makes a pump draw hard and then rest, so its designer decides them |

`tools/audit/archscore/score.py --diff 72bbd506`: dS -0.0071. `coord_footprint` 2444 to 2456 and nothing else: the attach, the detach, the close and the three reads of the new owner. The arithmetic is outside the coordinator. Taken before the last edits, which move no more than one call.

`tests/structure.py`: no row rises over the base. `class_excess_loc` returns inside its budget (15462 at the base), `module_excess_loc` goes from 20077 to 20073 and `methods_over_150` stays 11. The last two are over their budgets at the base already. The two cost expressions in `_record_accuracy`, each now one line, pay for the wiring.

Run at the final production code, with `PYTHONPATH=tests/hastub`:

- Green: `features.py` (6489 checks), `features_inputs.py`, `features_actuation.py`, `features_plan.py`, `features_model.py`, `features_surface.py`, `features_cycle.py`, `boost_drift_replay.py`, `guard_pins.py`, `typing_ruler.py`, `class_ratchet.py`, `cycle_lane.py`, `doc_claims.py`, `layout.py`, and `golden.py` (`GOLDEN_MODE=drift GOLDEN_REF=72bbd506`, no drift). `features.py`, `features_plan.py`, `features_model.py`, `features_surface.py`, `class_ratchet.py`, `cycle_lane.py` and `doc_claims.py` ran before the guard line went back.
- Red, and answered under `## Red checks`: `entities.py`, `structure.py`, `features_dhw.py`.
- `stress.py` is left to CI. Scripts whose recorded closure holds neither changed module were not run.
- The new block adds about 35 seconds to `features_inputs.py`; four of its cases run the real solve twice.

`boost_drift_replay.py` was red on an earlier state of this branch: it changes its meter without an event, and the mean then lagged one cycle. The fallback to the closing reading is the repair, and a check pins it.

`features.py` has one check edited at the same line count: with a frequency sensor and a meter, the running signal listens to the frequency alone. It now names the running signal's listeners, because the mean's listener on the meter stands beside them.

`dev/audit/harnesses/features_freeze.py` names `cycle_draw` in the inputs seam, beside `running_signal`.

## Unpinned sites

- `custom_components/heatpump_optimizer/cycle_draw.py:57 BOOLOP`: killed by hand with `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/cycle_draw.py:57 GUARD_OFF`: killed by hand with `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/cycle_draw.py:59 CMP_BOUND`: killed by hand with `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/cycle_draw.py:59 GUARD_OFF`: killed by hand with `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/cycle_draw.py:68 BOOLOP`: killed by hand with `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/cycle_draw.py:70 BOOLOP`: killed by hand with `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/cycle_draw.py:70 CMP_BOUND`: killed by hand with `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/cycle_draw.py:79 RETURN_DEL`: killed by hand with `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/cycle_draw.py:85 RETURN_DEL`: killed by hand with `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/cycle_draw.py:91 GUARD_OFF`: killed by hand with `tests/features_inputs.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/cycle_draw.py:105 GUARD_OFF`: killed by hand with `tests/features_inputs.py`; pinned by `mutation-autofix`

## Red checks

- `tests / entities`: 5 of 3338 fail, each from the base. The unpinned total is over its cap (two checks; 11 of the sites are this diff's, listed above). `tests/features_plan.py` holds a span of `R12-SEAM-solver-tank-credit` whose home is `tests/features_model.py` (three checks; `python3 dev/audit/harnesses/features_freeze.py --check` prints the same line at the base).
- `tests / structure`: `methods_over_150` 11 over 10 and `module_excess_loc` 20073 over 20064, both over at the base, which also fails `class_excess_loc`. No budget is raised here.
- `tests / features-dhw`: 1 of 81 fails here at the base and at the head, "#4437 (combi store): away, a due legionella cycle still reaches the disinfection temperature".
- `arch-score / arch-score`: dS -0.0071, explained under `## Figures`. `python3 tools/audit/archscore/score.py --diff 72bbd506` is the cheaper detector.
- `tests / mutation`: the sites above have no ledger row yet. `python3 tools/pr/ci_predict.py` names them and is the cheaper detector.
- `tests / harness_headers`: 1 of 110 fails, from the base: `dev/audit/harnesses/duty_switch_seeded_descent.py` has no thread pin. The committed output of `dev/audit/rounds/round4/D6/claims.py` is regenerated here, because it lists the modules that import Home Assistant and there is one more.

## Forward-carry

`none`

## Approval

None is claimed. No budget is raised and no policy file is touched by this diff.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
