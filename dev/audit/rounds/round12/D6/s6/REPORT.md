# D6-s6, round 12: German UI text and 22 Python files against the code

Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Scope: the 23 files of files.txt, all units.

## Method

`text_ledger.py units` lists 3714 units. LEDGER.tsv rows each one; a claim row holds a check expression that is true of the code when the sentence is true. `run_ledger.py` runs every check in its own process and compares the result with the row. The 1082 label units are checked by `label_keys.py`. False rows that matter were then driven through production code by the harnesses below. Sentences were judged from code, not comments.

| | count |
|---|---|
| units | 3714 |
| claims | 3449 |
| true | 3281 |
| false or stale | 133 |
| unverifiable | 35 |
| no claim | 265 |

## Findings

### D6-s6-01 (high) Fuse guard plans the house below its comfort floor and no entity says so, though the text promises it

With the fuse guard on, a cap that takes the planned room 5.33 °C under the comfort floor is named by 0 of 84 entities, 0 notices and 0 events, while the option text says the plan reports it on its sensors instead of silently going cold.

optimizer.py writes predictive_info["power_cap_breach_c"] for the live plan; sensor.py, binary_sensor.py, climate.py, issues.py and the card never read it. Only the planned temperature series and an idle_fuse reason (cap at zero) hint at it.

- Number: 0 entities naming a 5.33 degC breach: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/fuse_breach_surface.py`
- Perturbation: --publish: one sensor's extra_state_attributes returns the key (in memory) -> 1
- Null control: breach absent with the guard off (planned minimum 18.68 °C) (the same solve without the guard)
- Files: `translations/de.json`, `optimizer.py`, `sensor.py`
- Fix scope: Publish the shortfall (attribute and a notice) or withdraw the sentence in every language

### D6-s6-02 (high) A stale plan leaves the heat curve displaced; the text says the pump is back on its own curve

When the plan goes stale, 3 of 3 heat-curve outputs (offset entity, persistent entity, ECL110 topic) keep the last displacement, while the repair text solve_failures and the coordinator log say the pump is handed back to its own heating curve.

heat_curve.py registers both consumers with cooling=True and no stale=True, so off_restore.async_cycle(stale=True) skips them; the cycle then returns before any new displacement is sent.

- Number: 3 outputs left displaced of 3: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/stale_plan_curve.py`
- Perturbation: --stale: both heat_curve consumers registered stale=True in memory -> 0
- Null control: 0 (the Off path restores all three)
- Files: `heat_curve.py`, `coordinator.py`, `translations/de.json`
- Fix scope: Decide whether a stale plan restores the curve; then register the consumers stale=True or correct the text and the log

### D6-s6-03 (medium) Repair notices that say they clear by themselves stay after the reload that fixing the cause needs

In the price and hot-water groups 14 of 15 cells keep the notice after an option change or a reload with the cause gone, and 0 without a reload. Nine notices do so in all: price feed, unreadable mode, off-step, blocked and overdue disinfection, failed disinfection write, cooling, kept cooling and ignored writes, with their variants; they are not persistent, so they last until Home Assistant restarts.

The clearing call sits behind a memory of this coordinator instance having raised the notice (_tibber_outage_cycles, _pump_mode_expired_notice, OffStepNotice signature and the like). Saving an option reloads the entry, the new instance starts without that memory, and unload deletes nothing.

- Number: 14 notice cells left of 15: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/exec_reload_notice.py price1 dhw1`
- Perturbation: --clear: the healthy path clears unconditionally (gates patched in memory) -> 0
- Null control: 0 (the same recovery without a reload)
- Files: `coordinator.py`, `translations/de.json`
- Fix scope: Clear unconditionally on the healthy path, as setpoint_check.ConfigNotices does

### D6-s6-04 (medium) Assigning the supply temperature sensor changes the hot-water plan; the text says it only records

Assigning only the supply temperature sensor, with "price the supply temperature lift" off, lowers the planned hot-water COP in 10 of 10 cells, by 10.7 to 23.9 %, while the option text says plans and costs change only when that option is on.

charge_offset_priors gives a 10 K hot-water (5 K space) charging offset as soon as the sensor is assigned; marginal_cop applies it without reading flow_curve_cop. The offsets are newer than the sentence.

- Number: 10 cells moved of 10: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/supply_sensor_effect.py`
- Perturbation: --no-prior: the two charge-offset priors set to 0 in memory -> 0
- Files: `translations/de.json`, `flow_lift.py`, `thermal_model.py`
- Fix scope: Say what the sensor now prices (hot-water and tank charging) in every language, or gate the prior

