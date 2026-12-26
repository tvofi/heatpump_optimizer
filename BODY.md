A started anti-legionella cycle now runs until it is confirmed, and a missing tank reading no longer counts as a hot tank. Owner item R12-OWNER-DISINFECTION-CYCLE, with part 2 (the missing reading) and the slab piping added by the orchestrator's notes of 25 December. One head holds all of it; the earlier handoffs a2db412a and ab74c976 had the faults named below. It is joined with the v11.1.1 head 95d258172f; the round-4 note below says what changed since 3a502952.

**Round 5.** On 2a6d5846, after the review's block. Three changes. The sections below describe the head of round 4; where they differ from this one, this one holds.

1. **A plan made before the last credit opens no cycle.** The credit can land in a step the plan leaves idle; the same plan's next disinfection step then opened a new cycle, held up to 12 h and closed with a false "could not be confirmed". The guard now opens only when the last credit is no later than the start of the grid of the plan in force (the action the coordinator hands the guard carries `plan_start`; `grid_start`, `predates`). Without it the cycle reopens: `dev/audit/harnesses/disinfection_reopen.py` at 45 min reads `boost True holding True` on 2a6d5846 and `boost False holding False` here.
2. **A hold ends on every store once the tank has stopped climbing**, not only where a slab takes the store's water unvalved. It stays due, is not credited, is tried again in about a day, and its notice names the hours it ran (not the 12 h bound). The "stopped" notice no longer says the heat pump ended the charge; in six languages it says the optimizer ended the cycle. `docs/how-it-works.md` says the same. The time is the existing `STALL_MINUTES` = 60: a climb is more than 1 K (one step of a sensor showing whole degrees) above the lowest reading; slower than that the 12 h bound adds under 12 degrees, and a defrost or draw that a climbing store recovers from within the hour does not end it (checked: pauses of 15, 45 and 55 min with an 8 K draw hold, 70 min ends).
3. **Tests only:** the reviewer's harness is folded into `dev/audit/harnesses/disinfection_guarded.py`, `disinfection_solve.py`, `disinfection_reopen.py` and `disinfection_guarded_houses.json` (under `dev/audit/`, INERT). One change from the source: the guard reads the store before the quarter's plan, as the coordinator does.

Rules and constants this round adds: the plan-age rule of point 1 (without it, the reopened cycle above); no constant, threshold or setting; point 2 removes a condition (without it, a pump that cannot reach the temperature is held 12 h and completes nothing).

**Part not done.** The orchestrator's fourth item (row 53, overdue cycle placed at step 3 instead of step 0, 3.34 K*h of tap heat) is a change to the planner's placement and is handed on for a round 6. Nothing here touches the planner.

**Lives with the guard in the loop** (`disinfection_guarded.py`; before = point 2 absent, after = this head). Rows not listed are identical.

| row, due, cycle | held h before / after | water short K*h | kWh | bill |
|---|---|---|---|---|
| 413, due 28 h | 36 / 32.5 | 22.71 / 23.81 | 210.3 / 197.8 | 195.19 / 187.09 |
| 301 and 53, due 8 h | 36 / 15.25 | 89.8 / 90.36 | 222.3 / 206.1 | 363.59 / 332.16 |

The cold house (credited after 7.5 h and 6.75 h), 413 and 165 due in 8 h (5.0 h), 853 and the three lives without a cycle are identical. 413 due 28 h misses 1.1 K*h more and 301/53 0.56 K*h more; neither completes a cycle before or after. 413 due 28 h is still held 32.5 h over two tries (a store that keeps climbing runs to its bound), and still costs more than main's 122 kWh; carried to round 6 with row 53. The D12 matrix was re-run at this head (`dev/audit/harnesses/disinfection_cycle.py --hours 6`, one window for every row): each row reads as in the table below, except "pump tops out at 57 °C", never / 113 (was never / 114). The rows without a cycle keep their figures. The cost stated below for a pump that cannot reach the temperature, up to 2.8 kWh of standby heat over a 12 h hold, no longer applies to a tank that stops climbing: the hold ends after the hour.

**Merge with main.** This head is not merged with v11.2.0; `git merge-tree` against origin/main reports conflicts in `legionella.py`, `store.py`, `docs/configuration.md`, `tests/features_dhw.py` and `tests/features_inputs.py`.

