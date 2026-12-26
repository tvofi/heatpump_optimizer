A started anti-legionella cycle now runs until it is confirmed, where the plan itself shows that it can be, and a missing tank reading no longer counts as a hot tank. Owner item R12-OWNER-DISINFECTION-CYCLE, on batch D2.

## Re-cut

This body replaces the one for 2a6d5846. The fifth review blocked 0a477715 because combi rows 413 and 301 got less hot water than v11.1.1 at a higher bill, and because the head conflicted with v11.2.0. The group is cut again on D2, and the coordinator's ruling of 26 December binds it: no row may miss more hot water or cost more than on D2 alone.

**What it does now**

1. *The plan is D2's.* `optimizer.py` and `dhw_planner.py` are D2's files byte for byte.
2. *A hold needs a plan that shows it.* `dhw_charges.shows_a_cycle` reads the plan's own tank: within the credit's margin of the disinfection temperature, and on a store the heating draws from, for the whole 20-minute hold. Such a cycle is held until the tank reading confirms it (`LegionellaGuard.holding`).
3. *Any other cycle goes as on D2:* it ends as the plan moves on, is stamped as an attempt, is tried again a day later, and its notice says how hot the tank got.
4. *A hold ends* at the credit, at a stall, at 12 hours, or at an interrupt (mode, a hot-water block, a fault, an *Off* window, a pump mode without hot water).
5. *A stall is judged by the sensor's own step:* a degree in an hour, shown by one step more on a sensor of whole or half degrees, in the time that takes. A sensor silent that long ends the hold too. A stalled attempt is stored with the temperature it reached, and the next one waits the whole interval, after a restart too; the notice names that temperature and what to check.
6. *Restart, notices, confirmation, a missing tank reading, the pump's own program:* as in the earlier rounds.

**Joined with v11.2.0.** Both sides stored something in the same record: v11.2.0 the lost switches, this group the running cycle. `DisinfectionSwitch.load` and `dump` own the switch part; the check "a restart keeps the running cycle beside the owned and the lost switches" fails when the load drops the lost ones (10 of 173 checks red).

**One measured loss, reported and not repaired.** A pump that tops out at 57 °C while the plan believes 60, seven days, a fifth of the tank drawn morning and evening:

| house | | v11.2.0 | D2 | here | v11.2.0, disinfection off |
|---|---|---|---|---|---|
| -12 °C, the pump barely covers it | degree-hours under the minimum | 22.51 | 21.15 | 7.54 | 9.39 |
| | hot water missed, K*h | 0.57 | 0.57 | 14.0 | 20.58 |
| 0 °C, room to spare | degree-hours under the minimum | 5.74 | 8.14 | 5.29 | 4.17 |
| | hot water missed, K*h | 0.57 | 0.57 | 32.84 | 49.56 |

The coordinator's ruling wants both lines no worse than v11.2.0. The rooms pass, the hot water does not. The step that costs it: v11.2.0 tries again every day, and each failed try heats the tank. Its ordinary plan alone, with disinfection off, misses more than this head does. The rig's taps are not in the plan's draw profile, so the ordinary plan is short here and the failed tries hid it. As ruled, no limit and no special case is added.

## Every rule on top of D2, and what is wrong without it

| rule | what is wrong without it, measured |
|---|---|
| hold until confirmed | a tank with a slow top in a cold house is not credited in 4 h on D2 (peak 59.3 °C); here after 68 min |
| only where the plan shows it (`RunningCycle.shown`) | row 853, which reaches 60 °C on no tree: round 5 missed 70.81 K*h of hot water against 52.91 on D2 |
| a stalled attempt waits the interval (`attempt_stalled`) | that pump is held for an hour every day: the ruling allows one attempt, never a repeated one |
| a stall ends the hold (`STALL_MINUTES` 60, `CLIMB_K` 1) | the pump that tops out at 57 °C makes hot water for 721 min of 780 and the room falls to 13.96 °C |
| the sensor's step in the stall (`SensorStep`) | a whole-degree sensor on a tank climbing 1.1 to 1.9 K/h is given up; a wavering one is held to the 12 h bound |
| headroom of one step on a sensor of whole degrees | one that cuts the decimals reads 59 on a tank held at 59.9 and never credits |
| a plan older than the last credit opens nothing (`predates`) | `disinfection_reopen.py`: D2 opens a second cycle 15 minutes after the first was credited |
| the cycle and the program switch are stored | a restart in a cycle drops it; a program that ended by itself is started again |
| a missing reading is no hot tank (`tank_memory`) | after a restart without a reading, 0.30 kWh of hot water planned in 3 h on D2; 1.78 here, 1.76 with the reading |