### D6-s6-05 (medium) Plan narrative names solar cover and coming cold the plan does not contain

The narrative told 18.0 kWh as covered by solar surplus where the surplus could cover 0.9 kWh, and 6.0 kWh as pre-heating before colder weather with a constant outdoor temperature and the wind falling afterwards; all six languages say it.

classify_space_steps gives solar_surplus to any heated step with surplus above 1e-6 kW and group_by_reason books the whole draw at spot price; preheat_weather is given to the windy step itself from a wind and rain factor, with no look ahead and no temperature.

- Number: 17.1 kWh told as solar beyond the surplus: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/narrative_claims.py`
- Perturbation: --exact: surplus and wind inputs removed, so neither branch fires -> 0
- Null control: 0 (no surplus, no wind: neither sentence appears)
- Files: `narrative.py`, `optimizer.py`
- Fix scope: Book the covered share only, and reword or re-gate the weather reason

### D6-s6-06 (medium) Texts give steps that turn a feature on, or a rule syntax, that the code then refuses

Six documented steps do nothing or are refused: the two-tank model in a one-zone house with probe and valve, hot-water planning from saving a window when hot water is stored off, three of seven zone values under Automatic, and fee rules written one per line.

two_tank_modelled also needs two zones; dhw_enabled_from_config lets a stored False win; TWO_ZONE_FIELDS holds four of the seven keys; parse_rules turns a newline into a comma, and a comma between digits is a decimal comma, so "= 0.1" above "06:00-22:00 = 0.25" is an invalid rule.

- Number: 6 documented steps refused: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/conditions.py`
- Perturbation: --edit: grid_fee.parse_rules separates lines with a spaced comma (in memory) -> 5
- Null control: 0 (the same steps with the unstated condition met)
- Files: `translations/de.json`, `grid_fee.py`, `thermal_model.py`
- Fix scope: Fix the newline separator; name the missing condition in the other texts

### D6-s6-07 (medium) The hot-water set-point repair says it writes 60 °C and writes the entity maximum, then clears

For a set-point entity with maximum 55 °C and a 60 °C disinfection temperature the repair dialog says it writes at least 60 °C, writes 55 °C and the notice clears.

The placeholder is the unbounded floor; the written value is bounded by the entity grid and the tank maximum.

- Number: 5 degC below the stated value (max55): `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/exec_setpoint.py`
- Perturbation: entity maximum 70 instead of 55 (the null_max70 arm) -> 0
- Null control: 0 (null_max70: writes 60)
- Files: `translations/de.json`, `setpoint_check.py`
- Fix scope: Show the bounded value, and say so when the pump cannot reach the configured temperature

### D6-s6-08 (low) Texts state one-minute and five-minute retries that follow the 30-minute cycle on many installs

During a fault hold a pump switched off by hand came back on after 27 minutes, or never within 72, not within a minute; the heating mode is rewritten every 30 minutes, not every 5, without a power switch or with no heat planned.

The minute tick writes the supply only on a step change or a held write, and exists only with a power switch; everything else waits for the coordinator cycle.

- Number: 27 min from manual off to on: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/exec_fault.py`
- Perturbation: with_const.py DEFAULT_OPTIMIZATION_INTERVAL=15 exec_fault.py -> 12
- Files: `translations/de.json`
- Fix scope: State the cycle, or run the retry on the tick on every install

### D6-s6-09 (low) Duty Off and Observe texts say the mode is never written; it is with No cooling circuit on

With duty control on Observe and No cooling circuit on, the mode entity got 13 writes in 60 minutes, while three texts say Off and Observe never write it and the entity is read-only except under Control.

supply_hold.return_heating does not read the duty mode.

- Number: 13 mode writes in 60 min (switch_heat_observe): `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/exec_return.py`
- Perturbation: the pump mode select reads Heating (null_select_heating arm) -> 0
- Files: `translations/de.json`
- Fix scope: Name the No cooling circuit exception in the three texts

### D6-s6-10 (low) German texts send the user to controls and sensors under names no label has

Six German sentences name a control, option or sensor by a name that no German label carries, so the field cannot be found by it or by the settings search.

The labels were translated separately from the sentences that cite them.

- Number: 6 cited names without a label: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/german_names.py`
- Perturbation: --rename: the cited names exist as labels (in memory) -> 0
- Null control: 0 (the six labels meant all exist)
- Files: `translations/de.json`
- Fix scope: Use the label text in the six sentences

