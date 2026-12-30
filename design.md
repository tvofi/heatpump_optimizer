# design/r13-help-page: why is the house cold, dear, or the pump still (size L)

Ground: `d3371c25c8` (probe/pre-t-brc-preview-1925, the tree with the combi stores of v12.0.0). Nothing here merges before v12.0.0
is tagged. Predecessor: the removal of `assistant.py` and `assistant_flow.py` (part 1c of `697059b1e8`, `design/r12-owner-assistant-guide`).
There is no finder harness: the group is owner-ordered, and its fixture is the six coordinator goldens `tests/golden/coord_*.json`.

## 1. What the owner gets

One page, no model, no solve. It answers ten symptoms with 50 checks. Every check is always listed, with one of five results:

| result | when | order on the page |
|---|---|---|
| Look here | the product's own verdict says something is wrong, or a choice in force explains the symptom | first |
| Cannot tell | the value should be there and is not; the text says why | second |
| Shown | a value with no verdict in the program: it is shown and not judged | third |
| Fine | the product's own verdict says it is right | folded, with a count |
| Not in this house | the setup has no such part; the text says which | folded, with a count |

**The page adds no threshold of its own.** A row is Fine or Look here only where the program already has a verdict (`plan_stale`,
`cop_health.alarm`, `plan_breach.breach_of`, a repair notice) or the owner has set a limit (lowest room and hot water temperature). 15 of the 50 rows have neither, and are Shown. A second set of limits would
disagree with the repairs and the plan, and an owner would be told two things.

### Symptoms

A chosen symptom puts its own checks on top; the others stay below under "All other checks". Checks per symptom are counted by `spike/verify.py`.

| | symptom | checks | first ones |
|---|---|---|---|
| A | The house is too cold | 30 | plan age, sensors, may the program command, does the pump obey, fault |
| B | The house is too warm | 22 | sensors, extra heat asked for, stove or sun, heat curve |
| C | One room is wrong, the others are right | 8 | each room, mixing valve, sensors |
| D | The hot water runs out | 20 | hot water now, next heating, usual use, bacteria |
| E | It costs more than I expected | 20 | electric heater, prices, saving, efficiency, peak |
| F | The pump stands still when I expect heat | 21 | reason now, protection, quiet hours, power limit, fault |
| G | The pump runs when I do not want it | 13 | reason now, last commands, quiet hours, bacteria |
| H | The pump starts and stops often | 4 | starts, last commands, defrosting |
| I | There is no plan, or an old one | 8 | last calculation, prices, weather, sensors |
| J | What I changed had no effect, or was refused | 12 | what was refused, own plan, away, card and program fit |

### Desktop and mobile

```
 +- Heat pump plan ------------------------------------------+   +- phone, 360 px ----------+
 | Plan  Setup  Savings  Advisor  Health  [Help]             |   | < Plan Setup .. [Help]   |
 |-----------------------------------------------------------|   |--------------------------|
 | What is wrong?  [ The house is too cold              v ]  |   | What is wrong?           |
 |                                          read 14:32  (R)  |   | [ The house is too .. v ]|
 | LOOK HERE (2)                                             |   | LOOK HERE (2)            |
 |  ! Is a protection holding the pump                       |   | ! Is a protection hold-  |
 |      Yes: frost protection, since 13:05.                  |   |   ing the pump           |
 |  ! Sensors the program reads                              |   |   Yes: frost protection, |
 |      Outdoor temperature: too old, last value 95 min ago. |   |   since 13:05.           |
 |      sensor.outdoor_north              [Open the sensor]  |   | ! Sensors the program .. |
 | CANNOT TELL (1)                                           |   | CANNOT TELL (1)          |
 |  ? Does the pump do what it is told                       |   | ? Does the pump do ..    |
 |      The pump reports nothing that shows it.              |   | SHOWN (4)              > |
 | SHOWN (4)  > FINE (17)  > NOT IN THIS HOUSE (6)           |   | FINE (17)              > |
 | > All other checks (20)                                   |   | NOT IN THIS HOUSE (6)  > |
 |-----------------------------------------------------------|   | All other checks (20)  > |
 | [Show the report]                                         |   | [Show the report       ] |
 +-----------------------------------------------------------+   +--------------------------+
```

