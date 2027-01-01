# D6-s8: sv.json and docs/dashboard-card.md

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Steps D6.M1, D6.M2, D6.M3. 3 findings, 11 non-findings, 3 leads.

## Method

`text_ledger.py units` gives 4477 text units (3741 in sv.json, 736 in the card document). Each is marked claim or no claim (M1). Each claim is then compared with the code (M2), and the ledger is checked for completeness with a planted false row (M3).

`evidence.tsv` holds one row per distinct sentence. A false row names a probe that drives production. A true row names a probe or the statement that decides it, which `claims.py` must find in executable code. Redispatched items: C253 to C300 and C635 name only my two files and were examined. C197, C878, C881, C885, C890, C894 and C896 also name files or work outside them and are not_reached as whole items; their parts in my files are in LEDGER.tsv. All others name files that are not my cells.

## Result

| file | true | false | undecided | no claim |
|---|---|---|---|---|
| sv.json, units | 2108 | 26 | 7 | 1600 |
| card document, units | 632 | 23 | 0 | 81 |

Distinct sentences false: 15 and 23. Under `--perturb`: 14 and 22. Two sessions did this work: the first left 14 claims open, the second decided 9 of them (3 false, 6 true).

## Findings

### D6-s8-01 (low): sv.json: 15 distinct sentences (26 text units) state something production or recorded facts contradict

Fifteen distinct Swedish sentences in sv.json, standing in 26 text units, state something false: thirteen are contradicted by production, two by recorded outside figures (pump efficiency, primary temperature of a fresh-water station). Resembles the known open D6-s8-01, whose entry names no sentence, so an overlap cannot be ruled out.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/claims.py sv` gives 15; InstallCapability.can_duty_cycle patched in memory so that a power switch without a set-point is not on/off, as the sentence says: 14.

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
| 93bc793d9c | - | Se databladet; 3 till 4 är vanligt för luft/vatten, 4 till 5 för bergvärme. | The median of models sold is 4.73 at 7/35 °C for air to water and 5.14 at 0/35 °C for ground source (recorded web figures); the model takes the entered figure at 7/35 °C. |
| c75eef64c2 | - | En moduls verkningsgrad sjunker när flödet ökar, så läs dess tabell vid ditt typiska flöde; tillverkarna rekommenderar högst 60 °C på primärsidan mot kalkavlagring. | One maker's sheet allows 70 °C and another advises 60 to 70 °C; 60 °C is the limit for hard water only (recorded web figures). |
| 55a50bd1b1 | - | En vecka borta är den största enskilda besparing ett värmesystem kan ge. | By the integration's own monthly figure, one degree lower has saved more than a week at the away temperature after five weeks. |

### D6-s8-02 (low): docs/dashboard-card.md: 23 sentences contradict the card, its pictures or Home Assistant

Twenty-three sentences of docs/dashboard-card.md state an order, a label, a condition, a figure, the content of a picture or a configuration that the card, the picture or Home Assistant contradicts. Resembles the known open D6-s1-96, whose entry names no sentence, so an overlap cannot be ruled out.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/claims.py card` gives 23; statusPill edited in memory so that Planning is decided where the document lists it: 22.

