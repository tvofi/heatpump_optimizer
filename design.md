# design/r13-help-page, version 3: why is the house cold, dear, or the pump still (group R13-HELP-PAGE, size L)

Ground: v12.0.0, `d04c3bef186f3f4df0bc8d4eead12773a32b869c`. Replaces d0a5958696e0cfb90a279c88df2dfa3d998483c7 after the review at fe46d025e7. Predecessor: the removal of `assistant.py` and
`assistant_flow.py`, both still in v12, so it is ahead of step 1. There is no finder harness (owner-ordered): the fixtures are the six `tests/golden/coord_*.json` and `spike/houses.py`.
**The card tab is not in this note.** It gets a note of its own, `design/r13-help-card`, not written yet; the designer of R13-CARD-HOUSE draws it with that card.

## 1. What the owner gets

One page, no model, no solve: 28 rows for 11 symptoms, as text in the options menu and as the answer of an action. Every row is always listed, with the worst result of its parts, in this order:

| result | when |
|---|---|
| Look here | the program's own verdict, a limit the owner set, or a state in force that explains the symptom |
| Cannot tell | the value should be there and was not read, or rests on something that was not read; the text says why |
| Shown | a value the program does not judge |
| Fine | the program's own verdict says so, **and** the reading behind it is proved |
| Not in this house | the setup has no such part |

**Fine needs a proof, and a verdict's default value is none.** A Fine part names the keys that show its reading was read; the engine (`run`), not the row, turns it into Cannot tell when one is missing.
A key a coordinator has before it has read or judged anything (`False`, "idle", an empty list, 0) is no proof. `spike/test_v3.py` holds every proof of every row to a fresh coordinator and finds it absent, so a row
written later cannot break the rule unseen. 17 rows can be Fine; 11 never are. `rooms` and `hot_water` are among the 11: "above your lowest limit" is no answer to someone who is cold.

**A plan's figure is only as good as its start.** The plan writes "0.0 below the floor" whatever it started from. `plan_cold` is Fine only if the house sensor was read (with two zones the lower floor too), or the room
average where that stands in; `plan_dhw` only if the tank was read. Otherwise both say that the plan started from a calculated temperature. That holds for a shortfall as well: a full tank with a dead sensor is planned
from a cold one and "falls" 11 °C short, while the plan with the sensor alive keeps its floor (section 2). With zone groups v12 does not publish which were read, so such a house is never Fine in `plan_cold`.

**No threshold of its own.** The one number used, 0.5 °C for a plan below its floor, is `plan_breach.NOTICE_ABOVE_K`. The lowest room temperature is the program's own for that hour (`get_temp_bounds`); the tank's floor is
the tap's limit converted for the store (`store_temp_for_tap`), so both numbers of a line are on one scale. Every number is rounded to two decimals where a part is made.

Symptoms: A cold, B warm, C one room, D hot water, E cost, F stands still, G runs unwanted, H starts often, I no plan, J no effect, K nothing happens after a restart.
Under J and K, "no own plan, no extra heat, no house test is in force" is Shown and not Fine: for someone who had set one, that line is the answer.

**Who sees what** is one function, `help_page.audience(user)`: every signed-in member reads; only an administrator gets the field `where` (entity ids, the fault text), the buttons that open settings, and the report.
A call without a user reads as a member. **Decision: owner.** No ruling on this is on record in `dev/programme/RULINGS.md`; it must be quoted here before a fixer is dispatched. Another answer changes that function and its test only.

**The report** prints what is on a list (`REPORT`: row, part, field, kind) and nothing else: numbers, and words of the program's own closed set; any other word prints as "other". Entity ids, room names, the fault text,
times, quiet and hot water hours and the away state are on no list. Limit: a low room temperature stays in the report, and may hint at an absence.

## 2. Measured on v12.0.0 (`spike/output.txt`)

