A planned hot-water run the pump cannot start no longer takes the step from heating, and the frequency target meets the booked power between two learned points instead of overshooting it. This is part 1 of two of `R12-SEAM-actuation-feedback`; the power-feedback loop keeps its present rule here.

Closes #4404
Closes #4405
Closes #4728

Refs #4402, #4403, #4654, #4747: this part closes none of them.

**#4654 moved to part 2.** `duty_legs.leg_level` gives a step with two legs its whole draw as the heating level. Replayed on the loop's present rule over four runs in a row, compressor starts are equal and the draw is further from the booked level in 116 of 128 two-leg cell-runs. The test set for this part was no worse in either, so it waits for the new loop. Absolute error in kW against 3.15 booked, loop on, runs 1 to 4, 12 starts in every cell:

| Pump, set-point | At `ae0c5f19` | With `leg_level` |
|---|---|---|
| 4 kW, flow | 0.69, 0.28, 0.27, 0.27 | 0.21, 0.41, 0.42, 0.42 |
| 4 kW, return | 0.18, 0.22, 0.22, 0.22 | 0.49, 0.54, 0.54, 0.54 |
| 6 kW, flow | 0.65, 0.04, 0.06, 0.06 | 0.51, 1.08, 1.10, 1.10 |
| 6 kW, return | 0.73, 0.81, 0.82, 0.82 | 1.50, 1.67, 1.67, 1.67 |

The higher level writes a higher set-point, and a leg of 7 to 10 minutes ends before the loop corrects it. The minimum legs are off in this replay; at the product's 10 minutes 56 cell-runs are worse, and none in starts. The code and its replay, `r12_leg_level_loop.py`, are on `handoff-wip/r12-actuation-feedback-leg-level` at `02b542fde39514c42674dce9c282bbc57264d070`. This part reads the same as `ae0c5f19` in all 64 cells.

### What changes

- #4404: `pump_arbiter._effective` zeroes a planned hot-water run to its end unless a reading shows the pump would serve it. The arbiter's pass, the mode written ahead of a switch-on, the frequency target and its watchdog all read it.
- #4405: `FrequencyMap.recommend` interpolates between evidenced mids.
- #4728: the first five folds of a bucket and the sixth are pinned.
- Under Control the solve's charge flag is the arbiter's reading. An open run adds to it only on a running class, settled or pending, in a mode not read as without hot water, or where the tank or its start temperature is unread and the class is not stopped.
- `pump_slots.py` is new and holds what `pump_arbiter.py` knew about its entity slots: which entity, what it reads, whether that differs, which service writes it. The bodies are unchanged but for `observed`, which takes `hass` and the config. The move pays for the lines this part adds.

### Limits to know

- After a restart in the middle of a charge, with no class read yet, the charge is not recognised: 0.03 kWh of hot water against 0.37 before. With the class read it is recognised in hot-water mode, and not in the combined mode.
- `dhw_temperature` with no probe is still read by the ledger tank, the sweep's cold-tank test and the hot-water gate, unchanged.
- `early_cutoff._exempt`, `supply_hold._ends_soon` and the heating circulator read the booked plan, so a both step served as heating keeps its exemption, as today.

### Each supported setup

| Setup | Behaviour | Pinned by |
|---|---|---|
| no hot-water plan; tank probe or hysteresis unread | never dropped | `features_actuation.py`, "a planned hot-water run opens" |
| combi tank | judged on the buffer probe where the hot-water one is unread | `features_actuation.py`, combi check |
| power switch | a switched-off pump runs no charge, and the switch still goes on for a dropped step | `features_actuation.py`, tank evidence and lead checks; the `switch_both1` row below |
| duty Off or Observe, boost, disinfection, experiment | the whole draw, nothing dropped | `features_actuation.py`, served-power rows |
| frequency entity | the served power sets the target and arms the watchdog | `features_actuation.py`, frequency checks |
| **null control**: the loop, on or off | kW and starts as before in every cell | `r12_leg_level_loop.py` on the ref above |

