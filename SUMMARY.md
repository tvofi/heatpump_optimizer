# Judge, round 12: the late D5 and D6 findings, share a

11 findings: 5 verified, 1 weakened, 5 duplicates, 0 refuted, 0 void, 0 unreproduced. Every claimed number reproduced, and every harness moved under its own perturbation.

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`, main `a1bc021e1dd467b44cd1fdb4150aa2453d9b6c40`.

## Survivors: the six register rows

| id | ruling | severity | class | my number and its perturbation | goes to |
|---|---|---|---|---|---|
| D6-s6-03 | verified | medium | N-uncleared-issue | 14 of 15 cells keep their notice after a reload or an option change with the cause gone (groups price1 and dhw1); over all twelve groups at main 35 cells, in 9 notice kinds. --clear, the healthy path clears without asking the instance's memory: 14 -> 0 | Carry: R12-SEAM-services-repairs-F |
| D6-s6-07 | verified | medium | P2 | dialog says 60, writes 55 and clears: 5 degC short at an entity maximum of 55; 7 at 53; 1 at 59. entity maximum 60 or 70 instead of 55: 5 -> 0 | Carry: R12-SEAM-services-repairs-F |
| D6-s11-06 | verified | medium | P2 | 2 of 2 actions store hot-water windows that production's own overlap rule refuses. --fix, _refuse_quiet_conflicts asks on every call: 2 -> 1 (set_thermal_parameters has a second gate of its own) | Carry: R12-SEAM-services-repairs-F |
| D5-s4-07 | verified | medium | I4 | 4 of 4 comment units; behaviour: 336 of 420 silent instants a week are outside the window the pump is told to hold, for '10:00-11:00, 20:00-24:00'. comments, the repair issue driven from silent_dropped: 4 -> 3. Behaviour, an end at 24:00 taken as 00:00 of the next day: 336 -> 0 | Carry: R12-SEAM-inputs-freshness-F |
| D6-s6-05 | verified | medium | N-event-misattribution | solar: 18.0 kWh told, 0.9 coverable (finder); through optimize() 2.80 told against 0.14 at 0.05 kW surplus and 3.03 against 1.20 at 0.15 kW. Weather: 6.0 kWh told as before colder weather at a constant temperature. --exact, no surplus and no wind: 17.10 -> 0 and 6.00 -> 0; my sweep of the surplus: excess 2.66, 1.83, 0.77, 0.01, 0.00 kWh at 0.05, 0.15, 0.5, 2 and 6 kW | Carry: R12-SEAM-money-settlement |
| D6-s11-07 | weakened | medium | N-event-misattribution | fraction 0.9 of 4 kW should cap at 3.6 kW; a live reading of 0.02 or 1.0 kW gives 2.4, 2.6 gives 2.6, and 4.0 gives 4.0. the live reading not read: every cap returns to 3.6. The finder's own edit, the 0.6 floor to 0.3: 2 -> 1, and the idle cap 2.4 -> 1.2 | Carry: R12-SEAM-inputs-freshness-F |

## Duplicates

| id | of | what it adds | goes to |
|---|---|---|---|
| D6-s11-01 | D6-s6-03 | the cooling-mode notice, driven | Carry: R12-SEAM-services-repairs-F |
| D6-s8-03 | #4439 | nothing new; 0 of 30 at the head of #4809 | Carry: #4439 |
| D6-s11-03 | #4439 | nothing new; 0 of 32 at the head of #4809 | Carry: #4439 |
| D6-s11-02 | #4431 | nothing new; fixed at the head of #4852 | Carry: #4431 |
| D6-s6-06 | #4439, #4445, #4433, #4531, #4532 | `upper_floor_area_ratio` does not turn two zones on either, also at the head of #4852 | Carry: #4445 |

## What placement needs

- All six survivors are behaviour fixes. The suggested text groups do not fit them: the code changes, and for most the sentence is then true.
- `R12-SEAM-services-repairs` has merged (#4860), so its three rows go to the follow-on group `-F`. The hot files the plan lists for it do not include setpoint_check.py, legionella.py, supply_hold.py or pump_arbiter.py.
- D5-s4-07 and D6-s11-07 sit in quiet_windows.py, which #4855 is editing. Neither is fixed at its head (38001a33).
- D6-s6-05 also needs optimizer.classify_space_steps. Its weather half is what #4362 left.
- `text_describes` in both JSON files names the behaviour each text describes, as the inbox note asks.

## Limits

- The ten further notice groups of D6-s6-03 were run at main only, and without the perturbation.
- No live pump or real Home Assistant was used.
- D6-s11-06: the precedence of the off step and the options page were read, not run.
- REGISTER rows without an issue carry no text on plan/r12, so the match against them rests on id, class and group notes.

`REGISTER-ROWS.json` holds the rows for plan/r12. `harness/` holds my own checks. `runs/` holds the output, with the scratch path cut: `b_` is the baseline tree, `m_` main, `p<number>_` the head of that pull request.
