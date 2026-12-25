The slab estimate, the fabric learners and the settled cost now read the power meter's mean over the cycle, not the one reading at its end. This is part 1b of `R12-SEAM-actuation-feedback`, stacked on `d04e95af87a3d2eb7ca056c58bd5ca99b8766216`, batch D's final head. It was built on `72bbd506` and batch D was then merged in.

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
- The zone groups' carried slabs take the mean through `_space_interval`. No check drives them on a varying meter; the one-zone slab check covers the shared line.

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

### One ledger row of the base

A commit of its own deletes the killed-by row `_multi_start_minimize GUARD_OFF 8be52d9d#2` in `optimizer.py`. It is batch D's: `ci_predict.py` names it as a pin with no site, and `body_push.sh` refuses a head that carries one.

### Alternatives refused

- Averaging in the peak guard's listener: it runs only with the capacity tariff or the fuse guard, and on the house meter where there is one.
- Deriving the mean from the energy counter: it is a second optional sensor, so a house with only a power meter would keep the fault.
- Limiting part 2's rule to houses with a heat counter or a return sensor, the review's other option: the fault is in today's code whatever part 2 does.

## Head

a038757e1c262a0cbced0b0100c359b290150371

Stacked on `d04e95af87a3d2eb7ca056c58bd5ca99b8766216`.

## Mutation proof

```text
PROOF custom_components/heatpump_optimizer/coordinator.py:1167 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
```

From `python3 tools/audit/seat/mutant_run.py --probe --diff d04e95af...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:1167 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_inputs.py'`.

The base's `coordinator.py` beside the new module fails 9 of the block's checks: both pumps' draw, cost, interval power and slab, and the gap.

`mutant_run.py --list` draws 52 mutants of the changed lines; each was run against the block in `tests/features_inputs.py`, those of the simplified step again after it changed. All are killed but these:

- `coordinator.py`, `interval_paid_price(pending, parts, drawn or 1.0)`: equivalent. It differs only for a draw of 0 or none, whose cost is 0 or absent.
- `cycle_draw.py`, the default of `CycleDraw._at` deleted: equivalent. `note` reads it only once `_kw` is set, and sets both.

The mutants ran before the merge with batch D, those of `coordinator.py` also before one guard line went back to the base's text. `cycle_draw.py` has not changed since; the revert proof above is of the merged tree.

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
| `_space_interval`, `_interval_space_power`, `_record_accuracy` | closed here |
| `_detect_immersion`, `_power_headroom`, `_baseline_house_load`, `_track_realised_peak`, the wood-heat detector, diagnostics | asks for the draw now: right as it is |
| `draw_range.fold`, `_ceiling_frozen`, the frequency map, the capacity curve, the lift coupling, the room record | asks for a running level at an instant, which a mean with rests would blur |
| `_fold_measured_cop`, and `cycle_elec_kwh` for a COP sensor beside a heat counter | one reading for a cycle, as before: outside the three readers of this part, and its effect is not measured here. Part 2 makes a pump draw hard and then rest, so its designer decides them |

`tools/audit/archscore/score.py --diff d04e95af`: dS -0.0070. `coord_footprint` 2470 to 2482 and nothing else: the attach, the detach, the close and the three reads of the new owner. The arithmetic is outside the coordinator.

`tests/structure.py`: no row rises and none is over its budget. `class_excess_loc` falls 15460 to 15454, `max_class_loc` 6823 to 6819 and `module_excess_loc` 19930 to 19920, recorded in a commit of its own. The two cost expressions in `_record_accuracy`, each now one line, pay for the wiring.

Run on the merged tree, with `PYTHONPATH=tests/hastub`; the commits after it hold the recorded budgets and one ledger row.

- Green: `features.py`, `features_inputs.py`, `features_actuation.py`, `features_model.py`, `features_surface.py`, `features_cycle.py`, `boost_drift_replay.py`, `guard_pins.py`, `class_ratchet.py`, `cycle_lane.py`, `config_flow_steps.py`, `finite_boundary.py`, `deployment_shape.py`, `doc_claims.py`, `layout.py`, `arch_score_head.py`, `plan_view.py`, `card.mjs`, `card_drift.mjs`, `assistant.py`, `boost_duration.py`, `block_duty.py`, `manual_plan.py`, `debug_collect.py`, `solar_alignment.py`, `wood_advisor.py`, and `golden.py` (`GOLDEN_MODE=drift GOLDEN_REF=d04e95af`, no drift).
- Red, and answered under `## Red checks`: `entities.py`, `features_plan.py`, `features_dhw.py`, `typing_ruler.py`, `harness_headers.py`.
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

## Raise justification

This part raises no budget: `git diff d04e95af HEAD -- tests/features_frozen_budgets.json` is empty. The lint compares with `main`, where batch D's head drops one span id, "R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on", from the frozen list, and the gate reads any edit of that list as a raise. The justification and the approval are batch D's to bring; none is claimed here.

Payments tried: none by this part, which moves no row of that file.
This part alone, over `d04e95af`: dS -0.0070. The line below is the whole stacked head against `main`, as the lint measures it.
Architecture score: dS +5.7400 WORSENS

## Red checks

But for the two marked as this diff's, every red below was seen on batch D's head `d04e95af` without this diff, or names lines of the base this diff does not touch.

- `tests / entities`: 3 of 3341 fail. A `getattr` probe of `nfev` in `optimizer.py`; the lease check, which reads the recorded seconds of the base; the unpinned total over its cap (11 of the sites are this diff's, listed above). The lease check was run alone on the base and fails there; the other two name the base's own lines.
- `tests / features-plan`: two checks of the combi exchange fail and a third stops the script, `'types.SimpleNamespace' object has no attribute 'builds'` from `_combi_flux_exchange`. The rest of that script after this point did not run. The base's head stops at the same line. At `72bbd506` with this change the whole script passed.
- `tests / features-dhw`: 1 of 81, "#4437 (combi store): away, a due legionella cycle still reaches the disinfection temperature".
- `tests / typing`: one `no-any-return` in `optimizer.py`.
- `tests / harness_headers`: 3 of 119 fail: `duty_switch_seeded_descent.py` has no thread pin, and `h9_batch_cost_loop.py` prints 0.374596 and -0.0577239 where its header says 1 and 0. The base prints the same two figures.
- `arch-score / arch-score`: dS -0.0070, explained under `## Figures`; this one is this diff's. `python3 tools/audit/archscore/score.py --diff d04e95af` is the cheaper detector.
- `budget-raise-gate`: red from batch D's edit of `tests/features_frozen_budgets.json`, described above, until tvofi approves it at the head. `node tools/policy/policy_lint.mjs --pr-body` prints it in seconds and is the cheaper detector.
- `tests / mutation`: the sites above have no ledger row yet; also this diff's. `python3 tools/pr/ci_predict.py` names them and is the cheaper detector.

## Forward-carry

`none`

## Approval

None is claimed. This diff over `d04e95af` raises no budget and touches no policy file.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