Constants, each with its reason beside it: `STALL_MINUTES`, `CLIMB_K`, `STEP_READINGS`, `HOLD_GAP_MINUTES`, `SAMPLE_EVERY`; `CREDIT_HOLD_MARGIN_K` moved to `const.py`.

**Deleted, because no measured row needs it**

- `tank_top.py` (117 lines), its store key and parameter: the guessed half climb rate and the learned one. Without the guess the matrix credits the same rows after the same minutes; with it rows 301 and 53 cost 87 more.
- The case of a slab on a combi store: its predicate, cause, spacing and notice in seven files. D2's plan carries that draw, so `shows_a_cycle` answers for it.
- The hold shared with heating once stalled, `dhw_cycle_running`, `RunningCycle.flat`.
- "A held cycle is due now", in the plan or in the countdown: every matrix row, and rows 413 and 301, read the same figures without it.

## Combination matrix (D12)

`disinfection_cycle.py`, 4 h, minutes to confirmation, D2 alone against this head:

| row | D2 | here |
|---|---|---|
| tank alone, slow top, leaky, cold house | never | 68 |
| same, credit at once | never | 46 |
| same, very slow top (8 K/h) | never | 108 |
| same, readings each minute | never | 68 |
| same, solve every 15 minutes | 105 | 68 |
| pump tops out at 57 °C | never | never |
| combi store | 84 | 68, the same plan |
| wood coil in the tank | never | 68 |
| immersion heater | 140 | 52 |
| pump's own program, control | never | 68 |
| full rate, mild | 140 | 42 |
| null: cycle not due | same plan | same plan |
| null: no hot water | same plan | same plan |

`disinfection_guarded.py`, combi rows with a cycle due. `even` is the bill less the heat left in the house, priced by what the pump would pay to make it again:

| row | tree | credited, h | hot water missed, K*h | even |
|---|---|---|---|---|
| 853, 10 h | D2 | never | 27.88 | 22.39 |
| | here | never | 27.88 | 22.39 |
| 413, 12 h | D2 | 1.25 | 0.0 | 20.37 |
| | here | 1.25 | 0.0 | 20.57 |
| 301, 16 h | D2 | 14.25 | 31.52 | 92.91 |
| | here | 14.25 | 31.52 | 93.23 |

The harness gives a held cycle the pump's whole hot-water power, so 0.2 and 0.3 are the upper end of what the verified hold costs. The 48 h and 60 h lives on v11.2.0, D2 and round 5 are on `probe/r12-disinfection-r6-rows`. The long lives were not run again at this head: the coordinator asked for none before D2's next head. Rows 165 and 53 at this head: not run.

## Head

2c4d51f60e0283d16a77a14e8c31b80d39da5e40, on D2's head ca2af75a9dacc7068d1746f81383be35eba31db9, v11.2.0 fa4cebecc866c65898c444af7b823637e8886d04 and `main` 959b258ff49d51b2a8e3d45f9c74910b8077b85f. `main` conflicted with D2 itself in `tests/features_cycle.py` and `tests/features_frozen_budgets.json`; both sections are kept here. The coordinator has said that D2's head changes: this group then merges the new one. Stamped 2026-12-26 08:26 UTC.

The matrix, the combi rows and the goldens were taken again at b79f346b4b5e21ae983cce435c80ef2dc03dede3, which holds the head's production code; the wood coil row, the restart, the reopening and the 13 h rows at 24a4ee00164a54f394c85775ec9e2f30f91d1a51, before the stall memory and the merge with `main`. The placement of a cycle is D2's `_dhw_legionella_due` alone: this group has no placement function, and covers neither of the two rows D2 places too early.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff ca2af75a9dacc7068d1746f81383be35eba31db9...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:3886 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_dhw.py'`

`PROOF custom_components/heatpump_optimizer/coordinator.py:3886 LINE_REVERT: killed by tests/features_dhw.py, which the diff changed; green on the head and on an inert edit`

By hand: a load of the stored record that drops the lost switches turns 10 of 173 checks of `tests/features_dhw.py` red. `RunningCycle.given_up` answering `False` is measured in the table of rules (721 min).

## Unpinned sites

None of this group's: `python3 tests/mutation_table.py --pin-killed --base ca2af75a9dacc7068d1746f81383be35eba31db9 --scripts tests/guard_pins.py,tests/features_dhw.py` ends "0 left unpinned". The sites the predictor still counts against `main` are D2's.