| unit | line | sentence | what production does |
|---|---|---|---|
| a44c253dc1 | 53 | After the title, a pill says in one word what the plan is doing, in this order of precedence: | Planning… is decided before Comfort/Boost and Fallback; the table lists it after them. |
| 1a59aec501 | 90 | While a boost is off the row offers four lengths, `2 h`, `4 h`, `6 h` and `8 h`; one tap starts a boost of that length (the pressed pill reads *Starting…* until the switch turns on). | The pressed pill keeps its length; Starting… is a note after the pills. |
| 1557938637 | 143 | The two photographs further down — the weekly band and the Advisor page — are the shipped card itself, rendered in a headless browser against the same solved plan. | The Advisor picture is of an older card: its heading reads More advice, once turned on; the shipped card's reads More advice. |
| f550565144 | 143 | Every picture here is the card this release ships. | The Advisor pictures and chart-anatomy.svg show texts the shipped card no longer has. |
| 95be861122 | 237 | The score has no value until enough history exists, the savings sensors go blank between optimizer runs. | The savings sensors keep the last run's value between runs. |
| 3afac2d5e3 | 264 | <picture> <source media="(prefers-color-scheme: dark)" srcset="img/card/plan-why-dark.png"> <img alt="The enlarged Plan tab with the pointer on an expensive afternoon quarter hour: the tooltip lists the step's values, among them the house and outdoor temperatures, then says space heating and hot wat | The tooltip in the picture, and the card today, give two reasons: a dearer hour and coasting above the floor. No night run, next heating run, last tank heating or next hot-water run. |
| db8a5c0960 | 269 | A channel counts as heating only when combined space and hot-water draw exceeds 0.1 kW and that channel's own share exceeds 0.05 kW. | The card tests the channel's own draw over 0.05 kW alone; a 0.08 kW step counts as heating. |
| 63dbe87005 | 337 | <picture> <source media="(prefers-color-scheme: dark)" srcset="img/card/plan-dark.png"> <img alt="The enlarged view on its Plan tab: the plan chart drawn wide in its three panels, price, heating power and temperatures, with the slot lanes and the schedule editor under it" src="img/card/plan-light.pn | The picture ends at the slot lanes; no schedule editor is in it. |
| b0cce8e851 | 429 | **Undo** throws the draft away, and once an override is in force a banner reports when it expires and offers **Back to automatic**. | The button is labelled Undo my changes. |
| af69e86acd | 455 | Press Enter to add a slot", or a slot's own start and end times. | The label says Press Enter to add or edit a slot. |
| 969f5a5166 | 482 | A hot water, quiet-hours or wood change sent together with a comfort change adds nothing to this figure: it prices the heating energy alone. | A wood change's spend is added to the schedule figure. |
| e63f0ffee3 | 644 | The tiles exist only while the integration's price-tiles option is on; with it off the row is offered under **More advice, once turned on** instead. | The section is headed More advice. |
| 0ad03aac59 | 673 | **More advice, once turned on** offers the price of a degree (while its tiles are off), wood-stove timing, fuse size and compressor frequency. | The section is headed More advice. |
| 0a5f0ca539 | 690 | - **Clicking a row acts.** The row opens the Setup page's assign picker for that exact slot, pre-opened — the one editing lane the card already owns. | Only for an administrator; for any other user the picker does not open. |
| ff29ff1a06 | 709 | *Everything here is read from the integration's sensors; the card computes no figure of its own.* The page shows, top to bottom: | The card computes figures on this page: the lower floor's per cent is the product of two attributes, and the plan's age limit is three solve intervals. |
| dfdf049a00 | 749 | - **Debug collection.** Off until a bug report asks for one: **Start** records a week of cycles and minute readings into the diagnostics file, and the row counts the records and the days left. | The row is drawn for administrators only. |
| 9d28f3e05e | 754 | **Assign** on the power meter opens the Setup page's picker. | The button is drawn for administrators only. |
| e56a76e75a | 782 | ![The setup schematic for a single buffer tank: heat pump and wood furnace tank both feed the buffer, a mixing valve feeds the upper floor and the slab, and the heat pump also feeds a separate hot water tank](img/model/hydronic-single-buffer.svg) | The drawing shows as black boxes with no readable label: its style block is empty. |
| b7f6ae7148 | 796 | Each card stretches with the sensor rows inside it, and every row is an assignment slot: click a row — or tab to it and press Enter or Space — to pick the entity that feeds it. | Only for an administrator; for any other user the picker does not open. |
| 186f0b48f9 | 927 | Until the integration has published a description of your system, the card says so and names the sensor it is waiting for. | The sensor is named only when it is missing, unavailable or unknown. |
| a03da2c4a7 | 984 | ```yaml lovelace: mode: yaml resources: - url: /heatpump_optimizer_static/heatpump-optimizer-card.js type: module ``` | Home Assistant 2026.12.4 has removed the mode option and loads YAML resources only with resource_mode: yaml, so the example registers nothing. |
| 80e903bf42 | 1088 | Editing is local to the card; only the Simulate, Save and Apply buttons reach Home Assistant. \| | Back to automatic also calls clear_manual_plan. |
| bd8d931fbd | 1167 | Series whose sensor has no data are rendered as disabled (greyed-out) legend chips. | Five series (silent and off windows, the three heat prices) get no chip at all without data. |

### D6-s8-03 (low): The single-buffer setup drawing in the card document shows as black boxes

The drawing docs/dashboard-card.md shows as the setup schematic for a single buffer tank is painted by a browser as solid black boxes with no readable label. tests/setup_qa_render.mjs cuts the setup page's style rules out of the card source with a pattern that ends at ".setup-pipe.invalid {". The card now writes ".setup-pipe.invalid, .layout-pipe-paint.invalid {", so the pattern matches nothing, no error is raised and the file gets an empty style block. The two sibling drawings are older and still styled; drawing them again at the baseline makes them black too. No known open id resembles it.

