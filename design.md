# design/r13-help-page, version 4: why is the house cold, dear, or the pump still (group R13-HELP-PAGE, size L)

Ground: v12.0.0, `d04c3bef186f3f4df0bc8d4eead12773a32b869c`; the package is the same at main `718a1296a75310becb712074a1a93a5ffbb8ff2e`. Replaces 59620677ea2dcc8872d50afcf9adda8814984e2e after the review at 7511932cfc.
Predecessor: R13-ASSISTANT-REMOVAL, ahead of step 1. Owner-ordered, so no finder harness: the fixtures are the six `tests/golden/coord_*.json` and `spike/houses.py`.
**New here:** section 2. The other rules are version 3's, in fewer words.

## 1. What the owner gets

One page, no model, no solve: 28 rows for 11 symptoms, as text in the options menu and as the answer of an action. Every row is always listed, with the worst result of its parts, in this order:

| result | when |
|---|---|
| Look here | the program's own verdict, a limit the owner set, or a state in force that explains the symptom |
| Cannot tell | the value was not read, or rests on something not read; the text says why |
| Shown | a value the program does not judge |
| Fine | the program's own verdict says so, **and** the reading behind it is proved |
| Not in this house | the setup has no such part |

- **Fine needs a proof; a default value is none.** A Fine part names the keys that show its reading; the engine (`run`), not the row, turns it into Cannot tell when one is missing. What a coordinator has before its first reading (`False`, "idle", 0) proves nothing. 17 rows can be Fine; 11 never are, `rooms` and `hot_water` among them.
- **No threshold of its own.** 0.5 °C below a floor is `plan_breach.NOTICE_ABOVE_K`; the lowest room temperature is `get_temp_bounds` for that hour; the tank's floor is converted by `store_temp_for_tap`.
- Under J and K, "no own plan, extra heat or house test is in force" is Shown: to someone who had set one it is the answer.
- **Who sees what** is one function, `help_page.audience(user)`: every signed-in member reads; only an administrator gets `where` (entity ids, the fault text), the buttons and the report. No user reads as a member. **Decision: owner**, not on record in `dev/programme/RULINGS.md`; quoted here before a fixer is dispatched.
- **The report** prints what is on a list (`REPORT`: row, part, field, kind): numbers, and words of the program's closed set; any other word is "other". Ids, room names, fault text, times, hours and the away state are on no list; a low room temperature is, and may hint at an absence.

## 2. The plan's start

A plan writes "0.0 below the floor" whatever it started from, and a full tank with a dead sensor "falls" 11 °C short. So `plan_cold` and `plan_dhw` ask what was read **when this plan was made**, never what answers now: v12 publishes a returned sensor before the next plan (`solve_gate.reads_ahead`).

| question | answer |
|---|---|
| what is kept | `PlanStart(house, lower_floor, tank)`, three yes or no. `house`: the house sensor, or the average of the rooms where that stands in (`rooms.measured_c`). `tank`: the sensor `store_probes(...).direct_dhw` names, so a single sensor in the buffer's place counts |
| who works it out | `plan_start.of(health, config, params, readings)`, in `plan_start.py` (new, pure; shape in `spike/plan_start.py`) |
| where it lives | `HubWriteBuffer.start` in `solve_pipeline.py`, beside `result` |
| who writes it | `HubWriteBuffer.commit` only, in the statement that writes the plan. `_plan_and_commit` asks `SolveReads.start` beside `build_record`, no await between, and holds the answer during the solve. A solve that does not land leaves the old plan its old start |
| when it is gone | in memory only: None after a restart until the first plan, and after a reload too, though the old payload is republished. Both rows then say there is no plan to judge |

Fine needs `house` (with two zones also `lower_floor`) or `tank`; without it the row is Cannot tell, with a shortfall too. A sensor that falls silent after the plan leaves the plan's Fine; the row `sensors` names it. With zone groups v12 does not say which were read, so `plan_cold` is never Fine there.
`hot_water` asks the same function of this moment's readings: "No tank sensor is set up" stands only where the store has none to take its hot water from.

**Paid for.** `_reading_ok` leaves the coordinator class for `plan_start.reading_ok`, and `arbiter_inputs` takes `house_measured` from `of(...)`. Tried on a copy of main: `max_class_loc` and `module_excess_loc` each fall by 14, `import_cycle_modules` and `coordinator_private_reach` stay 0, no metric rises. `tests/seam_map.json` loses a line; a call in `tests/plants.py` changes.

**Lost:** *`reading_ok` in the payload* (today's reading). *A field of `SolveRecord`* (`debugger.py` writes that record out whole). *A flag on `ThermalState`* (the solver's input). *Storing it* (the plan is not stored either).

## 3. Owner of the change, and flow

cycle reads -> `SolveReads.start` + `build_record` -> solve -> `commit(plan, start)` -> `help_page.gather` -> `help_checks.run` -> page, action, report

`help_checks.py` (new, pure: rows, `run`, `report`, `setup_record`) and `help_page.py` (new: gathers, looks up texts, `audience`, answers). `troubleshoot(symptom, language, card_version)` reads and answers: no solve, no recorder, no device write. A row that raises is Cannot tell, alone. Texts live once, in `strings.json` under `selector.help_check`: 158, in six languages.