A sixth tab of `ExpandedDialog`, with `foldHtml` for the folded groups and the card's own light and dark tokens; no new colour. The result
is a mark and a word, never colour alone. Criteria: `dev/governance/dimensions/criteria/D4-criteria.md` P1, P2, F1 (44 px under a coarse
pointer), F2. On a phone the tabs scroll sideways and nothing else does.

The same rows stand as text in the options menu (`help`, next to `all_settings`), for a house without the card or with a card that does not load.

### The report

"Show the report" opens a read-only text field holding the whole report; "Copy report" copies the content of that field and nothing else, so what
is seen is what is copied. A browser gives the clipboard only to a secure page, and many houses open Home Assistant over plain http: there
the button selects the text and tries the older copy command, and if that fails it says "The text is selected. Copy it yourself."

```
Heat Pump Optimizer 13.0.0, card 13.0.0. Read 2027-02-03 14:32. Symptom: The house is too cold.
LOOK   Is a protection holding the pump: Yes: frost protection, since 13:05. [held]
LOOK   Sensors the program reads: Outdoor temperature: too old, last value 95 min ago. [sensors]
?      Does the pump do what it is told: The pump reports nothing that shows it. [obeyed]
FINE   Age of the plan: Made 8 min ago. [plan_age]
...    (all 50, those not in this house last)
Left out: sensor names, room names, addresses, position, passwords, and when you are away.
```

It is in the reader's language; the id in brackets lets a helper read it in any language. Privacy holds by construction, then by a second net:

1. A row's text is built only from numbers, times and closed codes. An entity id or a room name goes into a separate field, `where`, which the
   screen shows and `report()` never receives. Rooms are "room 1", "room 2" in the report.
2. The Away row leaves its return time out of the report: it says when the house is empty.
3. The finished text goes through `diagnostics.redacted` with the entry's data, options and home position, as the settings text does. The one
   free text, the pump's fault code, is caught there if it holds a private value.

## 2. The checks

Generated from `spike/rows.py`; `spike/verify.py` holds each payload key to `payload.py` and each function to its module at the ground SHA. A bare
name is a key of `coordinator.data`, built by the coordinator each cycle; a name with `.py:` is a function read directly. *Shown* marks a value that is not judged.

