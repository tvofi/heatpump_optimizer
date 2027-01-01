# D6-s8: sv.json and docs/dashboard-card.md

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Steps D6.M1, D6.M2, D6.M3. 2 findings, 8 non-findings, 3 leads.

## Method

`text_ledger.py units` gives 4477 text units (3741 in sv.json, 736 in the card document). Each is marked claim or no claim (M1). Each claim is then compared with the code (M2), and the ledger is checked for completeness with a planted false row (M3).

`evidence.tsv` holds one row per distinct sentence. A false row names a probe that drives production. A true row names a probe or the statement that decides it, which `claims.py` must find in executable code. Redispatched items: C253 to C300 and C635 name only my two files and were examined. C197, C878, C881, C885, C890, C894 and C896 also name files or work outside them and are not_reached as whole items; their parts in my files are in LEDGER.tsv. All others name files that are not my cells.

## Result

| file | true | false | undecided | no claim |
|---|---|---|---|---|
| sv.json, units | 1975 | 20 | 156 | 1590 |
| card document, units | 583 | 16 | 64 | 73 |

Distinct sentences false: 12 and 16. Under `--perturb`: 11 and 15.

## Findings

### D6-s8-01 (low): sv.json: 12 distinct sentences (20 text units) state something production does not do

Twelve distinct Swedish sentences in sv.json, standing in 20 text units, state a behaviour, a condition or an entity name that production contradicts. Resembles the known open D6-s8-01, whose entry names no sentence, so an overlap cannot be ruled out.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/claims.py sv` gives 12; InstallCapability.can_duty_cycle patched in memory so that a power switch without a set-point is not on/off, as the sentence says: 11.

| unit | line | sentence | what production does |
|---|---|---|---|
| bfaf51a0d3 | - | Utan den litar optimeringen på sin egen modell, som glider med tiden. | With room thermometers listed in a one-zone house their mean is used; the model only when none reads. |
| c81c2ec406 | - | Gör också att en manuell varmvattenkörning nollställer legionellatimern. | Only a run that takes the tank to the legionella temperature resets the timer; one to the default 55 °C set-point does not. |
| ab943cfd4c | - | Med vedpanna och utan tvåtanksmodellen är givaren också värmepumpssidan i vedblandningen: utan den ger en brasa ingen avräkning i planen, om inte bufferten är en kombitank vars varmvattengivare ger ett värde. | A combi tank with only a hot-water probe gives no pump-side temperature either, so a fire earns no credit there too. |
| 7b96d89590 | - | Optimeraren planerar med tvåtanksmodellen först när vedtankens toppgivare är angiven, en strypande blandningsventil är inställd under Alternativ och två eller fler zoner är aktiverade, om inte en en-tanks-layout har valts; annars registrerar detta bara tanken. | The bottom probe alone also turns the two-tank model on. |
| f9a4815794 | - | Dess integration har ingen mappning här ännu, eller så har ingen av dess entiteter något värde. | The message also appears when the device reads but every value it maps is already set. |
| 6b7257aa8d | - | Utan tvåtanksmodellen läses blandningens värmepumpssida från buffertankens temperaturgivare: saknas den ger en brasa ingen avräkning, om inte en kombitanks varmvattengivare ger ett värde. | A combi tank with only a hot-water probe gives no pump-side temperature either, so a fire earns no credit there too. |
| 2a404a8a8d | - | Automatiskt avgör utifrån de kopplade entiteterna: en strömbrytare plus ett börvärde och ingen frekvensentitet räknas som av/på, allt annat som modulerande. | A heat pump on/off switch with no set-point entity and no frequency entity is also taken as on/off; the set-point plays no part. |
| 4614ff8605 | - | Minutavläsningarna sparas under postens egna inställningsnamn, aldrig entitetsnamn eller id:n, och den enda text som sparas är på/av- och väljarlägen. | Each minute row also stores text from the optimizer's pump arbiter: the duty asked for and where the write came from. |
| 2a4e479187 | - | All annan text än OK, normal eller ett viloord sparas som en kod, vilken entitet det än är, så välj en felbeskrivning och inte en statusgivare. | none, no fault, heating, running and active are also taken as no fault and are not stored. |
| b2bac80e17 | - | Sensorn Avtalsjämförelse visar då vad denna månad hade kostat med det. | The sensor is named Kostnad avtalsjämförelse. |
| 93fa84b48e | - | Så länge Optimerare aktiv är på är optimeraren den enda som skriver till pumpen: den skickar värdet igen var femte minut, och meddelandet försvinner så snart pumpen behåller det. | The switch is named Optimeraren aktiv. |
| 57ec6c020a | - | Stäng av Optimerare aktiv först om du vill ändra pumpen för hand. | The switch is named Optimeraren aktiv. |

### D6-s8-02 (low): docs/dashboard-card.md: 16 sentences contradict what the card draws or sends

Sixteen sentences of docs/dashboard-card.md state an order, a label, a condition or a figure that the card or the code behind it contradicts when driven. Resembles the known open D6-s1-96, whose entry names no sentence, so an overlap cannot be ruled out.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/claims.py card` gives 16; statusPill edited in memory so that Planning is decided where the document lists it: 15.

