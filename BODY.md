A started anti-legionella cycle now runs until it is confirmed, and a missing tank reading no longer counts as a hot tank. Owner item R12-OWNER-DISINFECTION-CYCLE, with part 2 added by the orchestrator's note of 25 December. It stands on batch C at 45ac0e077e and lands behind it.

**The fault.** The cycle was planned at the pump's full charge rate and the duty ended when that planned time ended, whatever the tank read. A slow climb near the top, a tank that loses about 1 K an hour and a house that wants heat at the same time kept the tank a few degrees short. On a step shared with heating, the arbiter also split the pump by the plan's share. The attempt was recorded as short and tried again a day later.

**What changed, by point of the brief**

1. *Held until confirmed.* `LegionellaGuard.holding` is the one answer. It ends on the credit, on the 12 h bound or on `cycle_interrupt`: a mode other than auto or economy, a hot-water block pressed after the start, a manual pin that takes hot water off the step, a latched fault, a pump mode without hot water, an *Off* window. If the tank has not climbed for an hour, the held duty becomes Heating + DHW, so the house gets heat beside it.
2. *Planned climb.* `tank_top.TopClimb` learns the rate over the last 10 K below the target. With nothing learned the plan uses half the full rate, at most 10 K/h. With the full rate learned the plan is byte-identical to the base.
3. *Sensor step.* The credit thresholds are unchanged. A sensor that has shown only whole degrees may cut the decimals, so with hold-verified credit the cycle is aimed 1 K higher.
4. *Restart.* The start, peak, held minutes and learned rate are stored; a cycle younger than the bound resumes.
5. *Never confirmed.* `last_cycle` is now only a confirmed completion; `counted_from` is where the countdown starts. **How the two are told apart:** they cannot be from an old record, because the installation's stamp and a real completion were written alike. So no record from before this change counts as confirmed. **What the user sees after the update:** the countdown keeps its date and nothing runs earlier; the attribute `dhw_legionella_last_confirmed` is empty until the next confirmed cycle, at most one interval later; if the interval has already passed, the notice says "not confirmed yet".
6. *Notices.* The cause is named: the pump stopped, the cycle was ended early, the bound passed, or the pump's own program went off. Each proposes only what fits. A dismissed overdue notice returns after another whole interval; a restart alone does not bring it back.
7. *The pump's own program.* Switching off by itself is told in that same notice, and it is not switched on again because of it.

**Credit between two solves.** The tank is read once a minute (`watch_tank`), without a solve per reading; the credit asks for one refresh.