**Round 5 figures.** Unpinned mutation sites: 470 at 2a6d5846 and 470 here (the sites this round added or edited are pinned by `tests/features_dhw.py`, 0 left), `tests/mutation_table.py --pin-killed --base 2a6d5846fddaf71f6361e6d1a7b8c54ed9c9e455 --scripts tests/features_dhw.py`. Architecture score against 2a6d5846: +0.0000 (`tools/audit/archscore/score.py --diff`; a separate constructor argument scored -0.17 and was not taken). `class_excess_loc` recorded 15599 -> 15597. The red history of earlier commits was not read in this box.

**Round 4.** Merged 95d258172f (clean). The joined tree failed `tests/structure.py` by one line, `inherited_excess_loc` 809 > 808: the merged budget file held 808, while this group's head and v11.1.1 each counted one line off the figure at their common base and the joined tree measured one. Paid in this group's code: `DHWTemperatureSensor.extra_state_attributes` binds `coordinator.data` once (`if data := ...`) where it read it twice. No behaviour change, no budget raised. That made `module_excess_loc` 20167 -> 20166, recorded. The line's `GUARD_OFF` pin was re-made (killed by `tests/entities.py`). Round 4 adds no rule and no constant. The figures in the sections below that round 4 does not restate (the matrix, the closed-loop tables, the write counts other than 24, the restart plan) were measured at 3a502952 on 638ef80fdb and were not re-taken: the round-4 edit touches no solver, plan input or plant model.

**The fault.** The cycle was planned at the pump's full charge rate and the duty ended when that planned time ended, whatever the tank read. A slow climb near the top, a tank that loses about 1 K an hour and a house that wants heat at the same time kept the tank a few degrees short. On a step shared with heating, the arbiter also split the pump by the plan's share. The attempt was recorded as short and tried again a day later.

**What changed, by point of the brief**

1. *Held until confirmed.* `LegionellaGuard.holding` is the one answer. It ends on the credit, on the 12 h bound or on `cycle_interrupt`: a mode other than auto or economy, a hot-water block pressed after the start, a latched fault, a pump mode without hot water, an *Off* window. If the tank has not climbed for an hour, the held duty becomes Heating + DHW, so the house gets heat beside it.
2. *Planned climb.* `tank_top.TopClimb` learns the rate over the last 10 K below the target. With nothing learned the plan uses half the full rate, at most 10 K/h. With the full rate learned the plan is byte-identical to the base.
3. *Sensor step.* The credit thresholds are unchanged. A sensor that has shown only whole degrees may cut the decimals, so with hold-verified credit the cycle is aimed 1 K higher.
4. *Restart.* The start, peak and learned rate are stored; a cycle younger than the bound resumes at once, and its 20-minute hold starts over. The held minutes are not stored: they count only between readings that follow each other, so a gap longer than five minutes, a stop or a silent sensor starts them over.
5. *Never confirmed.* `last_cycle` is now only a confirmed completion; `counted_from` is where the countdown starts. **How the two are told apart:** they cannot be from an old record, because the installation's stamp and a real completion were written alike. So no record from before this change counts as confirmed, a really confirmed one included: it reads the same after the update until the next confirmed cycle. **What the user sees after the update:** the countdown keeps its date and nothing runs earlier; the attribute `dhw_legionella_last_confirmed` is empty until the next confirmed cycle, at most one interval later; if the interval has already passed, the notice says "not confirmed yet".
6. *Notices.* The cause is named: the pump stopped, the cycle was ended early, the bound passed, or the pump's own program went off. Each proposes only what fits. A dismissed overdue notice returns after another whole interval; a restart alone does not bring it back.
7. *The pump's own program.* Once it has read on in a cycle and goes off by itself, that is told in the same notice and it is not switched on again in that cycle, also when it went off while Home Assistant was stopped: that it had read on is stored with the cycle. An unload turns our own switch off itself, so that is not read as the pump's doing. A write the pump never let read on keeps its one retry.

**Credit between two solves.** The tank is read once a minute (`watch_tank`), without a solve per reading; the credit asks for one refresh.

**Corrected after the early review of a2db412a.** (1) Six held minutes, a stop of 1, 3 or 72 hours and one hot reading credited a cycle, because up to 90 minutes of any gap counted as held. (2) In control mode the pump's own program was switched on again right after the pump had switched it off, against the notice's own words. Both have checks that fail on a2db412a.

**Corrected after the review of ab74c976.**