| symptoms | check (id) | reads | fine | look here | cannot tell | not in this house |
|---|---|---|---|---|---|---|
| ABDFGJ | Is the program on (`program_on`) | `mode` | On, in mode {mode}. | The mode is Off: the program plans nothing and commands nothing. Choose another mode. | – | – |
| ABDFI | Age of the plan (`plan_age`) | `plan_age_minutes`, `plan_stale`, `first_solve_pending_since` | Made {age} min ago. | Made {age} min ago, older than it may be. The pump follows an old plan. | No plan has been made since the start at {time}. The first one can take {bound} s on a slow device. | – |
| ABDFI | Did the last calculation succeed (`plan_made`) | `optimization_status`, `coordinator.py:CoordinatorDiagnostics` | Yes. | No: {fails} in a row have failed. The download holds the cause. | None has run since the start. | – |
| I | Length of the plan (`plan_length`) | `plan_shortened`, `plan_shortened_refused` | Full length. | Shortened, because this device did not finish the full one in time. | No plan yet. | – |
| AC | Does the plan keep the lowest room temperature (`plan_cold`) | `predictive_info`, `plan_breach.py:breach_of` | Yes, all the time ahead. | No: up to {c} °C below it, because of {cause}. | No plan yet. | – |
| D | Does the plan keep the lowest hot water temperature (`plan_dhw`) | `predictive_info`, `plan_breach.py:breach_of` | Yes, all the time ahead. | No: up to {c} °C below it, because of {cause}. | No plan yet. | No hot water tank is set up. |
| ABCDEFI | Sensors the program reads (`sensors`) | `input_problems`, `input_health`, `input_ages_minutes` | All {n} answer. | {role}: {problem}, last value {age} min ago. | Not read since the start. | – |
| EFGI | Electricity prices (`prices`) | `prices_available`, `price_known_steps`, `issues.py:set_issue` | Known for the next {h} h. | None are read. The plan uses the last known prices. | Not fetched since the start. | – |
| EI | Connection to the price source (`price_link`) | `coordinator.py:CoordinatorDiagnostics`, **new 3** | Last answer at {time}. | Failed {n} times since {time}: {error}. | No attempt since the start. | The prices come from a sensor in Home Assistant; see Sensors. |
| ABI | Weather forecast (`weather`) | `weather_forecast_stale_hours`, `weather_forecast_available`, **new 3** | Reaches {h} h ahead. | {h} h old: {error}. The plan uses the old one. | Not fetched since the start. | – |
| BE | Solar forecast (`sun`) | `pv`, `solar_source`, **new 3** | From {source}. | Not used: {reason}. | No forecast has been read since the start. | No solar panels are set up. |
| ABE | Is learning paused (`learning`) | `learners_frozen`, `learner_freeze_reason` | No. | Yes: {reason}. The plan uses what was learned before. | Not read since the start. | – |
| ABDFGJ | May the program command the pump (`control`) | `pump_arbiter.py:duty_mode`, `freq_control.mode`, `pump_slots.py:entities` | Yes: {slots}. | No: pump control is {off or observe only}. The plan is shown, the pump follows its own controls. | – | – |
| ABFGE | Reason for heating now, or not (`why_heat`) | `current_action.space_reason`, `why_now` | *shown:* {reason} | – | No plan yet. | Heating is not planned in mode {mode}. |
| DFGE | Reason for heating water now, or not (`why_water`) | `current_action.dhw_reason`, `why_now` | *shown:* {reason} | – | No plan yet. | No hot water tank is set up. |
| FGHJ | Last commands to the pump, each with its reason (`commands`) | **new 1** | *shown:* {time} {what} {value}: {reason}. {outcome} | – | None sent since the start at {time}. | The program does not command this pump. |
| ABDFGJ | Does the pump do what it is told (`obeyed`) | `pump_arbiter.py:diagnostics_view`, `issues.py:set_issue` | Yes, in {n} of the last {m} steps. | Not in the last step: {verdict}. A setting in the pump itself may stand above the program. | The pump reports nothing that shows it. A power or status sensor would. | The program does not command this pump. |
| ADF | Is the pump connected (`pump_link`) | `heat_pump_signals.online` | Yes. | No. Check its power and its network. | {sensor} does not answer. | No connection sensor is set up. |
| ADF | Fault in the pump (`pump_fault`) | `heat_pump_signals.fault`, `fault_log.py:diagnostics_view`, `fault_hold.py:diagnostics_view` | None now. | Yes, since {time}: {code}. Commands wait until it is gone. | {sensor} does not answer. | No fault sensor is set up. |
| AFG | Is a protection holding the pump (`held`) | `frost_hold.py:diagnostics_view`, `early_cutoff.py:diagnostics_view`, **new 1** | No. | Yes: {hold}, since {time}. | No outdoor temperature to judge frost by. | The program does not command this pump. |
| ADF | Can the pump heat now (`ready`) | `heat_pump_signals.space_blocked`, `heat_pump_signals.dhw_blocked`, `heat_pump_signals.cooling` | Yes. | No: it reports {cooling, or heating off}. | Its mode cannot be read. | No mode sensor is set up. |
| AFG | Quiet hours (`quiet`) | `quiet_windows.py:next_gchv_window`, `quiet_windows.py:inside_silent` | None now. Next {time}. | Now, until {time}. The pump is held back. | – | No quiet hours are set. |
| AFE | Held back by the power limit (`power_limit`) | `power_headroom`, `peak_guard_suppressing`, `peak_threshold_kw` | No. {kw} kW are free. | Yes, to stay under {limit} kW. | No meter reading. | No power limit and no peak fee are set. |
| AFH | Defrosting (`defrost`) | `heat_pump_signals.defrosting`, `defrost_derate`, `defrost_flag_configured` | *shown:* Now: {yes or no}. It takes {p} % of the heat in this weather. | – | {sensor} does not answer. | No defrost sensor is set up; the usual share is assumed. |
| HE | Starts of the compressor (`starts`) | `compressor_starts`, `insight.compressor_starts` | *shown:* {month} this month, {plan} in the plan ahead. | – | No sensor shows when it runs. | – |
| E | Electric heater in the pump (`electric`) | `heat_pump_signals.backup_heater`, `heat_pump_signals.dhw_booster` | Off now. | On now. It uses more electricity for the same heat. | {sensor} does not answer. | No sensor for it is set up. |
| ABDJ | Away (`away`) | `away_active`, `away_source`, `away_return_time` | No. | Yes, by {source}, until {time}. The house is kept cooler. | – | – |
| ABDFGJ | Your own plan (`own_plan`) | `manual_plan` | None is in force. | In force until {time}. It stands above the calculated plan. | – | – |
| BGEJ | Extra heat or a block you asked for (`boost`) | `current_action.boost_space`, `current_action.boost_dhw` | None. | {what}, until {time}. | No plan yet. | – |
| ABF | Heat from a stove or the sun (`other_heat`) | `external_heat.active`, `external_heat.source`, `external_heat.block_ignored` | None is seen now. | Seen since {time}: the pump waits. The switch for it lifts this. | – | Detection is off. |
| AEF | The other heat source (`second_source`) | `hybrid_source` | *shown:* {status}. It costs {a}, the pump {b} per kWh. | – | Its state cannot be read. | No second heat source is set up. |
| ABC | Room temperature now (`room_now`) | `indoor_temperature`, `reading_ok`, `comfort_temp_day`, `min_temperature`, `max_temperature` | {c} °C, between your limits {lo} and {hi}. | {c} °C, outside your limits {lo} and {hi}. | The room sensor does not answer. | – |
| C | Each room (`each_room`) | `rooms.per_room`, `rooms.spread`, `rooms.lift` | *shown:* {room}: {c} °C, wanted {t}. Valve: {calls or closed}. | – | {n} of {m} room sensors answer, too few to judge. | No rooms are listed. One sensor stands for the house. |
| AB | Why the last step ended warmer or colder (`last_hour`) | `insight.last_diagnosis`, `diagnosis.py:attribute` | *shown:* {r} °C from the plan, of which {input} {c} °C. | – | Not worked out yet: it takes one full step. | – |
| ABE | Does the house still behave as learned (`drift`) | `insight.model_restart`, `accuracy`, `learner_progress` | Yes. The plan is {mae} °C off on average. | No: it has changed since. The settings menu offers to learn it anew. | Learned from {n} of {m} samples so far. | – |
| AB | Heat curve (`curve`) | `heat_curve`, `heat_curve.py:diagnostics` | *shown:* Moved by {k} °C. | – | Its value cannot be read. | The program does not set a heat curve. |
| ABC | Mixing valve (`valve`) | `mixing_valve_mode`, `valve_target_recommendation` | *shown:* Set to {t} °C, best now {r} °C. | – | No plan yet. | No mixing valve is set up. |
| A | Heat in the buffer tank (`water_out`) | `buffer_tank_temperature` | *shown:* {c} °C. | – | The tank sensor does not answer. | No buffer tank is set up. |
| D | Hot water now (`tank_now`) | `dhw_temperature`, `dhw_min_temperature`, `dhw_mixed` | {c} °C, enough for {min} min of shower. | {c} °C, below the lowest you allow, {lo}. | The tank sensor does not answer. | No hot water tank is set up. |
| D | Next heating of the water (`next_charge`) | `dhw_plan.slots`, `dhw_next_window_in_hours`, `dhw_windows` | *shown:* {time}. Your hot water hours: {hours}. | – | No plan yet. | No hot water tank is set up. |
| D | Is the usual use met (`use`) | `dhw_draw_stats`, `dhw_mixed`, **new 6** | *shown:* The largest use at this hour is {kwh} kWh, the tank gives {tank}. | – | Seen {n} times so far, too few. | No hot water tank is set up. |
| DEG | Heating against bacteria (`bacteria`) | `dhw_legionella_enabled`, `dhw_legionella_due_in_hours`, `dhw_legionella_last_confirmed`, `dhw_disinfection_switch` | Done {date}. Next in {h} h. | Overdue since {date}: {cause}. | It has not been seen to finish yet. | It is switched off, or the pump does it by itself. |
| E | Saving this month (`saving`) | `savings_months` | *shown:* {sek} so far, {pct} %. {estimated} | – | Nothing is counted yet this month. | – |
| E | Heat for each kWh of electricity (`efficiency`) | `measured_cop`, `cop_refusal`, `cop_health.alarm` | {cop}, as usual for this weather. | Lower than before for the same weather. Look at filter, outdoor unit and refrigerant. | Not measured: {refusal}. | No heat meter or flow sensor is set up; {scale} is learned. |
| E | Power peak this month (`peak`) | `billed_peak_kw`, `peak_threshold_kw`, `peak_tariff_enabled` | *shown:* {kw} kW counts so far. | – | No peak is counted yet this month. | Your grid contract has no peak fee. |
| ABCDEJ | Set-up answers (`answers`) | `quick_setup.py:stored_answers`, **new 5** | All are given. | {n} are not answered; the program assumed {values}. | – | – |
| ABCDEJ | The weekly set-up check (`setup_check`) | `setup_check.py:review`, `setup_history.py:async_repairs`, **new 5** | No finding at {time}. | {finding}. The set-up check page shows it. | It has not run since the start. It needs some days of readings. | – |
| ABCDEFGHIJ | Open notices (`notices`) | `issues.py:set_issue`, **new 4** | None. | {n} are open: {titles}. They stand under Repairs in Home Assistant. | – | – |
| J | What was refused (`refused`) | **new 2** | Nothing since the start at {time}. | {time} {action}: {reason}. | – | – |
| J | Card and program fit (`versions`) | `frontend.py:async_register_frontend`, **new 2** | Both are {v}. | The card is {a}, the program {b}. Reload the page, or restart the app. | This page was opened from the settings menu, not from the card. | – |