| unit | line | sentence | what production does |
|---|---|---|---|
| a44c253dc1 | 53 | After the title, a pill says in one word what the plan is doing, in this order of precedence: | Planning… is decided before Comfort/Boost and Fallback; the table lists it after them. |
| 1a59aec501 | 90 | While a boost is off the row offers four lengths, `2 h`, `4 h`, `6 h` and `8 h`; one tap starts a boost of that length (the pressed pill reads *Starting…* until the switch turns on). | The pressed pill keeps its length; Starting… is a note after the pills. |
| 95be861122 | 237 | The score has no value until enough history exists, the savings sensors go blank between optimizer runs. | The savings sensors keep the last run's value between runs. |
| db8a5c0960 | 269 | A channel counts as heating only when combined space and hot-water draw exceeds 0.1 kW and that channel's own share exceeds 0.05 kW. | The card tests the channel's own draw over 0.05 kW alone; a 0.08 kW step counts as heating. |
| b0cce8e851 | 429 | **Undo** throws the draft away, and once an override is in force a banner reports when it expires and offers **Back to automatic**. | The button is labelled Undo my changes. |
| af69e86acd | 455 | Press Enter to add a slot", or a slot's own start and end times. | The label says Press Enter to add or edit a slot. |
| 969f5a5166 | 482 | A hot water, quiet-hours or wood change sent together with a comfort change adds nothing to this figure: it prices the heating energy alone. | A wood change's spend is added to the schedule figure. |
| e63f0ffee3 | 644 | The tiles exist only while the integration's price-tiles option is on; with it off the row is offered under **More advice, once turned on** instead. | The section is headed More advice. |
| 0ad03aac59 | 673 | **More advice, once turned on** offers the price of a degree (while its tiles are off), wood-stove timing, fuse size and compressor frequency. | The section is headed More advice. |
| 0a5f0ca539 | 690 | - **Clicking a row acts.** The row opens the Setup page's assign picker for that exact slot, pre-opened — the one editing lane the card already owns. | Only for an administrator; for any other user the picker does not open. |
| dfdf049a00 | 749 | - **Debug collection.** Off until a bug report asks for one: **Start** records a week of cycles and minute readings into the diagnostics file, and the row counts the records and the days left. | The row is drawn for administrators only. |
| 9d28f3e05e | 754 | **Assign** on the power meter opens the Setup page's picker. | The button is drawn for administrators only. |
| b7f6ae7148 | 796 | Each card stretches with the sensor rows inside it, and every row is an assignment slot: click a row — or tab to it and press Enter or Space — to pick the entity that feeds it. | Only for an administrator; for any other user the picker does not open. |
| 186f0b48f9 | 927 | Until the integration has published a description of your system, the card says so and names the sensor it is waiting for. | The sensor is named only when it is missing, unavailable or unknown. |
| 80e903bf42 | 1088 | Editing is local to the card; only the Simulate, Save and Apply buttons reach Home Assistant. \| | Back to automatic also calls clear_manual_plan. |
| bd8d931fbd | 1167 | Series whose sensor has no data are rendered as disabled (greyed-out) legend chips. | Five series (silent and off windows, the three heat prices) get no chip at all without data. |

## Non-findings