No golden moved, so neither claim file is touched.

### Alternatives refused

- Dropping the run inside `_commanded_split`: ten readers of the elapsed interval would move by a fact about the current step.
- A raise of `module_excess_loc`: not needed, since the slots module pays.
- Moving the power switch's step tick out of `pump_arbiter.py` instead: it pays more, but takes 15 names and about 30 measured ledger rows with it.

## Head

d3cb080479f2160a16a0ce7a7cdfcaa0eff27a13

Stacked on `5c8cf2accd272e72508d3fcb26fd58bf5d6822ab` (batch D). `handoff-wip/r12-batch-d-next` has since moved to `4a41f65a32337318b8ab7f27cf2d911c9c824315`. Before the tests were ported, one solve with one zone group and one with three ran on this tree and on the base: both optimal, with equal numbers.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 5c8cf2ac...HEAD --mutant <key> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`:

```text
PROOF custom_components/heatpump_optimizer/coordinator.py:9827 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
```

`mutant_run.py --list` draws the mutants of the changed lines. They were run against the new blocks of `tests/features_actuation.py` and `tests/features_plan.py`. What survives those two blocks outside `pump_slots.py`:

- Read as equivalent: the lower bound of `run_open`'s step gap (two mutants), never 0 there, and `_Record.tank_unread`'s default (two), written before any read that uses it.
- `_Record.charge`'s deletion, `_observe`'s `faulted` default, the import line of `inputs`, and `_arbitrate`'s `note_pass` call (two): no check of these two blocks reads them. They were not run against the rest of the suite.
- `pump_arbiter._observed`'s return: killed by `tests/guard_pins.py`.

`pump_slots.py`: its ledger rows moved with the code. Of the 16 changed lines the ledger's generator mutates there, `tests/guard_pins.py` kills 7 again. The other 9 were not run again; their rows name the script that killed them, or the triage they had, before the move.

## Null control

- `m4_drop.py`, a tank under its start temperature: 1.10 kWh of hot water at both ends. A charge under way: 0.77 at both ends.
- `m4_freq.py --null`, targets on the mids: bias -0.75 % at the head.
- `r12_leg_level_loop.py`, space-only plan: every tree reads the same.

## Figures

Run from the repository root with `PYTHONPATH=tests/hastub:.`, before at `5c8cf2ac` and after at the head.

`python3 dev/audit/harnesses/m4_freq.py`: bias +6.30 % before and -0.44 % after; steps over plan 15 of 16 before and 0 of 16 after.

`python3 dev/audit/harnesses/m4_drop.py`, hot-water / space kWh:

| Cell | Before | After, class unsettled | After, class settled |
|---|---|---|---|
| tank 45, both x4, mode Heating (`left_heating`) | 0.00 / 0.21 | 0.00 / 1.60 | 0.00 / 1.60 |
| the same, mode hot water left over (`left_dhw`) | 0.00 / 0.21 | 0.00 / 1.60 | 0.00 / 1.60 |
| the same, combined mode left over (`left_both`) | 0.00 / 0.21 | 0.00 / 1.60 | 0.00 / 1.60 |
| select without Heating, space running (`heating_in_both`) | 0.00 / 0.69 | 0.00 / 2.03 | 0.00 / 2.03 |
| a charge ran, cooled to 45 (`after_charge`) | 0.57 / 0.18 | 0.57 / 1.89 | 0.57 / 1.89 |
| a charge cut by a heating leg (`interrupted`) | 0.50 / 0.66 | 0.50 / 1.96 | 0.50 / 1.96 |
| a charge under way, tank 45 (`underway_both`) | 0.77 / 0.16 | 0.77 / 0.16 | 0.77 / 0.16 |
| power switch, both step (`switch_both1`) | 0.00 / 0.15 | 0.00 / 0.50 | 0.00 / 0.50 |
| restart in mid-charge, hot-water mode (`restart_dhw`) | 0.37 / 0.15 | 0.03 / 0.50 | 0.37 / 0.15 |
| restart in mid-charge, combined mode (`restart_both`) | 0.37 / 0.15 | 0.03 / 0.50 | 0.03 / 0.50 |
| no tank probe, tank 36 (`no_probe`) | 1.10 / 0.00 | 1.10 / 0.00 | 1.10 / 0.00 |
| **null**: tank 36 (`null_cold`) | 1.10 / 0.21 | 1.10 / 0.21 | 1.10 / 0.21 |

`m4_effect.py` lands because `m4_drop.py` drives its pump.

Every script of the scope but `tests/stress.py`, which is left to CI, ran with `PYTHONPATH=tests/hastub`; all green but those under `## Red checks`. `features_actuation.py`, `features_plan.py`, `features.py`, `features_model.py` and `golden.py` (`GOLDEN_MODE=drift GOLDEN_REF=5c8cf2ac`) ran before the last four commits, which hold test, text and harness edits and no production line. `features_surface.py` (1122 of 1122) ran after the fixture repair.