### D6-s6-11 (low) Narrative renders the comfort floor as the physical floor in Swedish, Norwegian, Danish and Finnish

Seven narrative templates say the plan lifted, or is above, the building's floor (golvet, gulvet, lattian) where the reason is the minimum-temperature limit.

A word-for-word translation of "floor".

- Number: 7 templates of 12: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/floor_words.py`
- Perturbation: --fix: the noun replaced in memory -> 0
- Null control: 0 (English and German)
- Files: `narrative.py`
- Fix scope: Use the limit word each language already uses elsewhere (German Untergrenze)

### D6-s6-12 (low) The disinfection switch state the text places on the hot-water sensor is on no entity

The text says Observe shows the switch state in the hot-water sensor's attributes; 0 of 84 entities change when the switch flips, nor does the diagnostics download carry it.

The coordinator payload has dhw_disinfection_switch; no platform reads it.

- Number: 0 entities changing on a flip: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/disinfection_switch_surface.py`
- Perturbation: --publish: the hot-water temperature sensor returns the block (in memory) -> 1
- Null control: 2 (payload keys that change on the same flip)
- Files: `translations/de.json`, `sensor.py`
- Fix scope: Publish the block on the hot-water sensor or correct the text

### D6-s6-13 (low) Other German UI sentences the code refutes (ledger)

92 German units are refuted by their executed check; those not covered by the findings above are listed in REPORT.md with what the code does.

Sentences kept while the code moved, or true only at default settings.

- Number: 92 refuted de.json units: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/run_ledger.py`
- Perturbation: run_ledger.py --edit SOLAR_APERTURE_MIN=0.3334 -> 90
- Files: `translations/de.json`
- Fix scope: Correct each listed sentence, in every language that repeats it

### D6-s6-14 (low) Log, error and settings strings that state a cause or consequence the code path does not have

21 Python literals of six modules are refuted: nine in coordinator.py, two each in dhw_planner.py and entry_config.py, one each in off_restore.py and optimizer.py, and the six-language preset warning in config_flow.py.

Each message was written for one path and is emitted on others; examples are in REPORT.md.

- Number: 21 refuted units outside narrative.py and de.json: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/run_ledger.py`
- Perturbation: run_ledger.py --edit DEFAULT_MAIN_FUSE_A=16 -> 20
- Files: `coordinator.py`, `config_flow.py`, `dhw_planner.py`, `entry_config.py`, `off_restore.py`, `optimizer.py`
- Fix scope: Correct each message

### Rows of the German ledger finding