- Every text unit of the two files has a ledger row, and a planted false row is refused: units=4477 rows=4477 claims=2814 true=2558 false=36 stale=0 unverifiable=220 unrowed=0 orphan=0 malformed=0 plant_refused=1, exit 0 (`python3 tools/audit/text_ledger.py check --dim D6 dev/audit/rounds/round13/D6/s8/LEDGER.tsv --plant --seat D6-s8 --repo . --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`)
- No true row has lost the executable statement it names; comments and docstrings do not count: sv_drift=0 card_drift=0 sv_gone=0 card_gone=0 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/claims.py`)
- The learned curve bias falls at most 0.6 K in a week, as sv.json says: largest fall in any 7 days 0.60 K (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/claims.py sv`)
- A zero-width comfort band is drawn as the document says: probe zero_band holds (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/claims.py card`)
- Every config and options form, rendered through production, has the field order, defaults and bounds the Swedish texts name: 0 mismatches in the texts that name an order, a default or a bound; compared by reading the rendered forms (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/forms.py`)
- On a day of sharp price peaks the two ends of the monthly range can be a factor of two to three apart (card document): ratio 1.64 to 2.96 (median 2.72) recorded; 2.08 to 3.16 (median 2.76) peaks; 1.14 to 1.28 on a flat sawtooth; 96 asks each, 0 errors (`dev/audit/harnesses/r10_advisor_steady_bracket.py recorded, and peaks, with EndedTask supplied to the sliced test code`)
- With solar surplus the lower end follows what the plan pays and the average-price end does not (card document): day-1 at 01:00: average-price end -56.0 with and without surplus; own-price end -26.2 without, -14.5 with (`dev/audit/harnesses/r10_advisor_steady_bracket.py, pv mode, same way`)
- A few degrees on the hot water set-point can read as a saving at one hour and a cost at another (card document): 55 to 60: -8.6 a month asked at 01:00, +30.0 at 17:00 (`dev/audit/harnesses/r10_advisor_steady_bracket.py, pair mode, same way`)

## Harnesses

- `claims.py`: runs every row of `evidence.tsv`; `sv` or `card` for one file, `--unit ID` for one sentence, `--perturb` for the perturbation.
- `probes.py`, `card_probes.mjs`: the probes it calls.
- `forms.py`: renders every config and options form through production.
- `worklist.py`, `build_ledger.py`: map unit ids to JSON paths and write `LEDGER.tsv`.

Run from the export root with `PYTHONPATH=tests/hastub`.

## Not finished

- 220 claim units (156 in sv.json, 64 in the card document) stay undecided: physics, products, the market, Home Assistant's own frontend, example YAML, advice, and sizes of figures that no check here measured. LEDGER.tsv gives the reason per row.
- Of the 1989 distinct true claims, 2 rest on a probe that runs production and 1987 on the deciding statement named in evidence.tsv, which claims.py finds in executable code. Helper agents located most of those statements and the seat judged from their notes; it did not read each one. The harness shows that the statement is there, not that the whole sentence follows from it.
- 98 of those claims were traced as narrower or wider than the code, and judged true by the seat because the sentence holds in the case it is about. evidence.tsv has the note for each. A stricter reader could call some of them false.
- Card claims ran on the DOM stub of tests/card_rig.mjs, not in a browser or a live Home Assistant. Install-dependent claims were not run on every level check_scopes.py --population prints.

## Leads

- D6-s3, `custom_components/heatpump_optimizer/translations/en.json`, data_description of compressor_modulation, heat_pump_fault_text_entities, dhw_temp_entity, indoor_temp_entity, buffer_tank_temp_entity, valve_outlet_temp_entity, wood_buffer_tank, debug_collect_enabled; config/error/prefill_device_unreadable: The English sentences state the same thing as the Swedish ones shown false here (D6-s8-01); read, not measured.
- D6-s2, `custom_components/heatpump_optimizer/strings.json`, the same keys: Source of the English sentences above; whether it carries the same wording was not checked.
- unknown, `dev/audit/harnesses/r10_advisor_steady_bracket.py`, _solve_coord slice, EndedTask: Stops at the baseline with NameError: name 'EndedTask' is not defined, because the code it slices out of tests/features.py now uses that name; it ran once the name was supplied from outside.

## Exposure

docs/dashboard-card.md had to be read in full, as it is one of the two cells. No earlier round's findings, register or GitHub record was read, beyond the known-open list in the task.