`{sensor}` and `{role}` are the role's label ("Outdoor temperature"), never the entity id. The two rows without any value today are the last
commands and what was refused.

Traps in the values, each a test: `peak_threshold_kw` is infinite before the first peak ("No peak is counted yet"); a `null` in
`heat_pump_signals` means both "no sensor" and "no answer", so the row asks the configuration which of the two it is; `hybrid_source`,
`rooms`, `manual_plan`, `mixing_valve_mode` are absent keys, not empty ones; `insight.narrative` is rendered in the server's language and not the reader's, so the page does not use it.

## 3. Evidence that is missing today

| | what | today | the change | size and life |
|---|---|---|---|---|
| 1 | The reason for each command to the pump | `duty_ledger.note_write` keeps a reason for mode and supply writes only (`pump_arbiter._report_write` returns early for every other slot). The set points, silent mode, circulation, mixing valve, heat curve, frequency and disinfection writes, outside the arbiter, keep none | New `command_log.py`: `note(entry, at, slot, value, reason, because, outcome)`. `reason` is the existing `WRITE_REASONS` code; `because` is the plan's own `space_reason` or `dhw_reason` at that moment, since "step" tells an owner nothing. `outcome`: sent, failed. It is separate from `ArbiterState.writes`, which `duty_ledger.close` reads as evidence and which must not change | 96 rows in memory |
| 2 | What the card and the actions refused | Nowhere: the card shows a text and forgets it, and an action raises | `services.py` registers every handler through one wrapper that notes action and `translation_key` and raises on. For what the browser refuses itself (`windowProblemText`, `quietOverlapProblem`) or gets as "not allowed" before the handler, the card calls a small action `note_refusal` with a key out of a closed list, when the owner presses the button and never while typing. No free text | 32 rows, equal ones counted |
| 3 | Real connection errors | Tibber: a count (`tibber_outage_cycles`); the text only in a notice. Weather: hours only. Open-Meteo: a debug line, then nothing. The heat-curve topic over MQTT: a debug line | New `link_log.py`: per source the time of the last answer, failures since, and the error as class and HTTP status ("ClientConnectorError", "503"). **Never the message**: Open-Meteo's holds the address with the house's position in it, rounded (`open_meteo.py:427`), which the redaction by value cannot find | 1 row per source, 4 sources |
| 4 | Notices | Only those open now, in Home Assistant's list | `issues.set_issue` and `clear_issue` note the `translation_key`, raised and cleared. The key and not the id: one id ends in an entity id. `coordinator.py:1623` deletes a notice directly and is moved to `clear_issue` | 50 rows |
| 5 | Set-up answers and the weekly check | `quick_setup.stored_answers` leaves an unanswered question out, but tank and stove flags are written by `derive` whether answered or not. `setup_history.async_repairs` throws its verdicts away | The download gets each of the five questions (`quick_setup.FIELD_QUESTIONS`) with its value and `answered`, `derived` or `assumed`; `derived` where only `derive` can have written it. The last verdicts and their time stay in memory | 5 questions, 9 rules |
| 6 | Does the tank meet the usual use | Both sides exist (`dhw_draw_stats`, `dhw_mixed`), the comparison does not | The two in the same unit, in `help_checks.py`. Without a verdict of the program behind it, it is Shown until the fixer shows it right on the hot-water goldens | none |

