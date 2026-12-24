The arbiter delivers the level the plan books, and gives the steps of a hot-water run the pump cannot start to heating. Implements the approved design `design/r12-seam-actuation-feedback` at `f2d6455238` (verdict `design-verdict/r12-seam-actuation-feedback`) for `R12-SEAM-actuation-feedback`, with the condition the approve set (dr-12) and two corrections found while building it.

Closes #4402
Closes #4403
Closes #4404
Closes #4405
Closes #4654
Closes #4728

Refs #4747: not closed. Its four members are built here, but an install whose controlled temperature is not read has no loop and still draws 3.02 to 3.54 kW on 2.5 booked. The approved design keeps the roll-up open for those installs.

**Two owner decisions of the design are not quoted anywhere I could read, and the built default is the design's:** no loop where the controlled temperature is not read, and one repeated extra start in 1 of 12 warm-return cells. The verdict asked for both rulings before a fixer was dispatched. Pending owner confirmation.

### What changes

- #4402, #4403: while the pump draws, the target is the temperature its controller holds, plus 2 K per kW under the booked level, plus a learned trim within 1.5 K. That temperature is the supply on a flow target and the pump return on a return target, and no other sensor. The stop bound is learned from the last running pass.
- Before the compressor draws, the target is the modulation floor's for 5 minutes, then the open-loop one. The same start target is held for 5 minutes after a hot-water leg on a flow target.
- #4404: `pump_arbiter._effective` zeroes a planned hot-water run to its end unless a reading shows the pump would serve it. The arbiter's pass, the mode written ahead of a switch-on, the frequency target and its watchdog all read it.
- #4405: `FrequencyMap.recommend` interpolates between evidenced mids.
- #4654: `duty_legs.leg_level` gives the whole draw only on a step with two legs under the install's own leg rule (dr-6).
- #4728: the first five folds of a bucket and the sixth are pinned.
- `D6-s10-01/start-hold-low-limit`: reproduced by its failing check at the merge base, and fixed. No start target is under the controller's lower limit. The option text, its six translations and `docs/configuration.md` say so. The finding itself stays with its text group.
- The arbiter's diagnostics gain `feedback_off`, the reason the loop cannot run.

### Beyond or against the spike

- **The spike let the loop write above the controller's high limit.** Its lower bound outranked the upper limits: a 24.0 limit under a 25.9 return gave 25.6. The limits and the heating ceiling now outrank it, as at the merge base.
- **The spike read the power switch by its raw state.** It now asks `supply_on`, the reading's one owner, which the `P2 owners` check in `tests/entities.py` requires.
- dr-12: under Control the solve's charge flag is the arbiter's reading. An open run adds to it only on a running class, settled or pending, in a mode not read as without hot water, or where the tank or its start temperature is unread and the class is not stopped. The planned draw alone adds nothing.
- dr-7: an open run carries to the next step only. After a gap it is judged afresh.
- A run seen ahead of the clock starts over, so the trim never learns on negative time.
- `_effective` takes the record and the boosts, not the coordinator.

### Limits to know

- The loop can only lower the open-loop target. Where that target delivers less than booked, nothing raises it (dr-8), as the design decides.
- At a 0.5 K stop hysteresis the learned trim can stop the pump once before the stop bound holds. The replays in `tests/features.py` that asked for one start now allow two.
- Still open, and stated only here and in the design note, because the round-12 roster is on no branch this tree reads: the two owner decisions above, #4747 for installs whose controlled temperature is not read, and dr-11.
- dr-11: `dhw_temperature` with no probe is still read by the ledger tank, the sweep's cold-tank test and the hot-water gate, unchanged.
- `early_cutoff._exempt`, `supply_hold._ends_soon` and the heating circulator read the booked plan, so a both step served as heating keeps its exemption, as today (dr-9).
- #4402's own command declares a flow target on a pump regulating its return. It reads 4.00 kW here against 3.81 before, because no loop runs without the supply sensor. The right declaration of that pump, `--unit return --cv return --water0 40`, reads 2.51 against 3.85.