- *A store that climbs is not stalled.* The stall was the time since the last new peak, so a store climbing back after a draw was given up. Now there is one rule for all of it: the tank has climbed when it reads more than one degree above its lowest reading since the last climb, and a cycle without a climb for an hour is stalled. In the closed loop a 9 K draw on 300 L is credited after 238 minutes here and given up at a peak of 52.8 °C on ab74c976. The checks drive draws of 6, 8, 9 and 10 K and a three-hour stop during the climb; the slab rows of both fail on ab74c976.
- *The reason is given only when a reading shows it.* "Out of reach with this piping" and "stopped warming" need an hour of readings without a climb. A store still climbing at the 12 h bound gets the bound's text and its retry a day later. When the last hour has no reading, no cause is claimed; the overdue notice stands.
- *Disk writes.* A tank another source keeps at 65 °C all day writes the record 24 times a day here, 499 times on ab74c976 and 24 on main. A tank toggling between 60 and 58 °C writes 0 times here, 720 on ab74c976. The 24 are the hourly confirmations; `tests/features_dhw.py` prints both numbers.
- *A program that ended while Home Assistant was stopped* is not started again, see point 7.

**A slab fed straight from a combi store** (`ThermalParameters.combi_slab_unvalved`: a combi store with the layout `valve_upper_direct_slab`, whatever its kind or limit). The slab takes the heat about as fast as the pump adds it, so the store tops out below the temperature. A cycle there is credited by a reading only, as everywhere. It ends once the store has not climbed for an hour, and its notice has its own text, which exists once: the temperature is out of reach with this piping, why, that nothing the program controls sits on that circuit, and what helps (the pump's own program, or closing the floor circuit by hand while a cycle runs). *Proposed spacing:* the next try comes one whole interval later, not a day. Closed loop over 32 h with a slab that draws all the time:

| house | confirmed | tries, day retry and 12 h bound | tries here | heat of the held hours | here |
|---|---|---|---|---|---|
| coil store, limit 50 | never | 2 | 1 | 132.0 kWh | 15.2 kWh |
| coil store, limit 52 | never | 2 | 1 | 132.0 kWh | 15.2 kWh |
| tank-in-tank store, limit 55 | never | 2 | 1 | 132.0 kWh | 15.2 kWh |
| null: same piping, small draw | after 84 min, both | 1 | 1 | 8.1 kWh | 8.1 kWh |

The same loop with one draw at minute 60, against ab74c976:

| house | confirmed there | here | heat there | here |
|---|---|---|---|---|
| slab 0.15 kW/K, 5 K draw | 209 min | 209 min | 20.9 kWh | 20.9 kWh |
| slab 0.15 kW/K, 9 K draw | never | 238 min | 11.9 kWh | 23.8 kWh |
| slab 0.3 kW/K, cannot reach, 9 K draw | never | never | 11.7 kWh | 27.5 kWh |

A store that creeps up by less than a degree an hour now counts as stalled, so the rows that cannot reach the temperature end after 2.5 h instead of 8 h, with their one try. A store that falls and rises again by more than a degree, again and again, reads as climbing: that cycle ends at its 12 h bound, says so, and is tried again a day later.

**Rules and constants this round adds, and why.**

| rule | reason | without it |
|---|---|---|
| a climb is more than 1 degree above the lowest reading (`CLIMB_K`) | one step of a sensor that shows whole degrees is no climb; slower than this, the 12 h bound adds less than 12 degrees | a flickering sensor never stalls, or a draw reads as a stall |
| a silence longer than the hour starts the count over | a stall is an hour of readings | the first reading after a silent sensor ends a cycle nobody watched |
| the program switch having read on is stored with the cycle | it is what tells "ended by itself" from "never came on" | it is started again after a stop |

They replace the new-peak rule (`STALL_RISE_K`) and the held minutes in the record, with their two store keys. The architecture score is +0.0006 against main and was neutral on ab74c976.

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
| pump tops out at 57 °C | never / 61 | never / 114 |
| null: full rate, mild | 140 / 26 | 42 / 42 |
| null: cycle not due | same plan | same plan |
| null: no hot water | same plan | same plan |

The 1.4 h goal is met in every row but the very slow top. There the pump heats without a pause for the whole 108 minutes: 10 K at 8 K/h less the loss, plus the 20-minute hold.

**What a longer cycle costs.** The heat put into the tank is what 45 to 60 °C needs either way. Holding adds the standby loss: 0.23 kWh of heat per held hour in these rows (200 L, 1 K/h). On a pump that cannot reach the temperature that is up to 2.8 kWh of heat a day over the 12 h bound, and the room minimum in that row went from 20.43 to 19.99 °C over 6 h, inside the cycle. In the confirmed rows the room minimum moved from 20.37 to 20.01 °C (6 h), also inside the cycle.

**After a restart without a reading,** planned hot water in the first 3 h goes from 0.30 to 1.78 kWh (a 40 °C reading kept from an hour before) or 1.33 kWh (nothing stored). With the reading present it is 1.76 kWh on both trees.

**Older checks that pinned what this replaces.** Each keeps its subject; none is removed. The boost checks of `features.py`, `features_dhw.py` and `guard_pins.py` closed a cycle by letting the plan move on, and now close it at the bound, by an interrupt or without a sensor. "No tank sensor publishes the model default" and the empty-buffer check now expect an unpublished, assumed level. Planner rigs whose subject is not the climb (`manual_plan.py`, `_lg_band`, one priced plan) get a learned full rate and give the base's plans again. `cycle_lane.py`'s one-zone hot-water case gets a tank sensor at 55 °C, the level it was recorded at (2 solves, 675 yields, as on the base).

**Limits, stated.** With the disinfection cycle switched off nothing reads the tank every minute, so no hold is confirmed until it is switched on again. A hot-water slot the manual plan holds off does not stop a due or held cycle: the plan releases it, as on the base, and the README says the anti-legionella clock overrides manual slots. The slab rows' plant constants are the harness's own, not a measured house. A sensor stuck at a hot value reads as a hot tank until the input's own age limit refuses it, as before. With no tank sensor nothing can confirm a cycle, so it still ends with the plan's window. Switching the pump's supply off outside the optimizer is not read as the user's hand: the next pass writes it as before. A hot-water block pressed before a cycle is still released when a cycle falls due, the existing rule.

**For the merge with `r12-d-combi-repairs`.** `dhw_legionella_overdue` is reworded here in all six languages, and 870f57cb adds a sentence to the same text: no cycle is planned where off windows leave the pump no unbroken stretch long enough, shorten them. That planner rule is not on this base, so the sentence is not in this diff: here it would claim what the program does not do yet. The two edits touch the same line and conflict. Keep both: this wording, with that sentence after "a separate notice says what ended the last one." in `dhw_legionella_overdue`, and before "The cycle is planned and tried again" in `dhw_legionella_overdue_never`.

The four seams the round-1 verdict names against that branch, answered for whoever merges them:

1. `tank_top.reach_step_at_top` reads `off` as "the pump stands still": give it the plain Off steps, and the widened ones (`_off_for_a_cycle`) to the placement only.
2. A started cycle rules. Where no stretch fits, none is booked, so none starts; one already held goes on although nothing is booked, and an Off window ends it when it begins (`cut_off`), with the cycle still due.
3. One rate for both bounds: `tank_top.climb_rate`. The run-up's bound and the 20-minute hold are counted from the slower climb over the last 10 K, not from the full-rate ramp.
4. The sentence goes into both overdue texts, as said above.

## Head

0a477715245e54be7e549f284d8e42e5744c7806, round 5 on 2a6d5846fddaf71f6361e6d1a7b8c54ed9c9e455; merge base with `main` 95d258172f6954be06457e459bf3642b65434a26. Not merged with v11.2.0, which conflicts (see Round 5). The head's last commit adds only closure entries for the new harness files. Run at the code of this head: `tests/structure.py`, `class_ratchet`, `features*`, `doc_claims`, `manual_plan`, `cycle_lane`, `env_drift`, `entities` pass; `golden` drift, `typing_ruler`, `comment_ratchet`, `finite_boundary`, `guard_pins` pass. `stress.py` and `harness_headers.py` are left to CI.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 95d258172f6954be06457e459bf3642b65434a26...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:3953 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_dhw.py'`

`PROOF custom_components/heatpump_optimizer/coordinator.py:3953 LINE_REVERT: killed by tests/features_dhw.py, which the diff changed; green on the head and on an inert edit`

By hand, `LegionellaGuard.holding` answering `False` turned 8 of 119 checks of `tests/features_dhw.py` red on a2db412a: the closed loop with all three conditions and with each one alone, "held to the bound", "stalled duty", "a restart mid-hold resumes the boost, its peak and the held minutes", and "the minute reading follows a cycle that stopped being held and asks one refresh". The unedited copy passed all 119.

The two review faults fail first on a2db412a's production code, with this head's checks:

- `FAIL R12: a gap of five minutes between readings is held, one second more starts the hold over`
- `FAIL R12: a stop starts the hold over, and twenty more minutes confirm it`: rows for 1, 3 and 72 hours, each credited at once there and not here
- `FAIL R12: a programme seen on and then off by itself is not written on again ...`: control mode, 2 writes there and 1 here

The faults of ab74c976 fail first on that head's production code, with this head's checks:

- `FAIL R12: unvalved, a draw of 6 to 10 K during the charge is no stall ...`: the four slab rows; the four rows of another layout pass there too
- `FAIL R12: unvalved, HA stopped three hours during the charge is no stall ...`: the slab row; the other layout passes
- `FAIL R12: a programme seen on before HA stopped, and off after, ended by itself`
- `FAIL R12: a 65 °C tank writes the record at most 24 times a day`: 499

**Round 5.** Each new rule was red before its fix, with this head's checks in `tests/features_dhw.py`: without the plan-age rule, "a cycle just credited is not opened again by the plan made before the credit" fails; with the stall ending a hold only where the slab is unvalved, "on every store a cycle ends once stalled" fails.

## Null control

The base credits none of the rows with a slow top, a leaky tank and a cold house within 6 h; its three nulls are in the table above. Two nulls hold the plan still: with the full rate learned the whole plan (hot water, heating and reasons) is byte-identical to the base in four states, and an install without hot water, or with no cycle due, plans the same on both trees. Setting the climb rate to the full rate gives the base's output in every golden that moves.

## Figures

- matrix rows: `python3 dev/audit/harnesses/disinfection_cycle.py --hours 6` (combi and the 15-minute row `--hours 4`, coil `--hours 2`); the base with `--tree` on a checkout of 638ef80fdb
- identical plans with the full rate learned: `python3 dev/audit/harnesses/disinfection_cycle.py --null-plan`, the base with `--tree`
- slab house rows: `python3 dev/audit/harnesses/disinfection_cycle.py --only slab`; their "day retry and 12 h bound" columns are the same harness on a2db412a with `--tree`
- slab rows with a draw: the same command, and with `--tree` on a checkout of ab74c976
- writes a day: `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`, the two "writes per day" lines
- plan after a restart: `python3 dev/audit/harnesses/disinfection_cycle.py --restart`, the base with `--tree`
- unpinned mutation sites, round 4: 474 at 95d258172f, 470 here; `python3 tests/mutation_table.py --scope changed --base 95d258172f6954be06457e459bf3642b65434a26 --jobs 4 --max 10` passed, 0 survivors of 10 evaluated. The one site round 4 edits: `python3 tests/mutation_table.py --pin-killed --base 95d258172f6954be06457e459bf3642b65434a26 --scripts tests/entities.py` (1 pinned, 0 left)
- architecture score, round 4: dS +0.0006 against v11.1.1 (`coord_footprint` 2455 -> 2454): `python3 tools/audit/archscore/score.py --diff 95d258172f6954be06457e459bf3642b65434a26`. It was +0.0006 against 638ef80fdb at 3a502952
- structure, round 4, every row within budget: `python3 tests/structure.py`
- also green at this code in round 4: `python3 tests/comment_ratchet.py`, `tests/typing_ruler.py --mypy` (mypy 2.4.1), `python3 tests/class_ratchet.py`, `python3 tests/features_dhw.py` (148 checks, whole)
- scoped gate, run at 3a502952 and not re-run whole in round 4; every named script was green there but two: `tests/stress.py` and `tests/harness_headers.py` need the exclusive lease and are left to CI. The scope: `python3 tests/closure.py select --diff 638ef80fdb1f990188cb8d0341f410251e81b5bf --workdir <dir>`
- goldens, round 4: `GOLDEN_MODE=drift GOLDEN_REF=95d258172f6954be06457e459bf3642b65434a26 python3 tests/golden.py` (no unclaimed drift, no stale fixture, 57 scenarios) and `python3 tests/env_drift.py` (rc 0). Two are claimed for value (the due cycle starts its climb earlier), six gain one attribute.

## Red checks

none at the measured head. The red history of earlier commits was not read in this box: the body lint printed it as skipped and UNCHECKED, by the queue's rule.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