All rings are in memory and are lost at a restart. So the texts say "since the start at {time}", and an empty ring is never "Fine" without that time.
All five appear in the diagnostics download as `help` (rows, rings), under the redaction that is there.

## 4. Owner and flow

The owning seam is new and small: `help_checks.py` (pure, no Home Assistant import: `Evidence`, the table, `run(evidence) -> list[Row]`,
`report(rows)`), and `help_page.py` (gathers the evidence, looks up the texts, answers the action and the options step). Nothing else decides a result.

```
 card tab "Help"        services.py           help_page.py                 help_checks.py
   | troubleshoot          |                     |                               |
   | {symptom, language,   |                     |                               |
   |  card_version} ------>| admin gate -------->| gather(): coordinator.data,   |
   |                       |                     |  diagnostics_state(), _VIEWS, |
   |                       |                     |  the rings, open notices ---->| run(): one pass over the table
   |                       |                     |<------ Row(id, result, code, values, where)
   |                       |                     | texts: selector.help_check of the language asked for
   |<-- {rows, report, read_at} -----------------| report() -> redacted()        |
 options step "help" ---------------------------->| the same call, as text        |
```

- `troubleshoot` answers only (`SupportsResponse.ONLY`), reads only, and is for administrators, as the Setup tab is.
- **The texts live once**, in `strings.json` under `selector.help_check`, `help_check_result` and `help_symptom`, as `setup_page._phrases` does for
  the set-up check. The card asks for its reader's language and prints what it gets; it holds only its own labels, about 15. So a new check needs no card change.