### Each supported setup

| Setup | Behaviour | Pinned by |
|---|---|---|
| indoor set-point; no power meter; option off | no loop, as before; `feedback_off` names it | `features_actuation.py`, diagnostics checks; `features.py` I1 checks |
| flow target, supply read or not | the law, or the open-loop target | `features_actuation.py`, "the loop runs on the return" |
| return target, pump return read or only the buffer | the law, or the open-loop target | the same check |
| no hot-water plan; tank probe or hysteresis unread | never dropped | `features_actuation.py`, "a planned hot-water run opens" |
| combi tank | judged on the buffer probe where the hot-water one is unread | `features_actuation.py`, combi check |
| power switch | a switched-off pump runs no charge, and the switch still goes on for a dropped step | `features_actuation.py`, tank evidence and lead checks; the `switch_*` rows below |
| duty Off or Observe, boost, disinfection, experiment | the whole draw, nothing dropped | `features_actuation.py`, served-power rows |
| **null control**: the loop option off | mean draw 4.0 kW on both trees | `m4_effect.py --perturb nofeedback` |

No golden moved, so neither claim file is touched.

### Alternatives refused

- Reading the leg rule in `arbiter_inputs`: a snapshot would then build a store as a side effect, which the setup census in `tests/features.py` refuses.
- Dropping the run inside `_commanded_split`: ten readers of the elapsed interval would move by a fact about the current step.
- The rest are in the design note.

## Head

c2802d6e95b3ef6c262a66f0a999fa8f8a8fbcee

On `origin/main` `b669484abf32c74ee2fb01b441fda0407ac87a36`. `git merge-tree --write-tree` against `origin/main` `29be5a7849` exits 0, 2026-12-24T08:09Z, so main is not merged in. Not stacked: #4907 and #4855 edit other functions of `pump_arbiter.py`, `arbiter_record.py` and `freq_control.py`.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant <key> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`:

```text
PROOF custom_components/heatpump_optimizer/coordinator.py:10534 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:10484 CMP_BOUND: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
```

Every mutant `mutant_run.py --list` draws under `custom_components/`, and every `BOOLOP` and `CLAMP_DROP` site `ci_predict.py` names, was run against the new blocks of `tests/features_actuation.py` and `tests/features_plan.py`, and the survivors against the loop block of `tests/features.py`. What survives both:

- Equivalent: the reverted return in `_feedback_bounds` (same value), `FeedbackRun.cv_c` and `_Record.tank_unread` defaults (written before any read, with the deletion of the latter's comment line), the two lower-bound mutants of `run_open`'s step gap (never 0 there), and the boosted flag in `_start_target`, which moves the ceiling and never the floor it reads.
- `pump_arbiter._arbitrate`'s `note_pass` call, whose edit only reuses a name: no check of these blocks reads it. It was not run against the rest of the suite.
- Not run: the deletion of the two multi-line statements in `coordinator.py` that call `served_kw`; the reverts of their inner lines are killed.

## Null control

- The tree at `origin/main` run with this diff's `tests/` stops `tests/features_actuation.py` at the first loop check, because `FeedbackRun` has no `cv_c` there. So the before figures come from the harnesses below, which run on both trees.
- `m4_effect.py --cell b --tank 40`: a tank under its start temperature is charged at both ends, 1 run at 1.867 kW.
- `m4_drop.py`, a cold tank with each class setting: 1.10 kWh at both ends.
- `m4_freq.py --null`, targets on the mids: bias -0.75 % at both ends.
- `m2_priced_bothstep.py`, space-only steps: shortfall 0 at both ends. The spike read -0.79 % and -1.17 % there, which is what dr-6 corrects.
- `m4_effect.py --perturb nofeedback`: 4.0 kW at both ends.

## Figures

The harnesses land under `dev/audit/harnesses/`, unchanged but for the paths in their headers. Each command is run from the repository root with `PYTHONPATH=tests/hastub:.`, before at `origin/main` `b669484abf` and after at the head.

| Command | Reading | Before | After |
|---|---|---|---|
| `m4_effect.py --cell a --unit return --cv return --water0 40` | mean kW on 2.5 booked | 3.846 | 2.507 |
| the same | steps more than 0.25 kW off | 8 | 1 |
| `m4_effect.py --cell a --cv return` (#4402's own command) | mean kW, no loop without a supply sensor | 3.81 | 4.0 |
| `m4_effect.py --cell a --ki 0.04` (#4403's own command, same declaration) | starts; learned stop gap | 5; -4.6 K | 1; None (no loop, 3.544 kW) |
| `m4_effect.py --cell b` (#4404's own command) | hot-water kW on a tank at 45 | 0 | 0: the step is dropped, not forced |
| `m4_freq.py` | bias; steps over plan | +6.30 %; 15 of 16 | -0.44 %; 0 of 16 |
| `m2_priced_bothstep.py`, flow and return, auto | shortfall of two-leg steps | 0.3992 | 0.0000 |
| the same, modulating | the same | 0.4879 | 0.0000 |
| start hold under a 27.0 lower limit (`_FbCoord(limits=(27.0, None))`) | first write, degC | 26.4 | 27.0 |

`m4_effect.py --cell b` cannot reward the fix: its metric is the forced charge the design refuses. `m4_drop.py` measures what the step does instead, hot-water / space kWh. The first three cells book 1.5 kWh of space heating and run with no loop, so the pump draws above it:

| Cell | Before | After, class unsettled | After, class settled |
|---|---|---|---|
| tank 45, both x4, mode Heating (`left_heating`) | 0.00 / 0.00 | 0.00 / 2.33 | 0.00 / 2.33 |
| the same, mode hot water left over (`left_dhw`) | 0.00 / 0.00 | 0.00 / 2.33 | 0.00 / 2.33 |
| the same, combined mode left over (`left_both`) | 0.00 / 0.00 | 0.00 / 2.33 | 0.00 / 2.33 |
| select without Heating, space running (`heating_in_both`) | 0.00 / 0.50 | 0.00 / 2.82 | 0.00 / 2.82 |
| a charge ran, cooled to 45 (`after_charge`) | 0.57 / 0.18 | 0.57 / 2.56 | 0.57 / 2.56 |
| a charge cut by a heating leg (`interrupted`) | 0.50 / 0.51 | 0.50 / 2.87 | 0.50 / 2.87 |
| a charge under way, tank 45 (`underway_both`) | 0.77 / 0.00 | 0.77 / 0.00 | 0.77 / 0.00 |
| restart in mid-charge, hot-water mode (`restart_dhw`) | 0.37 / 0.15 | 0.03 / 0.52 | 0.37 / 0.29 |
| restart in mid-charge, combined mode (`restart_both`) | 0.37 / 0.15 | 0.03 / 0.52 | 0.03 / 0.52 |
| no tank probe, tank 36 (`no_probe`) | 1.10 / 0.00 | 1.10 / 0.00 | 1.10 / 0.00 |
| **null**: tank 36 (`null_cold`) | 1.10 / 0.00 | 1.10 / 0.00 | 1.10 / 0.00 |

`m4_arms.py --law today`, 12 cells an arm, booked 2.5 kW: mean range, cells more than 0.25 kW off, cells over one start.

| Arm | Before | After |
|---|---|---|
| `flow` | 2.32..2.42, 0, 10 | 2.48..2.54, 0, 0 |
| `flow_off-1` | 2.32..2.42, 0, 10 | 2.42..2.46, 0, 0 |
| `flow_off+1` | 2.32..2.42, 0, 10 | 2.37..2.77, 1, 6 |
| `flow_lag` | 2.32..2.42, 0, 10 | 2.49..2.55, 0, 0 |
| `flow_noise` | 2.30..2.47, 0, 10 | 2.34..2.53, 0, 1 |
| `flow_prog3.0` | 2.41..2.53, 0, 10 | 2.42..3.11, 3, 6 |
| `flow_unread` | 2.32..2.42, 0, 10 | 3.02..3.54, 12, 4 |
| `ret_warm` | 3.36..3.89, 12, 2 | 2.37..3.26, 1, 2 |
| `ret_cold` | 3.43..3.91, 12, 1 | 2.41..3.42, 1, 6 |
| `ret_warm_off-1` | 3.24..3.60, 12, 8 | 2.41..3.25, 1, 2 |
| `ret_warm_off+1` | 4.00..4.00, 12, 0 | 2.40..3.55, 1, 6 |
| `ret_warm_prog3.0` | 3.33..3.89, 12, 2 | 2.44..3.75, 4, 6 |
| `ret_cold_prog3.0` | 3.42..3.91, 12, 1 | 2.51..3.72, 6, 6 |
| `ret_warm_buffer` | 4.00..4.00, 12, 0 | 4.00..4.00, 12, 0 |

The arms equal the design's tables. A return target takes a second start in more cells than before (6 against 1 from cold), and a flow target in fewer (0 against 10).

**The class rule.** The design's enumeration, `grep -nE "planned_draw_runs|_newest_running|running_now|charge_under_way|action.get|dhw_temperature|rec.leg|solved_"` over the files of its section 6, `freq_control.py` and `duty_ledger.py`, was re-read at the head. Its table holds with two rows changed:

| Row | Disposition |
|---|---|
| `solve_fields`, the flag of an open run | closed in this diff (dr-12): the planned draw adds to the arbiter's reading only where the tank is unread |
| the latched run read on a later step | closed in this diff (dr-7) |

`python3 tools/audit/enumerate.py d12-cells`: 242 cells. The keys this diff reads are the set-point unit, the duty mode, the loop's option, the return, supply and tank probes, the power meter, the power switch, the mode select, the frequency entity and the combi tank: each is a row of `### Each supported setup`. The other keys shape the plan, not how it is served.

Suites, at the head unless named:

- `PYTHONPATH=tests/hastub python3 tests/features.py`: 6481 of 6481 pass.
- `features_actuation.py`: 247 of 247. `features_plan.py`: 383 of 383. `features_model.py`: 419 of 419. `features_surface.py`: 870 of 870.
- `python3 tests/entities.py`: 3295 of 3295. `doc_claims.py`: 478 of 478. `guard_pins.py`: 636 of 636. `block_duty.py`: 285 of 285. `typing_ruler.py`: 12 of 12. `class_ratchet.py`: 27 classes, 0 failed.
- `GOLDEN_MODE=drift GOLDEN_REF=origin/main python3 tests/golden.py` and `tests/env_drift.py --all origin/main`, at `5b67eb9c94`: no stale fixture in 57, so nothing is claimed.
- The rest of the scope, all green, at `6f2c47b234`: `features_inputs.py`, `features_dhw.py`, `features_cycle.py`, `finite_boundary.py`, `manual_plan.py`, `debug_collect.py`, `harness_headers.py`, `config_flow_steps.py`, `deployment_shape.py`, `boost_drift_replay.py`, `boost_duration.py`, `cycle_lane.py`, `edge.py`, `md_tables.mjs`, `optimality.py`, `plan_view.py`, `card.mjs`, `card_drift.mjs`, `solar_alignment.py`, `validate.py`, `wood_advisor.py`, `arch_score_head.py`, `assistant.py`, `backtest.py`. After that commit production changed by one import and one German label.
- The harness tables were taken at `5b67eb9c94`, before those same two edits.
- `python3 dev/audit/harnesses/features_freeze.py --check`: holds. `python3 tests/structure.py`: passes.

## Unpinned sites

`mutation-autofix` pins each once the pull request is open.

- `custom_components/heatpump_optimizer/arbiter_record.py:159 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/arbiter_record.py:159 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/arbiter_record.py:161 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/arbiter_record.py:175 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/arbiter_record.py:175 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/arbiter_record.py:178 CLAMP_DROP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:10494 CMP_BOUND`: the line below, at its number once merged with `origin/main` `29be5a7849`; proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:10484 CMP_BOUND`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_start.py:80 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_start.py:80 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_start.py:84 CONST`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_start.py:91 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_start.py:93 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_start.py:93 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_start.py:93 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_start.py:95 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_start.py:95 CLAMP_DROP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_start.py:95 CMP_BOUND*2`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_start.py:95 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_start.py:100 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_start.py:101 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_legs.py:271 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:814 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:823 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:823 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:825 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:830 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:840 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:840 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:842 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:843 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:845 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:845 CMP_BOUND*2`: the upper bound is killed by hand; the lower one is equivalent, because the line is reached only for another step, so the difference is never 0; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:847 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:859 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:860 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:878 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:879 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:879 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:885 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:885 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/flow_anchor.py:98 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/flow_anchor.py:98 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:214 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:217 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:277 CONST`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:278 CONST`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:279 CONST`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:581 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:581 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:584 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:602 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:932 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:940 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:954 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:958 CMP_BOUND*2`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:958 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:961 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:961 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:962 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:963 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:966 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:967 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:979 CLAMP_DROP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:980 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:987 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:987 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:989 CLAMP_DROP*2`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:991 CLAMP_DROP*2`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:992 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1010 CLAMP_DROP*2`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1015 CLAMP_DROP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1017 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1129 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1134 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1948 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1948 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1950 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1954 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1962 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`

## Architecture score

`python3 tools/audit/archscore/score.py --diff origin/main` reads dS -0.0040: coord_footprint 2512 to 2519. The 7 statements are the pass's leg rule and run judgement in `pump_arbiter._arbitrate`, the record drop in `apply` and `served_kw`. Handing `_effective` the record and the boosts instead of the coordinator took it down from 2529. `tests/structure.py`: no row rises, seam_cut_total 412 to 411.

## Red checks

Reds of this branch's own runs before the handoff, each repaired:

- `tests / features`: seven checks, each updated in place. Two stubbed `_commanded_power` where the watchdog now reads the served power, one expected a two-leg step to heat at its space share, three drove the loop on a flow target with no supply sensor, and one lists the names the arbiter may read off `duty_switch`. Five fixtures that build the arbiter inputs by hand lacked the leg rule. `tools/audit/seat/features_block.py` on the block is the cheaper detector, it exists, and it answers in seconds.
- `tests / entities`: the power switch read outside its owner (`P2 owners`), and the freeze check on the new section's home and the manifest's line count. `python3 dev/audit/harnesses/features_freeze.py --check` is the cheaper detector for the second and exists. For the first no cheaper one exists than the script itself.
- `tests / typing`: a constant imported through a module that does not export it. `tests/typing_ruler.py` is the detector, and `prepr.sh`'s scoped mode skips it.

`tests / mutation`: the sites under `## Unpinned sites` have no ledger row yet, and `mutation-autofix` pins each once the pull request is open. `python3 tools/pr/ci_predict.py` names them in about a minute.

`tests/dst_checks.py`, which this diff's scope does not name, fails the same 8 checks here at the merge base and at the head.

`tests/stress.py`, run at `5b67eb9c94` beside other suites: 135 of 136 pass. The red one is a wall-clock check, "its report costs less than one reference solve", 79.1 ms against 56.5. Three calls of the same two functions with less load read about half a solve on both trees, 11.6 against 24 ms at the merge base and 19.6 against 38 ms at the head, and this diff does not touch `room_history.py`. The whole script was not rerun alone; it is left to CI.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