`node dev/audit/rounds/round13/D6/s8/picture_fill.mjs` gives 30; the single-buffer drawing is given, in memory, the style block of hydronic-two-tank.svg: 0.

## Non-findings

- Every text unit of the two files has a ledger row, and a planted false row is refused: units=4477 rows=4477 claims=2796 true=2740 false=49 stale=0 unverifiable=7 unrowed=0 orphan=0 malformed=0 plant_refused=1, exit 0 (`python3 tools/audit/text_ledger.py check --dim D6 dev/audit/rounds/round13/D6/s8/LEDGER.tsv --plant --seat D6-s8 --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`)
- No true row has lost the executable statement it names; comments and docstrings do not count: sv_drift=0 card_drift=0 sv_gone=0 card_gone=0 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/claims.py`)
- The learned curve bias falls at most 0.6 K in a week, as sv.json says: largest fall in any 7 days 0.60 K (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/claims.py sv`)
- A zero-width comfort band is drawn as the document says: probe zero_band holds (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/claims.py card`)
- Every config and options form, rendered through production, has the field order, defaults and bounds the Swedish texts name: 0 mismatches in the texts that name an order, a default or a bound; compared by reading the rendered forms (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/forms.py`)
- On a day of sharp price peaks the two ends of the monthly range can be a factor of two to three apart (card document): ratio 1.64 to 2.96 (median 2.72) recorded; 2.08 to 3.16 (median 2.76) peaks; 1.14 to 1.28 on a flat sawtooth; 96 asks each, 0 errors (`dev/audit/harnesses/r10_advisor_steady_bracket.py recorded, and peaks, with EndedTask supplied to the sliced test code`)
- With solar surplus the lower end follows what the plan pays and the average-price end does not (card document): day-1 at 01:00: average-price end -56.0 with and without surplus; own-price end -26.2 without, -14.5 with (`dev/audit/harnesses/r10_advisor_steady_seams.py pv`)
- A few degrees on the hot water set-point can read as a saving at one hour and a cost at another (card document): 55 to 60: -8.6 a month asked at 01:00, +30.0 at 17:00 (`dev/audit/harnesses/r10_advisor_steady_seams.py pair`)
- Hour by hour, the two-plan figure moves as the card document says: comfort weight -82.2 to +0.1; a hot water window +16.4 to +49.3; wood +231.8 to +352.2, one sign; the same window sent back 0.0 at every hour (`dev/audit/harnesses/r11_advisor_measures.py alone, with EndedTask supplied`)
- The physical statements of the setup texts hold in the model (22 runs: heat store, loss, slab, tank, night setting, interval, drift): 22 of 22 move as the texts say; for example 0.25 kW/K at 20 K difference is 5.00 kW (`PYTHONPATH=tests/hastub:tests:custom_components:dev/audit/harnesses python3 dev/audit/rounds/round13/D6/s8/runs.py`)
- The enlarged view has room for every idle reason; a small card drops them (card document): 0 of 53 steps trimmed at three window sizes; 53 of 53 trimmed on a 400 px card (`HPO_PLANDATA=<plan_view.py payload> node dev/audit/rounds/round13/D6/s8/tooltip_fit.mjs`)

## Harnesses

- `claims.py`: runs every row of `evidence.tsv`; `sv` or `card` for one file, `--unit ID` for one sentence, `--perturb` for the perturbation.
- `probes.py`, `card_probes.mjs`, `runs.py`, `pages.py`: the probes it calls; `sources.json` and `pictures.json` hold recorded facts and what each picture shows.
- `picture_fill.mjs`: finding D6-s8-03. `tooltip_fit.mjs`: the tooltip in the enlarged view and on a small card.
- `forms.py`: renders every config and options form through production.
- `worklist.py`, `build_ledger.py`: map unit ids to JSON paths and write `LEDGER.tsv`.

Run from the export root with `PYTHONPATH=tests/hastub`. `HA_PYTHON`, an interpreter with the homeassistant package, runs the YAML example through Home Assistant again; without it the recorded result is used.

## Not finished