- Invariants: no `await` except the cached translations; no solve, no self-test (`debugger.run_self_tests` is not called), no recorder or file read, no
  write to a device. The set-up check reads the recorder, so the page shows its last verdict and never runs it.
- One check that fails gives "Cannot tell: the check itself failed" for its own row, and the page stands.

**Texts.** 213 for checks and symptoms (6.4 kB in English), and about 25 shared reasons: about 240 keys. The order asks for six languages besides English; the
tree ships **five** (da, de, fi, nb, sv), and no sixth is named anywhere in it. The design loops over the files that are there: a sixth is one more file and one more block in the card.

## 5. Every kind of installation

The rows' last column is the rule; this is the same read by setup (`D12.md`). The page says it in the row, with the part that is missing.

| setup | rows that are Not in this house | what stays |
|---|---|---|
| Pump control off or observe only (the default) | last commands, does the pump obey, protection | Look here: "The plan is shown, the pump follows its own controls." This is the most likely answer to F and J |
| No hot water tank | the 6 hot-water rows; symptom D says "No hot water tank is set up" and lists only the shared rows | all else |
| One zone, no room list | each room; symptom C says which setting adds rooms | room temperature now |
| Two zones, zone groups, floor and radiators | none; each room by the room list, both slab temperatures behind room temperature | all |
| No buffer tank, no mixing valve | heat in the buffer tank, mixing valve | all else |
| Combi store, layered or coil | none; the hot water reads the store's hot-water part, and its own notice stands under open notices | all |
| Wood boiler, stove | none; heat from a stove, buffer tank | all |
| Gas or another second source | none; the other heat source | all |
| Solar panels, battery | without panels the solar forecast | all |
| On/off pump, no frequency | none; may the program command names the slots that are there | all |
| ECL110 over MQTT, Tuya, climate, number, switch | connection sensor and fault sensor, where none is chosen | may the program command, last commands |
| Prices from a sensor and not from Tibber | connection to the price source | prices, sensors |
| No meter, no heat meter, no peak fee | efficiency, peak; the power limit without a fuse or a fee | all else |
| Each optional sensor left out | its row says that no such sensor is set up; Look here never comes from a sensor that was never chosen | all |