## Null control

- With no cycle due, and in an install without hot water, the plans are D2's (matrix). In four states with a cycle due the plan digests are D2's too: `--null-plan`.
- `GOLDEN_MODE=drift` against ca2af75a: no unclaimed drift, no stale fixture, 57 scenarios. The two solver claims of the earlier rounds are gone; the six captures that gain `dhw_legionella_last_confirmed` keep theirs.
- Row 853 reads the same as D2 in every figure.
- Noise of the guarded rows: on v11.2.0, row 853 with its prices moved by a millionth misses 56.98 K*h instead of 52.83, and `even` moves by 20. A single 48 h life of that row settles nothing smaller.

## Figures

- matrix: `python3 dev/audit/harnesses/disinfection_cycle.py --hours 4`, D2 with `--tree` on a checkout of ca2af75a
- the pump that tops out: the same with `--hours 13 --only "tops out"`; without the stall rule on a copy whose `RunningCycle.given_up` answers `False`
- combi rows: `python3 dev/audit/harnesses/disinfection_guarded.py --jobs 1 --lives "8 on 10 853;4 on 12 413;8 on 16 301"`, D2 with `--tree`; the noise with `--seed 1`
- plan digests: `python3 dev/audit/harnesses/disinfection_cycle.py --null-plan`; restart: `--restart`; reopening: `python3 dev/audit/harnesses/disinfection_reopen.py`
- the week: `--hours 168 --only "week"`, with `--tree` for v11.2.0 and D2
- a held cycle need not read as due: the matrix and rows 413 and 301 on a copy without that rule gave the same figures
- goldens: `GOLDEN_MODE=drift GOLDEN_REF=ca2af75a9dacc7068d1746f81383be35eba31db9 python3 tests/golden.py`
- structure: no row above D2's or `main`'s, four below D2's: `python3 tests/structure.py`
- architecture score: NOT MEASURED. `python3 tools/audit/archscore/score.py --diff ca2af75a9dacc7068d1746f81383be35eba31db9` was stopped after 641 s at 9.4 GB of the box's 15; on `main` the same measure takes 15 s and 400 MB, and D2 alone shows the growth too
- green: `tests/features_dhw.py`, `guard_pins.py`, `features_{actuation,surface,inputs,model,cycle}.py`, `doc_claims.py`, `class_ratchet.py`, `typing_ruler.py`, `finite_boundary.py`, `manual_plan.py`, `config_flow_steps.py`, `cycle_lane.py`, `edge.py`, `boost_drift_replay.py`, `backtest.py`, `assistant.py`, `validate.py`, `comment_ratchet.py`; the `features_{actuation,surface,model}.py`, flow, lane, `edge`, `boost_drift_replay`, `backtest`, `assistant` and `validate` runs were before the last simplifications of the guard
- `tests/dst_checks.py`, outside the gate: 8 of 162 red in this box, the same 8 on v11.2.0
- green on 24a4ee00 as well: `harness_headers.py`, `optimality.py`, `typing_ruler.py`; `env_drift.py` rc 0
- not run here: `stress.py`; `features_plan.py` had not finished when this was written

## Red checks

`tests/entities.py` is red at this head, by four lines that D2 alone shows too: the unpinned mutation sites (1002 on D2 alone, cap 779) and the confounded-learner census with its two controls (stale entries for `optimizer.py`). Two reds of this group's own were repaired (the registry of logged warnings, the home of the check section). Its architecture-score checks did not run, for the reason above. The red history was not read in this box: the body lint prints it as skipped and UNCHECKED.

The CI predictor names one more red: `published_plan.py`, a new import of D2's `optimizer.py`, is missing from the recorded closures of `backtest.py`, `edge.py`, `optimality.py`, `stress.py` and `validate.py`. Recording that many is the orchestrator's by the predictor's own rule, and it is asked for.

The scope check refuses D5 s2 at 4558 units, cap 4500: 86 of the 89 units over `main` are D2's comments in `tests/features_plan.py` and `features_model.py`. The lines of 69b4891c are already on `main` and later cuts replaced them, so taking them would revert `main`; `scopes.json` is untouched. D2's next head has to answer it.

## Forward-carry

- The architecture score does not finish on D2's tree in 15 GB, so its gate cannot either. Carry: dismissed: the coordinator is told in this seat's PROGRESS line and D2's head changes tonight

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
