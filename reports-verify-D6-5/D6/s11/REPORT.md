# D6-s11, audit round 13

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Scope: translations/nb.json and the modules q, r, s, t[a-n], u to z.

## Method
- D6.M1: the enumerator prints 4182 units; `LEDGER.tsv` rows each.
- D6.M2: each nb.json sentence was compared with its English source and with the deciding production code. `probes.py` drives production for each sentence found false; `ledger.py` re-executes every anchor and label check.
- D6.M3: `text_ledger.py check --plant` exits 0.

## Findings

### D6-s11-01 (medium): wood_fuel.py: the wood advice gives the opposite reason for lighting and for skipping

night_advice says 'cheap night and a low tank' for the night hour where the pump's heat costs most, and 'expensive next day and a full tank' when the next day is cheaper than wood.

- Command: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D6/s11/probes.py`
- Value: 2 published reasons contradicted by the prices they were chosen on; with `--perturb`: 0
- Fix: Correct the two reason strings in night_advice (or the selection, if the texts state the intent); keep the sensor attribute's key.
- prices 0.5 all night and 3.0 at 20:00, wood 0.3 per kWh, tank 10 %: lights at 20:00, reason 'cheap night and a low tank'
- today 3.0, tomorrow 0.2, tank 90 %: action skip, reason 'expensive next day and a full tank'; with the prices swapped no advice is given

### D6-s11-02 (low): sensor.py: the total energy and total cost sensors name two attributes they never publish

The period text on all six lifetime accumulators says this_month_kwh / this_month_cost carry the current month; TotalEnergySensor and TotalCostSensor publish neither.

- Command: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D6/s11/probes.py`
- Value: 1 text on accumulators contradicted by their own attributes; with `--perturb`: 0
- Fix: Publish the month on the totals, or name the attributes only where _ledger_line is set.

### D6-s11-03 (low): store.py: an unread store is said to stay blocked until a restart; any later read lifts it

_unread_text says nothing is saved over the stored file until a restart reads it; the next successful async_load, such as an entry reload's, clears the block and saves resume.