## Unpinned sites

`mutation-autofix` pins each once the pull request is open. These are the sites this diff adds over `5c8cf2ac`; the others `ci_predict.py` names against `main` come with the base.

- `custom_components/heatpump_optimizer/coordinator.py:9785 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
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
- `custom_components/heatpump_optimizer/duty_switch.py:854 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:863 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:863 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:865 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:870 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:880 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:880 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:882 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:883 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:885 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:885 CMP_BOUND*2`: the upper bound is killed by hand; the lower one is equivalent, because the line is reached only for another step, so the difference is never 0; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:887 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:892 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:904 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:905 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:923 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:924 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:924 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:930 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:930 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:277 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:280 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1130 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1135 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1468 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1923 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1923 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1925 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1926 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1930 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1938 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`

## Architecture score

`python3 tools/audit/archscore/score.py --diff 5c8cf2ac` reads dS -0.0041: coord_footprint 2445 to 2452, nothing else. The 7 statements are the run's judgement in `pump_arbiter._arbitrate` and `_lead_mode`, the record drop in `apply`, and `served_kw`. `tests/structure.py`: no row rises; module_excess_loc 20244 to 20227, seam_cut_total 404 to 403.

## Red checks

- `tests / entities`: 8 of 3336 fail, the same 8 at the merge base. The module map lacks the base's `zone_learning.py`; `_load_scalar_learners` is unlisted in the learner census (three checks); two spans of other groups sit outside their home (three checks); the unpinned total is over its cap, 1129 at the merge base and 1176 here. Each belongs to the base but for this diff's 47 sites.
- `tests / harness_headers`: 4 of 119 fail, all from that same missing map line. `dev/audit/rounds/round4/D6/claims.py` prints the same counts at the merge base: 122 true, 1 false, 1 missing.
- The scope check, "D5 s2 holds 4682 units (max 4500)": the base holds 4616, with the lines of `69b4891c` already in it. This diff adds 66 units and makes no scope edit. `python3 tools/audit/check_scopes.py --repo . --ref HEAD` is the cheaper detector.
- `tests / features-surface`, the watchdog's stand-down notice: repaired. Its fixture stubbed `_commanded_power`, where the watchdog now reads the served power by its two duties. The script itself is the cheapest detector, about 100 seconds.
- The harness contract, `m4_drop.py` with no thread pin: repaired. `tools/pr/prepr.sh` names it.
- `tests/dst_checks.py` fails the same 8 of its checks here at the merge base and at the head.
- `arch-score / arch-score`: dS -0.0041 for this diff, explained under `## Architecture score`. `python3 tools/audit/archscore/score.py --diff 5c8cf2ac` is the cheaper detector, a few minutes.

`tests / mutation`: the sites under `## Unpinned sites` have no ledger row yet. `python3 tools/pr/ci_predict.py` names them and is the cheaper detector.

## Forward-carry

`none`

## Approval

None is claimed, and this diff touches no policy file. The `dev/governance/dimensions/D15.md` change the contract sees against `main` comes with the base, and its approval belongs to the pull request that carries it.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