- 5 distinct claims (7 units) stay undecided after up to six searches each. What decides them stands on GitHub, which this dimension does not read, or on hosts this session's network policy refuses (boverket.se, rinfo.boverket.se, insu.se, the vendor manual's host, tariff pages). not_reached names the obstacle of each.
- Of the 2106 distinct true claims, 57 rest on a probe that runs or reads the thing itself, 44 on a recorded outside fact or longer run (sources.json) and 2005 on the deciding statement named in evidence.tsv, which claims.py finds in executable code. Helper agents located most of those statements and the seat judged from their notes; it did not read each one. The harness shows that the statement is there, not that the whole sentence follows from it.
- Facts from the web were taken from search summaries; no page could be opened. Two of the false sentences (pump efficiency, 60 °C limit) and six true ones rest on them. Pictures were read by eye; pages.py compares the captions with that reading and with the file's hash.
- 98 of those claims were traced as narrower or wider than the code, and judged true by the seat because the sentence holds in the case it is about. evidence.tsv has the note for each. A stricter reader could call some of them false.
- Card claims ran on the DOM stub of tests/card_rig.mjs, not in a browser or a live Home Assistant. Install-dependent claims were not run on every level check_scopes.py --population prints.

Undecided:

- config/step/device_prefill/description: 2 units undecided (6120eb37d5), register 601 of the GCHV pumps is described only in a package on GitHub, which this dimension does not read; four searches, npm and PyPI hold no table of it. Obstacle, tried on 2027-01-01: a further search for the GCHV register table found none (gchv pages and device.report named, rotenso.com answers 403 at the session's proxy).
- options/step/entities/sections/indoor/data_description/space_setpoint_power_feedback: 1 unit undecided (ba8aab9128), the timeout, hysteresis and restart behaviour stand in vendor manual 83026900, whose host the network policy refuses. Obstacle, tried on 2027-01-01: a further search found no text on the 600 s timeout; mw.ait-group.net, api.library.loxone.com and haustechnikdialog.de answer 403 at the session's proxy.
- options/step/comfort/sections/mold/data_description/thermal_bridge_frsi: 1 unit undecided (fd729c07ae), searches show no fRsi in Boverket's editions, but absence needs the full text and boverket.se, rinfo.boverket.se and insu.se are refused. Obstacle, tried on 2027-01-01: a further search found 0.75 for Switzerland and the United Kingdom and nothing for Sweden; boverket.se, docplayer.se and web.archive.org answer 403 at the session's proxy.
- options/step/grid/data_description/peak_tariff_peaks_averaged: 1 unit undecided (b1ec1161e5), sources name companies averaging one, two, three or five hours and contradict each other; no full list found, pages refused. Obstacle, tried on 2027-01-01: a further search found "most companies use the 2-3 highest hours" and "three to five", no count; ei.se answers 403 at the session's proxy.
- issues/pump_mode_cooling_cool/description: 2 units undecided (586d69a3d6), five searches found pumps that resume the last mode or start in heating after a power cut, none that ends up in cooling. Obstacle, tried on 2027-01-01: a further search over Rotenso and Tuya pumps found restore settings, none naming cooling; the behaviour needs such a pump or its service manual.

## Leads

- D6-s3, `custom_components/heatpump_optimizer/translations/en.json`, data_description of compressor_modulation, heat_pump_fault_text_entities, dhw_temp_entity, indoor_temp_entity, buffer_tank_temp_entity, valve_outlet_temp_entity, wood_buffer_tank, debug_collect_enabled; config/error/prefill_device_unreadable; heat_pump_cop_nominal, combi_dhw_effectiveness; options/step/away/description: The English sentences state the same thing as the Swedish ones shown false here (D6-s8-01); read, not measured.
- D6-s2, `custom_components/heatpump_optimizer/strings.json`, the same keys: Source of the English sentences above; whether it carries the same wording was not checked.
- unknown, `dev/audit/harnesses/r10_advisor_steady_bracket.py`, _solve_coord slice, EndedTask: Stops at the baseline with NameError: name 'EndedTask' is not defined, because the code it slices out of tests/features.py now uses that name; it ran once the name was supplied from outside.

## Exposure

docs/dashboard-card.md had to be read in full, as it is one of the two cells. No earlier round's findings, register or GitHub record was read, beyond the known-open list in the task. One web search for a heat pump controller returned a summary with text from a pull request of this repository and from other GitHub pages; it was not opened and decided no row. A second session copied this work, kept its findings and ids and decided 9 of the 14 claims left open; its searches excluded github.com, though a few summaries named GitHub projects, which were not opened.