| key | sentence starts | what the code does |
|---|---|---|
| `config/step/user/data_description/tibber_token` | Wird verwendet, um deine stündlichen Strompreise abzufragen. | The Tibber fetch asks for QUARTER_HOURLY prices first; the hourly query is only a fallback when that reply cannot be parsed. EN says 'hourly' too. |
| `config/step/temperature/data_description/max_temperature` | Gleich bepreist wie das Minimum und bei allen realen Preisen genauso verbindlich. | The maximum is priced more weakly than the minimum: overshoot pays only weight*5*K^2, undershoot pays weight*10*K^2 plus a linear weight*2.0*K term (_COMFORT_FLOOR_L1); two-zone likewise. EN says the same wrong thing. |
| `config/step/quick_setup/data_description/wood_furnace` | Ein erfasst den Kessel und seine Holzeinstellungen. | The wood_furnace answer only writes wood_furnace_enabled; no wood settings (type, packing, price, efficiency) are recorded. |
| `config/step/device_prefill/data_description/dhw_setpoint` | Gelesen aus dem Register für den normalen Warmwasser-Sollwert der Pumpe (0194H), mal 0,1. | For a tuya_heat_pump device the DHW setpoint is read from the DHWSET number at scale 1.0, not from register 0194H times 0.1 (only the GCHV package path is x0.1). |
| `config/error/prefill_device_unreadable` | Seine Integration hat hier noch keine Zuordnung, oder keine seiner Entitäten enthält einen Wert. | The same error shows for a mapped, readable device when everything it offers is already set (e.g. slots picked on the sensors step) or does not fit a field. |
| `options/step/entities/sections/credentials/data_description/tibber_token` | Dient zum Lesen deiner stündlichen Strompreise. | Tibber prices are requested at quarter-hour resolution (priceInfo(resolution: QUARTER_HOURLY)) first; the hourly query is only the fallback. (English says hourly too.) |
| `options/step/entities/sections/indoor/data_description/space_setpoint_power_feedback` | Aus schreibt das Eingangswasser plus den Hub. | With the option off the open-loop target follows the planned level: interpolated between inlet+lift (at the modulation floor) and the heating ceiling (55 °C at full power); e.g. mid-band with floor 35 writes 45 °C. Inlet+lift only at the floor level. (English says the same.) |
| `options/step/entities/sections/indoor/data_description/space_setpoint_low_limit_entity` | Damit sendet Geplanter Leistung über die gemessene Aufnahme folgen nie einen Wert darunter, statt die Grenze e | The low limit bounds only the loop's moved target (_feedback_bounds). During the 5-minute start hold (and on a stop or missing inlet) _feedback returns the open-loop base unbounded by the sensor, so a value below it can be sent. |
| `options/step/entities/sections/indoor/data_description/space_setpoint_low_limit_entity` | Nur von dieser Option verwendet; leer ändert sich nichts. | The frost hold also reads the low-limit sensor: _hold_floor_c raises the held space set-point to it. (English says 'by that option alone' too.) |
| `options/step/comfort/sections/band/data_description/max_temperature` | Wird wie das Minimum bepreist und ist bei jedem realen Preis ebenso fest. | The maximum is priced more weakly: undershoot costs 10·x² plus a linear 2.0·x exact penalty (_COMFORT_FLOOR_L1), overshoot only 5·x² with no linear term. (English says the same.) |
| `options/step/building/sections/circulation/data_description/space_circulation_pump_entity` | Wenn gesetzt, wird die Pumpe nur in Zeitfenstern pausiert, die nachweislich im Leerlauf und warm sind – sie lä | The pause rails read only the house temperature (indoor sensor, else the mean of the room list) and, two-zone, the two floors; an individual room near or below its floor does not keep the pump running. Other rails (planned heat now/next, curve driven, outdoor < 0 or unknown) hold. |
| `options/step/tuning/sections/risk/data_description/price_tiles_enabled` | Nach jeder planmäßigen Optimierung wird eine Was-wäre-wenn-Kachel bepreist – der Komfortplan ein Grad niedrige | The degree and power-cap specifics hold, but not every scheduled optimization prices a tile: the power-cap tile's turn is skipped until 6 h (STEADY_REFRESH_HOURS) have passed, and also when the background what-if slot is busy. |
| `options/step/quick_setup/data_description/wood_furnace` | Ein erfasst den Ofen und seine Holzeinstellungen. | Answering yes writes only wood_furnace_enabled=True; no wood setting (type, packing, efficiency, price) is recorded, the shipped defaults stay unstored. |
| `options/step/learning/data_description/system_identification_enabled` | Der Maximaltest und der Durchlauf fahren die Wärmepumpe bis zu zweieinhalb Stunden an die Enden ihres Leistung | The probe holds hot water off, but a power sweep stands down for any pass where the tank is below the pump's hot-water start temperature and serves hot water (_experiment_duty returns 'dhw'). Duration bound 2.5 h (5 x 30 min) is right. |
| `options/step/entities_pump/data_description/pump_duty_mode` | Steuern schreibt den oben gewählten Betriebsmodus (nur Warmwasser bei reinen Warmwasserschritten, nur Heizen b | For a Return-temperature set-point the plan-not-in-charge hold (and the no-reading floor) is 30 °C or curve minus 5, not 35 °C. Also a space boost writes the set-point entity's own maximum (up to 70 °C), not a target following planned power up to 55 °C (pump_arbiter.py:784-807). |
| `options/step/entities_pump/data_description/heat_pump_fault_text_entities` | Jeder andere Text als OK, normal oder ein Ruhe-Wort wird als Code gespeichert, gleich welche Entität es ist, d | Besides OK/normal/idle words, activity words (running, heating, heat, active, stopped), 'none', 'no fault', '', and every false word (off, no, closed, offline, disconnected, clear, ...) count as healthy and are not recorded. |
| `options/step/entities_pump/data_description/heat_pump_backup_heater_entity` | Die Wärme zählt weiterhin: Sie ist echte Wärme im Haus, und die Hauslernmodelle laufen weiter. | With a heat pump power entity configured, _interval_space_power returns None while the backup heater is on, so the house heat-loss learner skips those intervals (slab estimate likewise gets no metered draw, coordinator.py:1193). Learners keep running only without a power entity. |
| `options/step/hot_water_tank/sections/disinfection/data_description/dhw_elastic_legionella_enabled` | Erlaubt der Legionellenschaltung, ein bis zwei Tage früher zu laufen, wenn Strom ungewöhnlich günstig ist, sta | Early running is allowed any time after „min interval“ days (1-14, default 5) with a regular interval of 1-30 days (default 7); only at the defaults is it 1-2 days. E.g. interval 14 allows 9 days early. |
| `options/step/grid_fees/data_description/dso_product` | Die Auswahl eines Produkts schreibt Netzentgeltregeln und Felder für den Spitzentarif, die du weiterhin bearbe | Selecting a product sets the rules, mode 'rules' and peak tariff on, but the catalog is re-applied on every save of the grid fees page while the product stays selected, so edits to the fee rules or mode there are overwritten (peak fields edited on the grid page are overwritten at the next grid-fees save). Editable only after setting the product back to none. |
| `options/step/learning_features/sections/weather/data_description/outage_recovery_enabled` | Ist dies aktiviert, öffnet eine lange Lücke bei den Aktualisierungen ein zweistündiges Wiederanlauffenster, in | The 2 h window and 45 min hot-water delay are right, but the capacity threshold is only forced to 0 when it is infinite (no monthly peak recorded yet). With peaks already recorded the threshold is unchanged, so the charge is not priced from the first kW. |
| `options/step/learning_features/sections/model/data_description/internal_gains_learning_enabled` | Dies lernt ein Stundenprofil aus Vorhersagefehlern in den dunklen Stunden, sanft an den konfigurierten Wert ge | It learns an hourly profile from dark-interval errors, but there is no pull toward the configured value any more (removed, D2-s3-11): each hour only starts there and is clipped to 0..3x the constant, so it can rewrite it. |
| `options/step/learning_features/sections/model/data_description/solar_aperture_learning_enabled` | Dies vergleicht Vorhersagen für sonnige Stunden mit dem tatsächlichen Verlauf und skaliert den solaren Wärmeei | The learned scale is clipped to 0.3..2.0 times the configured value: the lower bound is three tenths, not a third. |
| `options/step/factory_reset/description` | Deine Sensoren und anderen zugewiesenen Entitäten, die Zonen und Heizflächen, der Warmwasserspeicher, die Vent | Not all assigned entities are kept: a settings reset drops the fault-text entity list (heat_pump_fault_text_entities). Not all learned values are forgotten: the room heat source's learned surface coefficient and decay time live in their own store, which neither the learned-values reset nor _FACTORY_VOID touches. |
| `options/error/prefill_device_unreadable` | Lass das Gerät leer, um das Vorbefüllen zu überspringen und die Einrichtung fortzusetzen; der Weg über das Mod | This key (options/error) is shown on the options page's own pre-fill form. There, leaving the device empty does not skip anything or continue setup: it reads the Modbus package under the prefix field (default hp). The sentence's 'you are on the options page' route is the page already open. |
| `issues/solve_failures/description` | Die üblichen Verdächtigen sind eine verlorene Preis- oder Wetterverbindung oder ein Fehler des Solvers selbst  | Neither produces failed optimisation runs: a weather fetch failure is recorded and planning falls back to current conditions; a lost price feed either bridges on published prices or raises UpdateFailed/returns 'no_prices' before the solve, none of which increments _solve_failures. |
| `issues/dhw_disinfection_write_failed/description` | Der Legionellenzyklus wollte {entity_id} setzen, und Home Assistant hat den Aufruf abgelehnt, sodass das Desin | The notice is raised also when Home Assistant accepts the call but the switch does not read back the wanted state (and for a failed turn_off), not only when HA refuses it. |
| `issues/dhw_disinfection_write_failed/description` | Der Schreibvorgang wird bei jeder Aktualisierung wiederholt, und dieser Hinweis verschwindet von selbst, sobal | The ON write is not retried on every update: at most 2 attempts per boost (ON_ATTEMPTS_PER_BOOST); only a failed OFF is retried each cycle. The clearing-on-success half holds. |
| `issues/price_currency_mismatch/description` | Die Geldfelder im Optionsdialog sind mit {configured} beschriftet, doch Netzentgelte, Vertragspreis und Brennh | Options money fields are labelled with figure_currency = the feed's declared currency ({feed}), not Home Assistant's ({configured}); the grid-fee page text uses it too. |
| `issues/comfort_band_contradiction/description` | Nichts ist kaputt – der Optimierer bepreist diese Grenzen, statt sie zu erzwingen, der Plan läuft also weiter, | The generic text (fallback key; a found contradiction uses a variant key), judged on the slider case it describes. The bounds are soft-priced and the plan keeps running, but with this contradiction the planned temperatures stay inside the min..max band: nothing is in violation. The comfort schedule reads comfort_temp_day/night, and get_temp_bounds reads min_temp/max_temp only, not target_temp. Measured by running optimize(). |
| `issues/comfort_band_contradiction_max_below_target/description` | Nichts ist kaputt – der Optimierer bepreist diese Grenzen, statt sie zu erzwingen, der Plan läuft also weiter, | A warmest temperature below the target violates no planned bound (target_temp is not a comfort target). The bounds are soft-priced and the plan keeps running, but with this contradiction the planned temperatures stay inside the min..max band: nothing is in violation. The comfort schedule reads comfort_temp_day/night, and get_temp_bounds reads min_temp/max_temp only, not target_temp. Measured by running optimize(). |
| `issues/comfort_band_contradiction_night_above_day/description` | Nichts ist kaputt – der Optimierer bepreist diese Grenzen, statt sie zu erzwingen, der Plan läuft also weiter, | Night above day, both inside the band. The bounds are soft-priced and the plan keeps running, but with this contradiction the planned temperatures stay inside the min..max band: nothing is in violation. The comfort schedule reads comfort_temp_day/night, and get_temp_bounds reads min_temp/max_temp only, not target_temp. Measured by running optimize(). |
| `issues/comfort_band_contradiction_day_window_empty/description` | Nichts ist kaputt – der Optimierer bepreist diese Grenzen, statt sie zu erzwingen, der Plan läuft also weiter, | An empty day window only holds the night temperature all day. The bounds are soft-priced and the plan keeps running, but with this contradiction the planned temperatures stay inside the min..max band: nothing is in violation. The comfort schedule reads comfort_temp_day/night, and get_temp_bounds reads min_temp/max_temp only, not target_temp. Measured by running optimize(). |
| `issues/comfort_band_contradiction_day_outside_band/description` | Nichts ist kaputt – der Optimierer bepreist diese Grenzen, statt sie zu erzwingen, der Plan läuft also weiter, | A day temperature above the band is never reached; the band itself is held. The bounds are soft-priced and the plan keeps running, but with this contradiction the planned temperatures stay inside the min..max band: nothing is in violation. The comfort schedule reads comfort_temp_day/night, and get_temp_bounds reads min_temp/max_temp only, not target_temp. Measured by running optimize(). |
| `issues/comfort_band_contradiction_night_outside_band/description` | Nichts ist kaputt – der Optimierer bepreist diese Grenzen, statt sie zu erzwingen, der Plan läuft also weiter, | A night temperature above the band is never reached; the band itself is held. The bounds are soft-priced and the plan keeps running, but with this contradiction the planned temperatures stay inside the min..max band: nothing is in violation. The comfort schedule reads comfort_temp_day/night, and get_temp_bounds reads min_temp/max_temp only, not target_temp. Measured by running optimize(). |
| `services/set_boost/fields/block/description` | Ein einzelner Kanal ist die Zwei-Stunden-Sperre des Schalters; der Kanal all mit Dauer (15 bis 480 Minuten) od | With an extension (extend) channel all only extends blocks already live; with none live nothing is blocked, and a channel the user freed stays free. Only a duration (or a plain press) blocks all together. (Cooling is also only stopped via a configured power switch.) EN same. |
| `services/set_thermal_parameters/fields/house_thermal_mass/description` | Etwa 0,02 kWh/°C pro m² beheizter Fläche bei einem Holzhaus; schwere Böden werden stattdessen unter slab_therm | 0.02 matches timber 'fast' mass, but heavy floors go to slab_thermal_mass only with floor heating; for a one-zone radiator house the building presets add the heavy floor to house_thermal_mass. EN same. |

### Rows of the Python literal finding

| unit | what the code does |
|---|---|
| `coordinator.py#9d0b29ee73` | Raised for any transport/parent-side exception, also while the worker is still running (e.g. the reply fails to unpickle or exceeds the frame limit): poll() is None, the line says 'process worker exited rc=None', and the live worker is then killed. |
| `coordinator.py#27b7021d23` | n counts failed _await_optimize calls, not cycles: what-if and price-tile solves (same entry id, coordinator.py:10926) bump the same streak, so with price tiles on one cycle adds 2. |
| `coordinator.py#c399bf3d9b` | _note_worker_fallback logs this before the cap test; from the 4th consecutive fallback (n > WORKER_FALLBACK_CAP=3) no in-process solve runs, UpdateFailed is raised and the last plan stays, yet the warning still says 'solving in this process instead. The plan is correct'. |
| `coordinator.py#49866fd952` | The one failure counter serves both price sources (price_model.py:933 entity arm returns 'fail' into it), so an entity-priced install is told 'Tibber prices recovered'. |
| `coordinator.py#2b4ea5d3e5` | Logged regardless of whether a last forecast exists: with none (first fetch fails, or no weather entity) the plan uses a fabricated constant trajectory (6899-6905) or current conditions (7105-7114). |
| `coordinator.py#9f3e1a81c5` | Only stale=True consumers are handed back on a stale plan; the heat-curve/ECL110 displace consumer is not one (heat_curve.py:165) and async_publish_current_action just stops, so the last commanded offset stays in force, not the pump's own curve. |
| `coordinator.py#b4ce7d7eea` | The interval is also None with no baseline (first cycle after start) or dt_h outside the 0.15 h..max sample window, and power is None in a no-space-heat mode; all are logged as '(hot water, heater or power unread)'. |
| `coordinator.py#c2fbfdb60e` | Released after two samples that fail immersion_over: draw <= 1.15 x nameplate (so it may still be above nameplate), or no heat commanded, or no reading at all. |
| `coordinator.py#ae136ca2c3` | Any non-empty reply with a row covering now is accepted; even one entry is logged as 'full 24h+ trajectory ... solar' (no length check, solar defaults to 0.0). |
| `config_flow.py#a2c178f526` | The same text is the {preset_warning} of both expert pages. On 'Two-zone model' (thermal_model_zones) none of house thermal mass, heat loss, slab mass or slab transfer is below (all four are rows of 'Thermal model (expert)'); on a two-zone house the Thermal model page also hides house mass and heat loss (when=_single_zone). The recalculate-on-save and disarm-on-edit parts are correct. |
| `dhw_planner.py#c197b56cef` | on the second (COP-refinement) pass of `for _ in range(2)` a failed/raising LP returns `best`, the first pass's LP plan, not None, so the greedy planner is not used |
| `entry_config.py#fde390de6f` | The key is kept, but the reason is wrong: the radiation sensor is read every cycle whatever solar_forecast_source says (coordinator.py:6592); the source only decides whether Open-Meteo is fetched (coordinator.py:6973). The default 'weather' leaves no assigned sensor unread |
| `entry_config.py#95bf2934c9` | The key is kept, but DEFAULT_MAIN_FUSE_A is 0 and fuse_kw() returns None for amps <= 0: a default disarms the fuse guard; it cannot arm it against a fuse the house lacks |
| `off_restore.py#b634c4688d` | For the two circulation pumps (write_unread=True, unread_value=1.0) an unreadable baseline logs '... written, nothing to restore it to', yet the restore then writes 1.0: the pump is turned on (off_restore.py:_restore_key). The clause holds only for the frequency/valve numbers |
| `optimizer.py#d69dfa7871` | %d is count_nonzero(refused > 1e-9), the steps where the tank refused heat, not the caps lowered: a step whose new cap is not below the existing one is counted but not tightened |

## Non-findings

- Every German string carries the English string's numbers and placeholders: differing=3 of 2107, all three omissions or a spelled-out number (`PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/de_en_numbers.py`)
- Every German label key is defined by production code and its unit and number match the English label: bad_labels=0 of 1082 (`PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/label_keys.py`)
- Names quoted in German text are German labels, card labels, codes or examples, apart from the cases in finding 10: unmatched=29 of 132, each read; the rest hold (`PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/quoted_labels.py`)
- Claims of the 23 files whose check holds: 3281 true of 3449 (`PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/run_ledger.py`)
- The ledger skips no unit: unrowed=0 orphan=0 malformed=0 plant_refused=1 (`python3 -I tools/audit/text_ledger.py check --dim D6 --root . --plant dev/audit/rounds/round12/D6/s6/LEDGER.tsv $(cat dev/audit/rounds/round12/D6/s6/files.txt)`)
- The heating mode is rewritten every 5 minutes with a power switch and heat planned: write times 0,5,...,60 (switch_heat_observe) (`PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/exec_return.py`)
- Circulation pumps return to the state they had (changed since intake); the texts do not contradict it: the pump rows of LEDGER.tsv evaluate True (`PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/run_ledger.py`)

## Harnesses

- `dev/audit/rounds/round12/D6/s6/checkenv.py`
- `dev/audit/rounds/round12/D6/s6/conditions.py`
- `dev/audit/rounds/round12/D6/s6/de_en_numbers.py`
- `dev/audit/rounds/round12/D6/s6/disinfection_switch_surface.py`
- `dev/audit/rounds/round12/D6/s6/exec_currency_labels.py`
- `dev/audit/rounds/round12/D6/s6/exec_fault.py`
- `dev/audit/rounds/round12/D6/s6/exec_reload_notice.py`
- `dev/audit/rounds/round12/D6/s6/exec_return.py`
- `dev/audit/rounds/round12/D6/s6/exec_setpoint.py`
- `dev/audit/rounds/round12/D6/s6/exec_wood.py`
- `dev/audit/rounds/round12/D6/s6/floor_words.py`
- `dev/audit/rounds/round12/D6/s6/fuse_breach_surface.py`
- `dev/audit/rounds/round12/D6/s6/german_names.py`
- `dev/audit/rounds/round12/D6/s6/label_keys.py`
- `dev/audit/rounds/round12/D6/s6/narrative_claims.py`
- `dev/audit/rounds/round12/D6/s6/quoted_labels.py`
- `dev/audit/rounds/round12/D6/s6/run_ledger.py`
- `dev/audit/rounds/round12/D6/s6/stale_plan_curve.py`
- `dev/audit/rounds/round12/D6/s6/supply_sensor_effect.py`
- `dev/audit/rounds/round12/D6/s6/unitmap.py`
- `dev/audit/rounds/round12/D6/s6/with_const.py`

`thread_factor` of `run_ledger.py` is above 1.05 because it forks one process per check from pool threads; its numbers are counts.

## Not finished

- D6.M1: Handed-back items outside the 23 files of this round's scope were not measured (redispatched state not_reached): en.json, governance, instrument and programme documents, and Python files not changed since intake.
- D6.M2: The same out-of-scope items (README, docs, strings.json, sv.json, the card, blueprints, governance, plan links) were not measured. In scope: 35 claims need a third party, hardware or release history. Of the 2199 true rows that are not labels, 1074 rest on a pattern match of the deciding statement, not on running it.

## Exposure

RELEASE_NOTES.md was searched for one version claim. No earlier report, register or GitHub record was read. Code comments citing finding ids were seen in the files under test.

## Leads

- D6-s3: `translations/en.json` the keys of D6-s6 findings 01-09, 12 and 13: Most refuted German sentences translate an English one that says the same; the REPORT.md list names the keys.
- D6-s2: `strings.json` the same keys: The source strings carry the same statements.
- D6-s8: `translations/sv.json` entity.sensor.plan_narrative.state: The state names repeat the physical-floor word and "uppmätt" (measured) for the learned capacity cap.
- unknown: `services.py` _refuse_quiet_conflicts, handle_set_thermal_params: The Off-window against hot-water-window overlap is checked only when the call carries a quiet-window field; a call that changes only dhw_windows may store an overlap. Read, not executed.
- unknown: `optimizer.py` free-heat series in a one-tank plan without a valve: exec_wood.py: with a 3.28 kWh free-heat series and no valve, planned space electricity was 40.24 kWh against 38.83 kWh without the series; the direction is not explained.
- unknown: `config_flow.py` CONF_HEAT_PUMP_COP_MAP (_SUGGESTED row): The text says an empty map uses the nominal COP; a submit that omits the cleared field may keep the stored map. Depends on what the frontend sends.