- Command: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D6/s11/probes.py`
- Value: 1 text contradicted by a save after a second read; with `--perturb`: 0
- Fix: Say 'until it is read again (a reload or a restart)'. Resembles D6-s11-12, which names the stored-field reasons, not this message.

### D6-s11-04 (low): nb.json: 26 statements in 36 units that production contradicts when driven

26 statements of nb.json (36 ledger units with repeats and variants) do not hold: retries, combi store limits, the radiator share's 0 and 1, the wood credit, on/off detection, off and holiday windows, a 'permanent' band violation, the causes named for repeated solve failures, surplus heating against export, what repeated element use means and others.

- Command: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D6/s11/probes.py`
- Value: 26 distinct statements of nb.json contradicted by driven production code; with `--perturb`: 0
- Fix: Correct the Norwegian sentences, and the same sentences in en.json, strings.json and the other languages, from which all but one (the name of the Duty under way sensor) are translated. Resembles D6-s11-14 (fifty-four further statements of this file), whose list this seat did not see.
- solve_failures notice: four runs without prices count 0 failures, four with a lost weather feed 0, four with a raising solver 4 and the notice
- solar_pv: flat import price 1.0; surplus heated with is 21.78 kWh at compensation 0, 7.29 at 1.0 and 0.00 at 3.0
- immersion feedback: element runs only in disinfection cycles every 3 days book 5 runs and a 2 K margin; every 7 days 3 runs and no margin
- `translations/nb.json#6544cf04bb`: "0 betyr at all varme går til gulvplaten, 1 betyr at alt går til radiatorene." In the code: with both floors' emitters answered, 0 and 1 are read as the floor area's share (0.5 by default). Probe: `probes.py radiator_share_ends_mean_none_and_all`
- `translations/nb.json#e45a72ff77`: "Med vedkjel og uten totankmodellen er denne føleren også varmepumpesiden av vedblandingen: uten den gir et bål ingen kreditt i planen, med mindre bufferen er en kombitank med en varmtvannsføler som gi" In the code: a combi store with only the hot water probe has no buffer level, so the fire earns no credit. Probe: `probes.py combi_hot_water_probe_credits_fire`
- `translations/nb.json#e45a72ff77.1`: "Med vedkjel og uten totankmodellen er denne føleren også varmepumpesiden av vedblandingen: uten den gir et bål ingen kreditt i planen, med mindre bufferen er en kombitank med en varmtvannsføler som gi" In the code: a combi store with only the hot water probe has no buffer level, so the fire earns no credit. Probe: `probes.py combi_hot_water_probe_credits_fire`
- `translations/nb.json#a99cf8ab3e`: "På registrerer kjelen og vedinnstillingene." In the code: the answer stores only wood_furnace_enabled; no wood type, packing, price or efficiency. Probe: `probes.py furnace_records_wood_settings`
- `translations/nb.json#848bb463ce`: "Pumpens feilalarm (Tuya-integrasjonens Fault Alarm, GCHV-pakkens HP Alarm), foreslås bare mens denne plassen er tom. Å beholde den setter optimalisererens læring på pause mens pumpen melder feil, og f" In the code: the setup page reads a device only; no device table or name rule maps the GCHV HP Alarm. Probe: `probes.py gchv_alarm_suggested_from_a_device`
- `translations/nb.json#12882b1db0`: "Du gjennomgår hver verdi i neste trinn før noe lagres." In the code: the next page is the device pre-fill; the values are reviewed one page later. Probe: `probes.py review_is_the_next_step`
- `translations/nb.json#2a593bef13`: "Du går gjennom hver verdi i neste steg før noe lagres." In the code: the next page is the device pre-fill; the values are reviewed one page later. Probe: `probes.py review_is_the_next_step`
- `translations/nb.json#e45a72ff77.2`: "Med vedkjel og uten totankmodellen er denne føleren også varmepumpesiden av vedblandingen: uten den gir et bål ingen kreditt i planen, med mindre bufferen er en kombitank med en varmtvannsføler som gi" In the code: a combi store with only the hot water probe has no buffer level, so the fire earns no credit. Probe: `probes.py combi_hot_water_probe_credits_fire`
- `translations/nb.json#e017cfb565`: "Samme grammatikk som de vanlige tidsrommene." In the code: the holiday field accepts day selectors and drops them: the windows are merged for every day. Probe: `probes.py holiday_grammar_same`
- `translations/nb.json#b395b9b0f8`: "I et hus med to etasjer må du også svare på begge spørsmålene om oppvarming på siden Bygningstype og varmeavgivere; uten dem endres ingenting." In the code: with a hand-set or read valve the outlet sensor moves the planned valve curve without those answers. Probe: `probes.py outlet_sensor_idle_without_emitter_answers`
- `translations/nb.json#96d1965b77`: "Uten totankmodellen hentes varmepumpesiden av blandingen fra temperatursensoren for buffertanken: er den ikke satt, gir et bål ingen kreditt med mindre en kombitanks varmtvannsføler gir en verdi." In the code: a combi store with only the hot water probe has no buffer level, so the fire earns no credit. Probe: `probes.py combi_hot_water_probe_credits_fire`
- `translations/nb.json#1414740e36`: "Automatisk avgjør ut fra de tilordnede entitetene: en strømbryter pluss et settpunkt og ingen frekvensentitet regnes som på/av, alt annet som modulerende." In the code: a power switch without a frequency counts as on/off with or without a set-point. Probe: `probes.py switch_alone_counts_as_on_off`
- `translations/nb.json#a111f3591d`: "Har du solceller, slår det å varme varmtvann eller bufferen fra overskuddsproduksjon det å eksportere den til kompensasjonssatsen." In the code: only while the compensation is under the import price; the form takes 0 to 10 per kWh and above the import price the plan moves heating out of the surplus. Probe: `probes.py surplus_heating_beats_export`
- `translations/nb.json#a99cf8ab3e.1`: "På registrerer kjelen og vedinnstillingene." In the code: the answer stores only wood_furnace_enabled; no wood type, packing, price or efficiency. Probe: `probes.py furnace_records_wood_settings`
- `translations/nb.json#9b476ac2c1`: "Sonden og sveipen kjører varmepumpen til ytterpunktene av området i opptil to og en halv time og setter varmtvann på pause i mellomtiden." In the code: a sweep serves hot water, not the sweep level, while the tank is under its start temperature. Probe: `probes.py sweep_pauses_hot_water`
- `translations/nb.json#763e9533a2`: "Mens Optimalisering aktiv er på, skrives enhver endring i disse entitetene som optimalisereren ikke gjorde tilbake med en gang; slå Optimalisering aktiv av for å endre pumpen for hånd." In the code: a cooling mode set by hand is left alone: nothing is written while the mode reads cooling. Probe: `probes.py cooling_set_by_hand_written_back`
- `translations/nb.json#67238e3379`: "Med Styring av pumpedrift satt til Styr og varmtvann planlagt får en varmtvannslading som pumpen selv startet fortsette den korteste varmtvannsperioden i stedet for å bli avbrutt av neste skriving for" In the code: a change to defrost, or to no reading, keeps the hot-water leg; only another duty or idle ends it. Probe: `probes.py kept_charge_ends_when_the_sensor_leaves_hot_water`
- `translations/nb.json#32adb30782`: "Når tankens elektriske elkolbe stadig trer inn, varmer ikke planen vannet tidlig nok." In the code: element runs inside disinfection cycles are booked too: with a cycle every three days the margin rises by 2 K although no charge came late. Probe: `probes.py element_use_means_late_heating`
- `translations/nb.json#6544cf04bb.1`: "0 betyr at all varme går til gulvplaten, 1 betyr at alt går til radiatorene." In the code: with both floors' emitters answered, 0 and 1 are read as the floor area's share (0.5 by default). Probe: `probes.py radiator_share_ends_mean_none_and_all`
- `translations/nb.json#6544cf04bb.2`: "0 betyr at all varme går til gulvplaten, 1 betyr at alt går til radiatorene." In the code: with both floors' emitters answered, 0 and 1 are read as the floor area's share (0.5 by default). Probe: `probes.py radiator_share_ends_mean_none_and_all`
- `translations/nb.json#9b476ac2c1.1`: "Sonden og sveipen kjører varmepumpen til ytterpunktene av området i opptil to og en halv time og setter varmtvann på pause i mellomtiden." In the code: a sweep serves hot water, not the sweep level, while the tank is under its start temperature. Probe: `probes.py sweep_pauses_hot_water`
- `translations/nb.json#32adb30782.1`: "Når tankens elektriske elkolbe stadig trer inn, varmer ikke planen vannet tidlig nok." In the code: element runs inside disinfection cycles are booked too: with a cycle every three days the margin rises by 2 K although no charge came late. Probe: `probes.py element_use_means_late_heating`
- `translations/nb.json#43ff22468b`: "ukjent når pumpen lager varmtvann: velg sensoren for pågående oppgave" In the code: the field is labelled 'Pågående drift'. Probe: `probes.py named_sensor_is_the_label`
- `translations/nb.json#24950421a3`: "De vanlige mistenkte er tapt pris- eller værforbindelse, eller en feil i loggen fra selve løseren." In the code: a run without prices returns no_prices and a lost weather feed is planned on stale data: neither is counted as a failed run, only an error raised in the run is. Probe: `probes.py lost_connection_reaches_the_failure_notice`
- `translations/nb.json#573a57bbce`: "Skrivingen prøves på nytt ved hver oppdatering, og dette varselet fjernes av seg selv så snart en går gjennom." In the code: after two refused ON writes the switch is not tried again in that cycle; the notice stays. Probe: `probes.py write_retried_every_update`
- `translations/nb.json#3563c32305`: "Der av-tidsrom ikke gir pumpen et sammenhengende tidsrom som er langt nok til å holde temperaturen, planlegges ingen syklus før det åpner seg et: forkort av-tidsrommene." In the code: the cycle is placed on any free step; the length of the free stretch is not tested. Probe: `probes.py no_cycle_planned_without_long_stretch`
- `translations/nb.json#3563c32305.1`: "Der av-tidsrom ikke gir pumpen et sammenhengende tidsrom som er langt nok til å holde temperaturen, planlegges ingen syklus før det åpner seg et: forkort av-tidsrommene." In the code: the cycle is placed on any free step; the length of the free stretch is not tested. Probe: `probes.py no_cycle_planned_without_long_stretch`
- `translations/nb.json#e5bef4f434`: "Det er for langt under {legionella_temp} °C til at syklusen teller som en desinfeksjon: den kjører fortsatt, ingenting godskrives, og den prøves på nytt omtrent en dag senere, eller først etter et hel" In the code: with a tank sensor the cycle stalls at the written temperature and the next try waits a whole interval. Probe: `probes.py off_step_retried_next_day`
- `translations/nb.json#57dcaaec1a`: "Det er tillatt og ingenting er galt: hver {interval_days}. dag tas tanken opp til {legionella_temp} °C for syklusen, og resten av tiden lades den aldri over {setpoint} °C." In the code: on a combi store the everyday charge limit is raised above the set-point for the tap minimum. Probe: `probes.py never_charged_above_setpoint`
- `translations/nb.json#9beb21af87.1`: "Ingenting er ødelagt — optimalisereren priser disse grensene i stedet for å håndheve dem, så planen fortsetter å kjøre, bare i permanent lett brudd på et bånd den aldri kan tilfredsstille." In the code: the plan stays inside the minimum and maximum; only a minimum above the maximum cannot be satisfied. Probe: `probes.py contradicted_band_is_permanently_violated`
- `translations/nb.json#9beb21af87.2`: "Ingenting er ødelagt — optimalisereren priser disse grensene i stedet for å håndheve dem, så planen fortsetter å kjøre, bare i permanent lett brudd på et bånd den aldri kan tilfredsstille." In the code: the plan stays inside the minimum and maximum; only a minimum above the maximum cannot be satisfied. Probe: `probes.py contradicted_band_is_permanently_violated`
- `translations/nb.json#9beb21af87.3`: "Ingenting er ødelagt — optimalisereren priser disse grensene i stedet for å håndheve dem, så planen fortsetter å kjøre, bare i permanent lett brudd på et bånd den aldri kan tilfredsstille." In the code: the plan stays inside the minimum and maximum; only a minimum above the maximum cannot be satisfied. Probe: `probes.py contradicted_band_is_permanently_violated`
- `translations/nb.json#9beb21af87.4`: "Ingenting er ødelagt — optimalisereren priser disse grensene i stedet for å håndheve dem, så planen fortsetter å kjøre, bare i permanent lett brudd på et bånd den aldri kan tilfredsstille." In the code: the plan stays inside the minimum and maximum; only a minimum above the maximum cannot be satisfied. Probe: `probes.py contradicted_band_is_permanently_violated`
- `translations/nb.json#2462f9ab4f`: "Frosset: lagret modus kan ikke modelleres på dette oppsettet mens bryteren er på og kilden tilgjengelig" In the code: the reason is published for any refused layout, also while manual control is on and the source is not available. Probe: `probes.py refused_reason_while_manual`
- `translations/nb.json#4dfa0bf497`: "Omtrent 0,02 kWh/°C per m² oppvarmet areal for et tømmerhus; tunge gulv regnes i stedet under slab_thermal_mass." In the code: in a one-zone radiator house the heavy floor is added to house_thermal_mass. Probe: `probes.py heavy_floor_counted_in_slab`
- `translations/nb.json#16e8b55827`: "0,0 = alt gulvvarme, 1,0 = alle radiatorer." In the code: with both floors' emitters answered, 0 and 1 are read as the floor area's share (0.5 by default). Probe: `probes.py radiator_share_ends_mean_none_and_all`