| test | result |
|---|---|
| one sensor silent at a time from before the solve on, the others live: 72 solves over 23 houses | no Fine rests on the silent sensor |
| the figure in those solves | `plan_cold` 0.0, and `plan_dhw` 25.3 and 11.0 °C short: each Cannot tell. The 11.0 is 0.0 with the sensor alive |
| null: the same houses with every sensor live | `plan_cold` Fine (hot water only), `plan_dhw` Fine (heating only, a full tank) |
| every proof on a fresh coordinator: 43 proofs, 23 houses | none present; no Fine on the page |
| null: seven keys version 2 took for proofs | the test finds all seven |
| the set-up check with an empty history | "fits" five times, all from `same_sensor`; counted as nothing judged; Cannot tell |
| two zones on a combi store (layered, uniform, tank in tank), tank 38 °C, 48 °C needed | the known weakness is named; not in 11 other houses with a cold tank, nor with a warm one |
| 28 rows x 11 symptoms on six goldens; each proof taken away, 3919 removals | no row fails, no Fine in the goldens; none stays Fine |
| false alarms: the solved houses, a summer day, a cool night, a tank between two windows, a peak fee without a peak | none |
| seven planted private values, away on or off | none printed; the same report |
| six mutants: start reading ignored / a default as proof / settings-only rules counted / proof ignored / reading flag ignored / away listed | each makes its run fail |

The cold tanks in the two-zone houses are planted, not brought about; the weakness itself is taken from `RELEASE_NOTES.md`.

## 3. Owner of the change, and flow

`help_checks.py` (new, pure: the evidence tree, rows, `run`, `report`, `setup_record`) and `help_page.py` (new: gathers, looks up texts, `audience`, answers the action and the options step). Nothing else decides a result.
`troubleshoot(symptom, language, card_version)` reads and answers. No solve, no recorder, no device write; one pass takes under 0.3 ms here. A row that raises gives Cannot tell for itself alone.
Texts live once, in `strings.json` under `selector.help_check`: 158, plus names; five languages besides English.

New records, in memory and bounded: commands with reason and outcome (96), refusals (32), last answer per source (4), and of the last set-up check its time, its questions, and **how many comparisons were judged on readings and
how many could not be**. Rules that compare entries with entries (`SETTINGS_ONLY`) count as neither; a test derives that set by running every rule on an empty history. Open notices are read from Home Assistant's
own list and proved by the time of the first finished reading cycle. `notices` lists only those no row stands for.
`learned` needs no new key: it is Shown ("Learned from {n} samples. No lasting change has been reported."), because v12 publishes an alarm and no sign that it had anything to compare.

**Writes that must leave a note** (a walk test finds each `async_call`, `mqtt.publish` and `write_setpoint*`, and fails for one without): `pump_arbiter._write`, `_send_supply`;
`heat_curve.publish_ecl110_topics`, `_send`; `circulation._send`; `disinfection` `_write`; `pump_mode.write_mode`; `coordinator._valve_write_problem`, `_command_frequency`; the set-point fix in `repairs.py`;
and those that give a value back at a stop, a reload or a hand-back: `number_restore.py`, the `Restorer` of `pump_arbiter.py`, of `heat_curve.py` (entity, and MQTT `write_neutral`) and of `circulation.py`.

## 4. Order of building: each step reaches an owner

| step | the owner then has | files | about, lines |
|---|---|---|---|
| 1 | the page as text in the options menu, and the action, 13 rows: `run_pump`, `plan`, `sensors`, both reasons, `obeyed`, `pump`, `holds`, `your_choice`, `rooms`, `hot_water` with the known weakness, both floors | `help_checks.py`, `help_page.py`, `services.py`, `config_flow.py`, strings | 400 |
| 2 | 9 more rows (heat elsewhere, learned, set-up, starts, heater, valve, bacteria, saving, efficiency) and the report as text | `help_checks.py`, `help_page.py`, `setup_history.py`, strings | 270 |
| 3 | prices, forecast, notices | `link_log.py`, `open_meteo.py`, `coordinator.py`, strings | 160 |
| 4 | the last commands with their reason, and what was refused | `command_log.py`, `refusals.py`, `services.py`, the writers above, strings | 260 |