Null control, to be held by a test: a house with nothing optional (`coord_minimal.json`) has no Look here row but control off, open notices and unanswered questions.

## 6. Cost on a slow device

Opening the page is one pass on the event loop: about 85 dictionary reads, the module views the diagnostics download already calls, about 200 texts filled in, one redaction.
Measured by `spike/cost.py` on a solved `coord_all_features` house, 200 readings each, on this host (`reference_solve` 27.4 ms; output in `spike/output.txt`):

| part | median, ms | 95th percentile, ms | 95th percentile at F = 5, ms |
|---|---|---|---|
| read the values and fill in the texts | 0.33 | 0.44 | 2.2 |
| the ten module views and `diagnostics_state()` | 0.34 | 0.52 | 2.6 |
| redact the report | 0.15 | 0.19 | 1.0 |
| control: copy and print the whole payload | 0.72 | 0.81 | 4.1 |

So about 6 ms on the slow device, from an assumed factor. Not in it: the functions read outside those views (`quiet_windows`, `heat_curve.diagnostics`, notices), the four rings, and the first
loading of the texts, which reads files off the loop. This fixture holds no long private value, so the redaction is measured too low.

**Before release.** `tests/help_checks.py --cost` does it for the fixture with the most in it, 200 readings, 95th percentile, and reports both factors:

1. the host time over `tests/stress.py:reference_solve` on the same host, times F of `criteria/D9-criteria.md` (5 today, an assumption);
2. once on a real Raspberry Pi 4 class device, by the owner or a seat that has one, with the same command. It prints F as well, so the assumption is replaced and not repeated.

Limit: the longest hold of the event loop under B2's 100 ms on the slow device. The test fails above it, and a planted copy of the whole payload in `gather()` must
raise the number, or the measurement is void. The rings together stay under 64 kB, bounded by their lengths (B4). The page is read when opened and on (R), never by itself.

## 7. Order and size

After the removal of the assistant, one step at a time where they share a file. Lines are production lines without translations; `fixer.md` allows about 400 a group and does
not say whether translation lines count. They are named apart here, and the dispatcher decides.

| step | files, in this order | lines | translation lines, all 7 files |
|---|---|---|---|
| 0 (not ours) | `assistant.py`, `assistant_flow.py`, `config_flow.py`, `services.py`, card, `strings.json`, `translations/` | removal | removal |
| 1 commands | `command_log.py` (90), `pump_arbiter.py`, `circulation.py`, `disinfection.py`, `heat_curve.py`, `mixing_valve.py`, `freq_control.py`, `diagnostics.py` | 160 | 0 |
| 2 links, notices, answers | `link_log.py` (70), `open_meteo.py`, `coordinator.py` (call sites), `issues.py`, `quick_setup.py`, `setup_history.py`, `diagnostics.py` | 190 | 0 |
| 3 refusals | `refusals.py` (50), `services.py`, `services.yaml`, `const.py`, card (60), `strings.json`, `translations/` | 190 | 40 |
| 4 plan, sensors, pump: 26 rows | `help_checks.py` (engine 90, rows 210), `help_page.py` (80) | 380 | 900 |
| 5 the other 24 rows, the action | `help_checks.py` (190), `help_page.py` (40), `services.py`, `services.yaml` | 250 | 800 |
| 6 card tab and report | card (290 and 15 labels in 6 languages) | 380 | 0 |
| 7 options page, documents | `config_flow.py` (one menu row, one step), `strings.json`, `translations/`, `docs/dashboard-card.md`, `docs/configuration.md` | 60 | 30 |