Other new records, in memory and bounded: commands with reason and outcome (96), refusals (32), last answer per source (4), and the last set-up check: time, questions, comparisons judged on readings and not (`SETTINGS_ONLY` rules count as neither). Open notices come from Home Assistant's list, proved by the first finished reading cycle.

**Writes that must leave a note** (a walk test finds each `async_call`, `mqtt.publish`, `write_setpoint*`): `pump_arbiter._write`, `_send_supply`; `heat_curve.publish_ecl110_topics`, `_send`; `circulation._send`; `disinfection` `_write`; `pump_mode.write_mode`; `coordinator._valve_write_problem`, `_command_frequency`; the set-point fix in `repairs.py`; and what gives a value back: `number_restore.py`, the `Restorer` of `pump_arbiter.py`, `heat_curve.py` (also MQTT `write_neutral`) and `circulation.py`.

## 4. Order of building

| step | the owner then has | files | about, lines |
|---|---|---|---|
| 1 | the page in the options menu, and the action, 13 rows: `run_pump`, `plan`, `sensors`, both reasons, `obeyed`, `pump`, `holds`, `your_choice`, `rooms`, `hot_water`, `plan_cold`, `plan_dhw` | `plan_start.py`, `solve_pipeline.py`, `coordinator.py`, `help_checks.py`, `help_page.py`, `services.py`, `config_flow.py`, strings | 450 |
| 2 | 9 more rows (heat elsewhere, learned, set-up, starts, heater, valve, bacteria, saving, efficiency) and the report | `help_checks.py`, `help_page.py`, `setup_history.py`, strings | 270 |
| 3 | prices, forecast, notices | `link_log.py`, `open_meteo.py`, `coordinator.py`, strings | 160 |
| 4 | the last commands with their reason, and what was refused | `command_log.py`, `refusals.py`, `services.py`, the writers above, strings | 260 |

The 28th row, `versions`, ships with the card. 2, 3 and 4 follow one another. Steps 1, 3 and 4 touch `coordinator.py`: never at the same time as `design/r13-per-room-r5` or R12-OWNER-COMBI-LAYERED; of per-room and step 4, the second to land adds the note for the thermostat writes. No budget raise.

**Known weakness of v12.** `hot_water` says, for two zones on a combi store with the tank below what the plan needs: "This version runs short of hot water more often in houses like yours in cold weather. A repair is planned." R12-OWNER-COMBI-LAYERED (`dev/programme/rosters/wave-r13-groups.json`) repairs it and removes the part, its `REPORT` line, its text in six languages, and turns part 3 of the test into "not named in any house". Step 1's pull request writes that list into the group's brief; if the repair ships first, the part is never built.

## 5. Measured on v12.0.0 (`spike/output.txt`)

The start is recorded by `spike/houses.py`, wired as in section 2.

| test | result |
|---|---|
| sensor dead, solve, sensor back, publish without a solve: house, lower floor, tank, single sensor in the buffer's place | Cannot tell; the same after a solve that fails; Fine after the next plan, and still when the sensor then falls silent |
| combi store with one sensor, three stores, one and two zones | 48.0 °C is read as the hot water; with that sensor dead, "does not answer"; the weakness is named in two zones |
| one sensor silent from before the solve, 99 solves, 29 houses | no Fine rests on it; null: all sensors live, both rows Fine |
| 43 proofs on a fresh coordinator, 29 houses | none present; null: finds version 2's seven false ones |
| each proof taken away, 4828 removals; six goldens; seven planted private values | none stays Fine; no Fine; none printed |
| eight mutants, among them "today's reading as the start" and "only the hot water setting" | each makes its run fail |

## 6. Tests the fixer owes

- `tests/help_checks.py`, failing first: `spike/test_v3.py` and `spike/test_page.py` with `spike/houses.py`, against the product's own record in place of `keep_start`. Mutation targets: `run`'s proof check, `start_read`, `plan_start.of`, `tank_key`, `commit`, `SETTINGS_ONLY`, the `REPORT` lookup, `audience`, the result order.
- `tests/entities.py`: a part without a text in any language fails, and the reverse. `tests/golden/config_flow.json` moves in step 1, claimed in `tests/golden/claimed_drift.txt`. No solver golden moves.
- Null control: a plan and its payload are byte for byte the same with and without the record.

## 7. Limits and carries

Test houses, one winter night. Planted: the cold tanks, and the figure 0.0 in two of the four returned-sensor houses, which have no limit in force. `heat_curve` over MQTT is never Fine. With a dead sensor the program's own repair notice may still show the calculated shortfall.

- The card tab, with `versions`: a note of its own, with R13-CARD-HOUSE. Carry: R13-HELP-PAGE
- The known weakness is shown in summer too, though its text speaks of cold weather: tie it to the season or accept it. Carry: R13-HELP-PAGE
- The weakness is measured for layered and tank-in-tank stores, not for the uniform one. Carry: R12-OWNER-COMBI-LAYERED

## 8. The rows

`spike/rows.md`, generated by `spike/table.py` from the running rows: for each row its symptoms, what it reads, what proves a Fine, and every text. `D` is the payload, `C` a fact `help_page.gather` takes from the coordinator and settings, `V` a module view, `R` a new record, `H` a sensor reading.