- That is 27 rows. The 28th, `versions`, compares the card with the program and ships with the card note; its model and texts stand here. No row is new. If one must go, `valve` goes first: it is never Look here and never Fine.
- Step 1 comes after the removal of the assistant. 2, 3 and 4 need only step 1 and follow one another, since all add rows. Lines are estimates, without translations.
- **Per-room (`design/r13-per-room-r5`).** Its part 2 and steps 3 and 4 here both touch `coordinator.py`: never at the same time, 3 and 4 recommended first. **The second to land** adds the note for the thermostat writes, and
  the walk test turns red if it does not. Its part 3 also changes `config_flow.py`; step 1 goes before it.
- Budgets: the structure ratchet passes at v12 with no headroom in `max_class_loc` and `module_excess_loc`. No line goes into the coordinator class without paying for itself there; no raise is asked for.

## 5. The known weakness of v12, and how it leaves

Text, Look here in `hot_water`, for two zones on a combi store while the tank is below what the plan needs:
**"This version runs short of hot water more often in houses like yours in cold weather. A repair is planned."**

**The group that ships the repair removes it.** The roster (`records/r13-rosters`) gives this weakness to **R12-OWNER-COMBI-LAYERED**; no round 13 group names it. If the planner gives the repair to another group, the
removal moves with it. In that group's pull request go: the part `known_weakness` in `hot_water`, its line in `REPORT`, its text in six languages, and part 3 of the test, which turns into "not named in any house". The
fact `one_store` stays, since the sentence on cooler rooms uses it. The pull request of step 1 writes this list into that group's brief when it merges (`dev/governance/rules/finding-propagation.md`).
If the repair ships before step 1, the part is never built.

## 6. Tests the fixer owes, and what lost

- `tests/help_checks.py`, failing first: section 2 as it stands, `spike/houses.py` with it. Mutation targets: the proof check in `run`, `start_read`, `SETTINGS_ONLY`, `reading_ok`, the `REPORT` lookup, `audience`, the result order.
- `tests/entities.py`: a part without a text in any language fails, and the reverse. `tests/golden/config_flow.json` moves in step 1, claimed in `tests/golden/claimed_drift.txt`. No solver golden moves.
- Lost: *a published count of judged days for `learned`* (a new key and lines in the coordinator, for a Fine that changes nothing the owner does). *A shortfall from a calculated start as Look here* (false for the full tank).
  *A proof checked in each row* (five rows forgot it). *Forbidden words in the report* (it misses the next name). *Judging a plan below the floor with no limit in force* (the program gives no verdict).

## 7. Limits

The solved houses are built from settings and one winter night, not from running homes. `heat_curve` over MQTT gives no answer that can be read: Shown, never Fine. With a dead sensor the program's own repair notice may still show
the calculated shortfall; the page says it is not certain. `D` keys were held to `payload.py` or a solved payload. `C.*` are facts `help_page.gather` takes from the coordinator and settings (`spike/gather.py` shows from where),
`V.*` module views, `R.*` the new records, `H.*` sensor readings.

## 8. The table

Generated by `spike/table.py` from the running rows. A text under two results depends on the symptom or on whether the reading was proved.