- Steps 1, 2 and 3 are useful alone: they fill the diagnostics download. 1 and 2 both touch `diagnostics.py`, so 2 follows 1. 3 may run beside them, and starts after step 0 because of `services.py` and the card.
- `config_flow.py` comes last and small: round 13's per-room form (`design/r13-per-room`, part 3) also changes it, and step 7 fits behind or before it.
- The card step follows R12-OWNER-CARD-MODULES, which rewrites the card's shared rules.
- Budgets: `tests/structure.py` at the ground SHA already refuses two (`functions_cc_over_15` 25 against 23, `module_excess_loc` 16725 against 16700), and `max_class_loc` has no room. So no line is
  added to the coordinator class: the one send that lives in it (`_command_frequency`) moves to `freq_control.py` with its note, and the two failure methods (`_tibber_fetch_failed`, `_weather_fetch_failed`) pay for theirs. The checks are a table and not a chain of ifs. No raise is asked for.

## 8. Rules this design adds, and the reason of each

| rule | reason | without it |
|---|---|---|
| A verdict only where the program has one | two sources of truth disagree | the page and a repair notice contradict each other |
| Text values are numbers, times and codes | a leak needs a string to travel in | privacy rests on finding names afterwards |
| Error class and status, no message | addresses hold the position | a rounded position is published |
| The browser's refusals by closed key | a free text may hold a name | the same leak through the card |

## 9. Alternatives that lost

- **All in the card, from the entities' attributes.** Most of the evidence on the pump is in no entity (`diagnostics._VIEWS`, the rings), and the rules would exist in two languages.
- **All in the options menu, no card.** An options step has no copy button, no folding and no return from a check to its sensor. It stays as the second way in.
- **Texts in the card's own table**, as the plan's reasons have. The options page and the report would need them again in Python.
- **Run the debug self-tests on demand.** Their `solver` step solves a plan and `setup` reads the recorder; the order excludes both.
- **Keep the rings on disk.** A write per command to an SD card, for evidence that is needed minutes later. The one lasting record, the fault log, is stored today.
- **Put every command into `ArbiterState.writes`.** `duty_ledger.close` would then judge a step by set-point writes, and its stored rows would change.

## 10. Evidence plan, by file

- `tests/help_checks.py` (new, failing first): each row reaches each result it names, from a planted evidence; the six goldens give no exception and the null control of section 5;
  every setup of section 5 gives its Not in this house rows; one failing check leaves 49. It is classified in `tests/closures.json`.
- Class check, siblings of evidence 1: a walk over the package finds every device write (`services.async_call`, `mqtt.publish`, `inputs.write_setpoint`) and fails for one with no `command_log.note` in its function or
  its single caller. The writers found at the ground SHA: `pump_arbiter._write`,
  `_send_supply`; `circulation._send`; `pump_mode.write_mode`; `heat_curve.publish_ecl110_topics`, `_send`; `coordinator._valve_write_problem`, `_command_frequency`; the disinfection switch;
  the set-point fix in `repairs.py`. All set points go through `inputs.write_setpoint`, which carries no reason, so the note belongs to its callers.
- Privacy: a planted token, name, position, e-mail address, room name and person id, in every free field and in an error message; none is in the report or the download. Null: a plain role label stays.
- Report equals preview: `tests/card.mjs`, the copied text is the field's text, with and without a clipboard. `tests/card_browser.mjs`: light, dark, phone, desktop, each language, the longest text.
- `tests/entities.py`: the same keys in every language; a check id without its texts fails, and a text without a check fails.
- Mutation targets: the result order in `run`, the "no sensor" against "no answer" split, the `where` field left out of `report`, the raise after noting in the services wrapper.
- Goldens that move: `tests/golden/config_flow.json` (step 7), claimed in `tests/golden/claimed_drift.txt`. No solver golden moves.

## 11. For the owner

1. Which language is the sixth besides English? The tree has five.
2. The page is for administrators only, like the Setup tab. A family member who is not one sees "Ask the one who runs Home Assistant".
3. The report is in the reader's language with fixed ids, not in English.

## 12. Limits of this note

The table's values were checked to exist at the ground SHA, not to be filled in every setup: the coordinator goldens hold no finished plan. `spike/cost.py` builds a fixture that has one, and step 4 starts from it; there 25 of the 85 payload reads are empty, because that house has no pump control, no fault source and no room list.
Line counts of section 7 are estimates from the table's size and the modules beside it.
`brief_lint.mjs` reads wave files and carries and not a design note, so the paths were checked by `spike/verify.py` and a file-exists pass instead.