## Non-findings

- Every unit of the seat has one well-formed ledger row, and a planted sentence is refused (D6.M3). rc 0, unrowed=0 orphan=0 malformed=0 plant_refused=1. `python3 tools/audit/text_ledger.py check --dim D6 dev/audit/rounds/round13/D6/s11/LEDGER.tsv --plant --seat D6-s11 --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- nb.json 'høyst seks tideler av en grad per uke' (learned heat curve) holds. check.curve_creeps_over_six_tenths: largest fall in any 7 days 0.600 K. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D6/s11/probes.py`
- known open D6-s11-12 still reproduces. known.unreadable_day_counts_warn: stored ['bad', 2], loaded [0, 0], 0 warnings; the reasons now stand in store_schema.py. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D6/s11/probes.py`
- The off-window sentence also fails on a whole solve. solve.solve_plans_a_cycle_between_off_windows: one step tagged legionella with no free stretch over 15 minutes. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D6/s11/probes.py`
- nb.json on the comfort weight at 5, 10 and 20 holds. mean drift falls at each step in all six cells; floor heating at 0 C: 0.338/0.195/0.118 K. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D6/s11/decide.py`
- nb.json on the priced floor holds. prices times 1 to 1000: no planned step under the daytime floor. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D6/s11/decide.py`
- Every label key of nb.json exists in production, with en.json's figures and placeholders. label_mismatch=0. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D6/s11/ledger.py dev/audit/rounds/round13/D6/s11/evidence/units.txt`
- The production line each confirmed claim rests on is in the named file. anchor_gone=0, true=3793. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D6/s11/ledger.py dev/audit/rounds/round13/D6/s11/evidence/units.txt`

## Harnesses

- `probes.py` (baseline and `--perturb` output under `evidence/`)
- `ledger.py` (writes `LEDGER.tsv`)
- `decide.py` (solves and model steps, `evidence/decide.txt`)
- `build_report.py` writes this file and REPORT.json

## Not finished

- D6.M2: 1 unit(s) (a6be9167a0): typical houses: decide.py finds no floor-heated preset within a factor 2 of all four defaults (best 2.08), and no measured house is in the tree to say which is typical.
- D6.M2: 2 unit(s) (8c0f2da680, 8c0f2da680.1): the meaning of 7 in register 601: searched three times, no register map that lists it was found, and no unit is here.
- D6.M2: 3 unit(s) (180637950c, 4fedb440d1, bcb0b628ad): the behaviour of a Luxtronik or similar controller: community sources support the 600 s drop and the hysteresis rule, none the rest of the sentence; no maker document found and no unit is here.
- D6.M2: 1 unit(s) (7a088fda1e): a count of Swedish grid companies: searched three times; about 30 billed households for peaks in spring 2026 and 6 to 13 of 28 to 30 checked still do, whether that is 'many' is not decided, and the price lists cannot be fetched (network policy).
- D6.M2: 3 unit(s) (777adc5251, f196d554fb, 0c1c339918): how most Swedish tariffs average, and on which days: searched three times; the sources say three to five hours and disagree by company, none counts them, and the price lists cannot be fetched (network policy).
- D6.M2: 1 unit(s) (92f411bc73): a ranking of every saving a heating system can make: it turns on whether a week is compared with a week or with a season, which the sentence does not say.
- D6.M2: 2 unit(s) (b2f4048ba1, b2f4048ba1.1): a share of heat curves: searched, no source gives one.
- D6.M2: 1 unit(s) (41f01d84d9): how often a wrong entity is the cause on real pumps: no field record is in the tree and none was found.
- D6.M2: How far the true rows reach: helpers chose the deciding line of most of them and ledger.py confirms that it is there, which is not a run of the behaviour. I re-read 70 drawn at random: none was wrong, and in about 15 the line decides only part of the sentence.
- D6.M1: Handed-over items outside this seat's cells were not measured: they belong to the seats that hold those files.

## Exposure

Two sessions; the second took the 43 units the first left open. Read no docs, opened no GitHub page and read no earlier round. The task text listed the known-open findings. Helper agents proposed the deciding line of each claim; every refutation was driven here. General facts were looked up by web search, whose results also listed pull requests of this repository (titles and a search engine's extract, not opened or used); tags v5.1.6 and v5.1.7 were read for one sentence about them.

## Leads

- D6-s3, custom_components/heatpump_optimizer/translations/en.json, the sentences of probes.py's nb group except setup_check_reason.duty_not_known: The sentences finding D6-s11-04 refutes in nb.json stand in this file too; check each against the same probe.
- D6-s2, custom_components/heatpump_optimizer/strings.json, the sentences of probes.py's nb group except setup_check_reason.duty_not_known: The sentences finding D6-s11-04 refutes in nb.json stand in this file too; check each against the same probe.
- D6-s8, custom_components/heatpump_optimizer/translations/sv.json, the sentences of probes.py's nb group except setup_check_reason.duty_not_known: The sentences finding D6-s11-04 refutes in nb.json stand in this file too; check each against the same probe.
- D6-s6, custom_components/heatpump_optimizer/translations/de.json, the sentences of probes.py's nb group except setup_check_reason.duty_not_known: The sentences finding D6-s11-04 refutes in nb.json stand in this file too; check each against the same probe.
- D6-s9, custom_components/heatpump_optimizer/translations/da.json, the sentences of probes.py's nb group except setup_check_reason.duty_not_known: The sentences finding D6-s11-04 refutes in nb.json stand in this file too; check each against the same probe.
- D6-s10, custom_components/heatpump_optimizer/translations/fi.json, the sentences of probes.py's nb group except setup_check_reason.duty_not_known: The sentences finding D6-s11-04 refutes in nb.json stand in this file too; check each against the same probe.
- D6-s3, custom_components/heatpump_optimizer/translations/en.json, options.error.freq_control_needs_modulating: It sends the user to 'House and heating system', a page name no menu has; the field is on Thermal model (expert) under Heating system & building.