| symptoms | row | reads | a Fine is proved by | result and text |
|---|---|---|---|---|
| ABDEFGJK | Does the program run the pump (`run_pump`) | `C.answers`, `C.paths`, `D.mode`, `D.plan_stale` | `C.answers.*` | **Look here:** The mode is Off: the program plans nothing and sends nothing. Choose another mode. / No: the pump follows its own controls, and the plan saves nothing until a way to command the pump is chosen. Only watched: {watched}. Commanded beside the pump: {others}. / Not now: the plan is too old to follow.<br>**Cannot tell:** The settings could not be read. / {path} is set up and does not answer.<br>**Shown:** {path} is sent, and gives no answer that can be read.<br>**Fine:** Yes, through {path}. |
| ABDFIK | The plan: age, success, length (`plan`) | `C.failures`, `D.mode`, `D.optimization_status`, `D.plan_age_minutes`, `D.plan_shortened`, `D.plan_stale`, `R.since` | `D.plan_age_minutes` | **Look here:** The last calculation failed, {n} in a row. The download holds the cause. / Made {age} min ago, older than it may be. The program sends nothing from it. / Shortened: this device did not finish the full length in time.<br>**Cannot tell:** No plan has been made since the start at {since}. The first can take some minutes.<br>**Shown:** Made {age} min ago; the calculation stopped before its best answer.<br>**Fine:** Made {age} min ago, full length.<br>**Not in this house:** No plan is made in mode {mode}. |
| EFGIK | Electricity prices (`prices`) | `C.price_outage`, `D.price_known_steps`, `D.prices_available`, `R.links` | `R.links.price.last` | **Look here:** No prices are there. / {n} attempts have failed. The plan uses the last known prices. / {n} attempts have failed since {since}: {error}.<br>**Cannot tell:** No prices are there. / Not kept yet since the start. / No answer since the start.<br>**Fine:** Known for the next {hours} h. Last answer {last}. |
| ABEIK | Weather and sun forecast (`forecast`) | `D.solar_source`, `D.weather_forecast_available`, `D.weather_forecast_stale_hours`, `R.links` | `R.links.sun.last`, `R.links.weather.last` | **Look here:** {hours} h old. The plan uses the old one. / {source}: {n} attempts have failed since {since}: {error}.<br>**Cannot tell:** Not kept yet since the start. / No answer since the start; the plan assumes today's weather goes on.<br>**Fine:** Reaches {hours} h ahead. Last answer {last}. / The solar forecast answered {last}. |
| ABCDEFIK | Sensors the program reads (`sensors`) | `D.input_health`, `D.input_problems`, `H.*` | `H.*.ok` | **Look here:** {role}: {problem}, last value {age} min ago.<br>**Cannot tell:** Not read since the start. / {role} does not answer.<br>**Shown:** {role} reports only changes and has said nothing for long.<br>**Fine:** No problem seen in {n}.<br>**Not in this house:** No sensor is set up. |
| ABEFGK | Reason for heating now, or not (`why_heat`) | `D.current_action.space_reason`, `D.dhw_next_window_in_hours` | never Fine | **Cannot tell:** No plan yet.<br>**Shown:** {reason} |
| DEFGK | Reason and next heating of the water (`why_water`) | `D.current_action.dhw_reason`, `D.dhw_next_window_in_hours` | never Fine | **Cannot tell:** No plan yet.<br>**Shown:** {reason}. Next hot water hours in {hours} h.<br>**Not in this house:** No hot water tank is set up. |
| FGHJK | Last commands, each with its reason (`commands`) | `C.paths`, `R.commands`, `R.since` | never Fine | **Cannot tell:** Not kept yet since the start.<br>**Shown:** {at} {slot} {value}: {reason}. {outcome} / None sent since the start at {since}.<br>**Not in this house:** The program only plans; it sends the pump nothing. |
| ABDFGJK | Does the pump do what it is told (`obeyed`) | `C.dhw_start`, `C.paths`, `V.pump_duty.ledger.steps` | `V.pump_duty.ledger.steps` | **Look here:** No: it did not hold {slots}, twice in a row. Look for a setting in the pump, or another app, that stands above the program.<br>**Cannot tell:** Not checked: pump control is off, and only it compares the pump with the plan. / The pump reports nothing that shows it. A power or status sensor would.<br>**Shown:** Not in {n} of {m} steps. Last: {last}. The pump starts heating water by itself only below {start} °C.<br>**Fine:** Yes, in {n} of the last {m} steps.<br>**Not in this house:** The program only plans; it sends the pump nothing. |
| ABDFK | The pump itself (`pump`) | `C.fault_text`, `C.mode_live`, `C.mode_sensor`, `D.heat_pump_signals`, `H.heat_pump_fault_entity`, `H.heat_pump_online_entity` | `C.mode_live`, `D.heat_pump_signals.fault`, `D.heat_pump_signals.online`, `H.heat_pump_fault_entity.ok`, `H.heat_pump_online_entity.ok` | **Look here:** Not connected. Check its power and its network. / It reports a fault. / It is set to cooling. / Its own mode has heating off. / Its own mode has hot water off.<br>**Cannot tell:** The {sensor} sensor does not answer. / Its mode cannot be read.<br>**Fine:** Connected. / No fault. / Its mode allows it.<br>**Not in this house:** No connection, fault or mode sensor is set up. |
| ABDEFG | What holds the pump back, or on (`holds`) | `C.quiet`, `C.quiet_set`, `C.switch`, `D.billed_peak_kw`, `D.peak_guard_suppressing`, `D.peak_tariff_enabled`, `D.power_headroom`, `V.early_cutoff`, `V.fault_hold`, `V.frost_hold.reading_c` | `V.frost_hold.reading_c` | **Look here:** Kept on: it is cold outside, and a pump without power cannot protect itself. / Kept on to protect it: the outdoor sensor does not answer. / Commands wait until the fault is gone. / Stopped early: the room is warmer than planned. / Quiet hours now ({kind}). / Held back, to stay under {limit} kW.<br>**Cannot tell:** Frost cannot be judged: no outdoor temperature. / The limit is {limit} kW. No meter shows what is used.<br>**Shown:** Kept on: it is cold outside, and a pump without power cannot protect itself. / Kept on to protect it: the outdoor sensor does not answer. / Quiet hours are set, not now. / No peak is counted yet this month, so no peak limit is known. / {kw} of {limit} kW are free. / The peak that counts this month is {kw} kW.<br>**Fine:** Not kept on for frost.<br>**Not in this house:** No quiet hours, power limit or frost protection is set up. |
| ABDEFGJK | What you have set above the plan (`your_choice`) | `C.away_kind`, `D.away_active`, `D.current_action`, `D.manual_plan`, `D.plan_age_minutes`, `D.system_identification.phase`, `R.since` | `D.plan_age_minutes` | **Look here:** Away is on, set by {kind}: the house is kept cooler. / Your own plan is in force until {until}. / You asked for: {what}. / A test of the house runs or waits ({phase}).<br>**Cannot tell:** No plan yet.<br>**Shown:** Away is off. / No plan of your own is in force. / No extra heat and no block is in force. / No test of the house runs or waits.<br>**Fine:** Away is off. / No plan of your own is in force. / No extra heat and no block is in force. / No test of the house runs or waits. |
| ABEF | Heat from elsewhere (`other_heat`) | `C.detect`, `D.external_heat`, `D.external_heat_suppressing`, `D.hybrid_source`, `H.external_heat_entity.ok` | `D.external_heat.dhw_rise_c_per_h` | **Look here:** Heat from a stove is seen since {since}: the pump waits. The switch for it lifts this.<br>**Cannot tell:** No tank reading to see it by.<br>**Shown:** Heat from a stove is seen, and you chose to heat anyway. / The second heat source is part of the plan.<br>**Fine:** No other heat is seen now.<br>**Not in this house:** No stove detection and no second heat source is set up. |
| ABC | Rooms now (`rooms`) | `C.room_floor`, `D.comfort_temp_day`, `D.lower_floor_temperature`, `D.reading_ok.lower_floor_temperature`, `D.reading_ok.upper_floor_temperature`, `D.rooms`, `D.two_zone_enabled`, `D.upper_floor_temperature`, `H.indoor_temp_entity` | never Fine | **Look here:** {zone}: {c} °C, below the lowest allowed at this hour, {lo} °C. / {c} °C, the average of the rooms; the house sensor does not answer.<br>**Cannot tell:** No room sensor is set up; the program calculates the temperature. / The room sensor does not answer.<br>**Shown:** {zone}: {c} °C, wanted {wanted} °C by day. / {c} °C, the average of the rooms; the house sensor does not answer. / Room {n}: {c} °C, wanted {wanted} °C. |
| ABE | What was learned (`learned`) | `D.house_heat_loss_learned`, `D.house_heat_loss_samples`, `D.insight.model_restart.drift_alarm`, `D.learner_freeze_reason`, `D.learners_frozen` | never Fine | **Look here:** The house no longer behaves as learned. The settings menu offers to learn it anew.<br>**Shown:** Learning is paused: {reason}. The plan uses what was learned before. / Learned from {n} samples. No lasting change has been reported. / Still learning: {n} samples so far. |
| DF | Hot water now (`hot_water`) | `C.dhw_start`, `C.one_store`, `D.dhw_draw_stats`, `D.dhw_mixed.shower_minutes`, `D.dhw_temperature`, `D.predictive_info.dhw_required_temperature_now`, `D.reading_ok.dhw_temperature`, `D.two_zone_enabled`, `H.dhw_temp_entity` | never Fine | **Look here:** {c} °C, below the {need} °C the plan needs now. / This version runs short of hot water more often in houses like yours in cold weather. A repair is planned.<br>**Cannot tell:** The tank sensor does not answer. / No tank sensor is set up; the program calculates the temperature.<br>**Shown:** {c} °C, about {minutes} min of shower. / The pump starts heating water by itself only below {start} °C. / The largest usual use is {kwh} kWh.<br>**Not in this house:** No hot water tank is set up. |
| ABCDEJ | Set-up (`setup`) | `C.unanswered`, `R.setup_check.at`, `R.setup_check.judged` | `R.setup_check.at`, `R.setup_check.judged` | **Look here:** {rule}. The set-up check page shows it.<br>**Cannot tell:** The check has not run since the start. / The check ran at {at}, but there are too few readings yet to compare.<br>**Shown:** {n} set-up questions are not answered; the program assumed the rest.<br>**Fine:** The check of {at} found nothing in {n} comparisons with your readings; {open} could not be made. |
| AC | Does the plan keep the lowest room temperature (`plan_cold`) | `C.low_room`, `C.low_room_floor`, `C.notice_above_k`, `C.one_store`, `C.zone_groups`, `D.mode`, `D.plan_age_minutes`, `D.predictive_info.power_cap_breach_c`, `D.reading_ok.lower_floor_temperature`, `D.reading_ok.upper_floor_temperature`, `D.rooms.average`, `D.two_zone_enabled` | `D.predictive_info.power_cap_breach_c`, `D.reading_ok.upper_floor_temperature` (with two zones also `D.reading_ok.lower_floor_temperature`; without the house sensor `D.rooms.average`) | **Look here:** No: up to {gap} °C below it, because of {causes}.<br>**Cannot tell:** No plan yet. / It may fall up to {gap} °C below, because of {causes}. This is not certain: the plan started from a calculated room temperature. / Not judged: the program does not say which of your zone groups were read. / The plan started from a calculated temperature: a room sensor does not answer or is not set up.<br>**Shown:** No limit holds the pump back in this plan. Where it comes nearest your limit it is {low} °C, and the lowest allowed at that hour is {lo} °C. / No: up to {gap} °C below it, because of {causes}. / With a combi tank the rooms are planned a little cooler than before version 12. To change that, raise "Coldest acceptable temperature" or lower "Allowed drop below the minimum at night".<br>**Fine:** Yes, at every step, though a limit is in force. |
| D | Does the plan keep the lowest hot water temperature (`plan_dhw`) | `C.low_tank`, `C.low_tank_floor`, `C.notice_above_k`, `D.dhw_enabled`, `D.mode`, `D.plan_age_minutes`, `D.predictive_info.dhw_floor_breach_c`, `D.reading_ok.dhw_temperature` | `D.predictive_info.dhw_floor_breach_c`, `D.reading_ok.dhw_temperature` | **Look here:** No: up to {gap} °C below it, because of {causes}.<br>**Cannot tell:** No plan yet. / It may fall up to {gap} °C below, because of {causes}. This is not certain: the plan started from a calculated tank temperature. / The plan started from a calculated temperature: the tank sensor does not answer or is not set up.<br>**Shown:** No limit holds the pump back in this plan. The tank's lowest point is {low} °C; outside your hot water hours it may fall to {lo} °C. / No: up to {gap} °C below it, because of {causes}.<br>**Fine:** Yes, at every step, though a limit is in force.<br>**Not in this house:** No hot water tank is set up. |
| EGH | Starts of the compressor (`starts`) | `C.switch_price_learned`, `D.compressor_starts`, `D.dhw_enabled`, `D.insight.compressor_starts.month`, `D.insight.compressor_starts.wear_price_per_start`, `D.optimization_status` | never Fine | **Shown:** {n} this month. / {n} in the plan ahead. / The plan counts a start as free, so it may start often. The price of a new compressor in the settings changes that. / What it costs to go from hot water to heating is not learned yet, and counts as nothing. |
| E | Electric heater in the pump (`electric`) | `D.heat_pump_signals`, `H.heat_pump_backup_heater_entity`, `H.heat_pump_dhw_booster_entity` | never Fine | **Look here:** {sensor} is on now. It uses more electricity for the same heat.<br>**Cannot tell:** The {sensor} sensor does not answer.<br>**Shown:** {sensor} is off now.<br>**Not in this house:** No sensor for it is set up. |
| ABC | Mixing valve (`valve`) | `D.mixing_valve_mode`, `D.plan_age_minutes`, `D.valve_target_recommendation` | never Fine | **Cannot tell:** No plan yet.<br>**Shown:** Set to {c} °C, best now {best} °C.<br>**Not in this house:** No mixing valve is set up. |
| DEG | Heating against bacteria (`bacteria`) | `D.dhw_disinfection_switch`, `D.dhw_legionella_due_in_hours`, `D.dhw_legionella_enabled`, `D.dhw_legionella_last_confirmed` | `D.dhw_legionella_due_in_hours`, `D.dhw_legionella_last_confirmed` | **Look here:** The switch for it did not do what it was told. / Overdue by {hours} h.<br>**Cannot tell:** It has not been seen to finish yet.<br>**Fine:** Done. Next in {hours} h.<br>**Not in this house:** No hot water tank is set up. / It is switched off, or the pump does it by itself. |
| E | Saving this month (`saving`) | `D.savings_months` | never Fine | **Cannot tell:** Nothing is counted yet this month.<br>**Shown:** {sek} so far, {pct} %. |
| E | Heat for each kWh of electricity (`efficiency`) | `D.cop_health.alarm`, `D.cop_health.watched_buckets`, `D.cop_observability`, `D.cop_refusal`, `D.measured_cop`, `D.measured_cop_at` | `D.cop_health.watched_buckets`, `D.measured_cop`, `D.measured_cop_at` | **Look here:** Lower than before in the same weather. Look at filter, outdoor unit and refrigerant.<br>**Cannot tell:** Not measured: {refusal}.<br>**Shown:** {cop}, measured {at}. Too little so far to compare.<br>**Fine:** {cop}, as before in the same weather.<br>**Not in this house:** No electricity meter for the pump is set up. |
| ABCDEFGHIJK | Other open notices (`notices`) | `R.notices.at`, `R.notices.open` | `R.notices.at` | **Look here:** {key}. It stands under Repairs in Home Assistant.<br>**Cannot tell:** Not kept yet since the start.<br>**Fine:** None. |
| JK | What was refused (`refused`) | `R.refused`, `R.since` | never Fine | **Look here:** {action}: {reason}.<br>**Cannot tell:** Not kept yet since the start.<br>**Shown:** Nothing since the start at {since}. What came before is not kept. |
| JK | Card and program fit (`versions`) | `C.card`, `C.program` | `C.card` | **Look here:** The card is {card}, the program {program}. Reload the page, or restart the app.<br>**Fine:** Both are {program}.<br>**Not in this house:** Opened from the settings menu, not from the card. |