**Part 2.** `tank_memory.tank_levels` owns both tank levels: reading, plan, last real reading cooled for the time passed, then an assumed level that needs heat (hot water: the minimum; buffer: its room's temperature). Kept and assumed levels are published as `None` and reach neither the credit nor a learner. The buffer follows the same rule.

**For a harness.** The hold sits in the guard and in the arbiter, not only in the plan. Ask `pump_arbiter._step_duty(coord, coord.arbiter_inputs(), now)` for the command, and call `LegionellaGuard.async_sample()` for a reading between solves.

**Combination matrix (D12).** Closed loop, solve every 28 minutes unless said, 6 h (combi and the 15-minute row 4 h, coil 2 h). Minutes from start to confirmation / hot-water minutes in the window:

| row | before | after |
|---|---|---|
| tank alone, slow top, leaky, cold house | never / 64 | 68 / 68 |
| same, credit at once | never / 64 | 46 |
| same, very slow top (8 K/h) | never / 96 | 108 |
| same, readings each minute | never / 64 | 68 / 68 |
| same, solve every 15 minutes | 105 / 59 | 68 / 68 |
| combi store | 84 | 68 |
| coil in the tank | never / 45 | 68 / 68 |
| immersion heater | 140 / 37 | 52 / 52 |
| pump's own program, control | never / 64 | 68 / 68 |
| pump tops out at 57 °C | never / 61 | never / 118 |
| null: full rate, mild | 140 / 26 | 42 / 42 |
| null: cycle not due | same plan | same plan |
| null: no hot water | same plan | same plan |

The 1.4 h goal is met in every row but the very slow top. There the pump heats without a pause for the whole 108 minutes: 10 K at 8 K/h less the loss, plus the 20-minute hold.

**What a longer cycle costs.** The heat put into the tank is what 45 to 60 °C needs either way. Holding adds the standby loss: 0.23 kWh of heat per held hour in these rows (200 L, 1 K/h). On a pump that cannot reach the temperature that is up to 2.8 kWh of heat a day over the 12 h bound, and the room minimum in that row went from 20.43 to 19.95 °C over 6 h, inside the cycle. In the confirmed rows the room minimum moved from 20.37 to 20.01 °C (6 h), also inside the cycle.

**After a restart without a reading,** planned hot water in the first 3 h goes from 0.30 to 1.78 kWh (a 40 °C reading kept from an hour before) or 1.33 kWh (nothing stored). With the reading present it is 1.76 kWh on both trees.

**Older checks that pinned what this replaces.** Each keeps its subject; none is removed. The boost checks of `features.py`, `features_dhw.py` and `guard_pins.py` closed a cycle by letting the plan move on, and now close it at the bound, by an interrupt or without a sensor. "No tank sensor publishes the model default" and the empty-buffer check now expect an unpublished, assumed level. Planner rigs whose subject is not the climb (`manual_plan.py`, `_lg_band`, one priced plan) get a learned full rate and give the base's plans again. `cycle_lane.py`'s one-zone hot-water case gets a tank sensor at 55 °C, the level it was recorded at (2 solves, 675 yields, as on the base).

**Limits, stated.** With no tank sensor nothing can confirm a cycle, so it still ends with the plan's window. Switching the pump's supply off outside the optimizer is not read as the user's hand: the next pass writes it as before. A hot-water block pressed before a cycle is still released when a cycle falls due, the existing rule.

**For the merge with `r12-d-combi-repairs`.** `dhw_legionella_overdue` is reworded here in all six languages, and 870f57cb adds a sentence to the same text: no cycle is planned where off windows leave the pump no unbroken stretch long enough, shorten them. That planner rule is not on this base, so the sentence is not in this diff: here it would claim what the program does not do yet. The two edits touch the same line and conflict. Keep both: this wording, with that sentence after "a separate notice says what ended the last one." in `dhw_legionella_overdue`, and before "The cycle is planned and tried again" in `dhw_legionella_overdue_never`.

## Head

a2db412a06f6ca7734ce9496287de4fcd8237732, base 45ac0e077e73bd0add8dd58543e7636a575f5288 (batch C).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 45ac0e077e73bd0add8dd58543e7636a575f5288...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:3953 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_dhw.py'`

`PROOF custom_components/heatpump_optimizer/coordinator.py:3953 LINE_REVERT: killed by tests/features_dhw.py, which the diff changed; green on the head and on an inert edit`

By hand, `LegionellaGuard.holding` answering `False` turns 8 of 119 checks of `tests/features_dhw.py` red: the closed loop with all three conditions and with each one alone, "held to the bound", "stalled duty", "a restart mid-hold resumes the boost, its peak and the held minutes", and "the minute reading follows a cycle that stopped being held and asks one refresh". The unedited copy passes all 119.

## Null control

The base credits none of the rows with a slow top, a leaky tank and a cold house within 6 h; its three nulls are in the table above. Two nulls hold the plan still: with the full rate learned the whole plan (hot water, heating and reasons) is byte-identical to the base in four states, and an install without hot water, or with no cycle due, plans the same on both trees. Setting the climb rate to the full rate gives the base's output in every golden that moves.

## Figures

- matrix rows: `python3 dev/audit/harnesses/disinfection_cycle.py --hours 6` (combi and the 15-minute row `--hours 4`, coil `--hours 2`); the base with `--tree` on a checkout of 45ac0e077e
- identical plans with the full rate learned: `python3 dev/audit/harnesses/disinfection_cycle.py --null-plan`, the base with `--tree`
- plan after a restart: `python3 dev/audit/harnesses/disinfection_cycle.py --restart`, the base with `--tree`
- unpinned mutation sites 495 at the base, 491 here, 0 added by this diff: `python3 tests/mutation_table.py --pin-killed --base 45ac0e077e73bd0add8dd58543e7636a575f5288 --scripts tests/features_dhw.py`
- architecture score, neutral: `python3 tools/audit/archscore/score.py --diff 45ac0e077e73bd0add8dd58543e7636a575f5288`
- four structure rows down, none up: `python3 tests/structure.py`
- scoped gate, every named script green on this code but two: `tests/stress.py` and `tests/harness_headers.py` need the exclusive lease and are left to CI. The scope: `python3 tests/closure.py select --diff 45ac0e077e73bd0add8dd58543e7636a575f5288 --workdir <dir>`
- goldens: `GOLDEN_MODE=drift GOLDEN_REF=45ac0e077e73bd0add8dd58543e7636a575f5288 python3 tests/golden.py`. Two are claimed for value (the due cycle starts its climb earlier), six gain one attribute.

## Red checks

none at the measured head. The red history of earlier commits was not read in this box: the body lint printed it as skipped and UNCHECKED, by the queue's rule.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
