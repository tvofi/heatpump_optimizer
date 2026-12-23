# D6-s8, round 12: claims of sv.json and RELEASE_NOTES.md

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`. Scope: `custom_components/heatpump_optimizer/translations/sv.json` and `RELEASE_NOTES.md`, steps D6.M1, D6.M2 and D6.M3.

## Method

`text_ledger.py units` lists 3893 units (3250 in sv.json, 643 in RELEASE_NOTES.md). Each has one row in `LEDGER.tsv`; 2556 are claims. A claim's verdict is what its check in `checks/part<N>.py` returned when it ran, or what `rn_checks.py` and `rn_history.py` read from the release tags; none is typed by hand. Every false row was then read a second time against the deciding code with the aim of showing the sentence true, and rows that failed that reading were withdrawn.

| file | true | false | unverifiable | no claim |
|---|---|---|---|---|
| sv.json | 1788 | 69 | 165 | 1228 |
| RELEASE_NOTES.md | 497 | 7 | 30 | 109 |

## Findings

### D6-s8-01 (medium): sv.json: 46 distinct sentences say something the code does not do

69 units (46 distinct sentences) of translations/sv.json are false of the code in a reachable configuration. Among them: the hot-water tank help carries the characters "真的" in the middle of a Swedish sentence; the disinfection-switch repair says the write is retried on every update, while it is tried twice per boost; the off-step disinfection notice says it clears itself, while the reload that saves the new temperature leaves it standing; the currency repair says the money fields are labelled in the Home Assistant currency, while they are labelled in the feed's; the fault repair says the optimizer switches the pump on again within a minute, while it does so at the next cycle; the lower-floor notice points to the wrong options page. About half are false only in a narrower configuration (for example a 14-day disinfection interval, or a refused Tibber token); the second reading classed 23 sentences so.

Cause: The sentences were written for the default path and not re-read against the later branches; most say the same in en.json, so the translation carries the source text's error. A few are errors of the Swedish text alone.

Measured: 69 units, by `REPO=<full clone> PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s8/ledger.py`. Perturbation: disinfection.ON_ATTEMPTS_PER_BOOST = 10**9 in memory (dev/audit/rounds/round12/D6/s8/perturb.py): the retry the Swedish repair text promises then happens and its row turns true; observed 10 -> 9 false sentences of part 1.

Fix scope: Correct each false sentence in sv.json, and the same sentence in strings.json, en.json and the other translations where it says the same; where the text states the wanted behaviour (the disinfection switch retry, the notices that do not clear after a reload), decide between the text and the code.

| unit | key | Swedish text | what the code does |
|---|---|---|---|
| `5314644b16` | `config/step/temperature/data_description/max_temperature` | Prissatt på samma sätt som miniminivån och lika fast vid alla verkliga priser. | FALSE: _comfort_terms_batch prices overshoot 5*x^2 only, undershoot 10*x^2 + 2*x (_COMFORT_FLOOR_L1): at 0.05 K max is ~10x weaker than min, at 1 K 25 vs 60 |
| `18b77dc05a` | `config/step/dhw/data_description/dhw_enabled` | Lämna av om värmepumpen inte真的värmer en beredare — övriga fält gäller bara när denna är på. | FALSE (garbled): the string contains CJK characters 真的 in place of 'verkligen'; the gating fact itself holds (dhw_enabled_from_config) |
| `bf9d15ecaf` | `config/error/day_window_empty` | Dagen skulle sluta innan den börjar, så ingen dagperiod blir kvar alls. | comfort_band.violations refuses start>=end, so start==end (6/6) gets 'ends before it starts'; EN says 'at or before' |
| `3c3c726efe` | `config/error/stored_value_out_of_range` | Det här värdet ligger utanför det intervall fältet normalt godtar. | assistant_flow._recheck_kept_errors: 1.3 within 0-10 (off step 0.5) returns stored_value_out_of_range |
| `6d0ecb4c45` | `config/error/stored_value_out_of_range` | Intervallet har vidgats så att sidan ändå går att spara – kontrollera värdet och ändra det om det ser fel ut. | same path: nothing widened and the review page does not save (assistant_flow._recheck_kept_errors) |
| `f9a4815794` | `config/error/prefill_device_unreadable` | Dess integration har ingen mappning här ännu, eller så har ingen av dess entiteter något värde. | async_step_device_prefill: mapped device with values but no suggestion (or below qualifies()) gets prefill_device_unreadable |
| `aae493600f` | `config/error/assistant_bad_format` | Svaret kunde inte tolkas som ett hpo-suggest/1 JSON-objekt. | async_step_assistant_setup: well-formed hpo-suggest/1 reply with only refused keys gets assistant_bad_format |
| `cc241acb04` | `config/error/assistant_ai_task_unavailable` | Ingen AI Task-entitet som kan generera data är tillgänglig. | async_answer_from_ai_task: vol.Invalid with a capable entity present -> 'unavailable' |
| `e67aaaebb9` | `exceptions/run_optimization_solve_failed/message` | Optimeringen kördes inte för {entry_ids}: lösaren misslyckades; felet finns i integrationens logg | async_optimize_now: tibber_auth_failed (refused token) maps to solve_failed -> 'the solver failed' although nothing was solved |
| `15c7aa5c25` | `exceptions/restore_learned_snapshot_no_snapshot/message` | Ingen inlärd ögonblicksbild uppfyller kraven för återställning för {entry_ids}: en ögonblicksbild kräver friska indata och noggrannhet inom bandet när den togs | handle_restore_snapshot: factory-reset undo point exists but unload refused -> restore_learned_snapshot_no_snapshot ('no snapshot qualifies') |
| `5526601769` | `options/step/entities/sections/indoor/data_description/space_setpoint_power_feedback` | Av skriver inkommande vatten plus höjningen. | FALSE: feedback off writes the level map (inlet+lift=35 only at minimum; 55 at full level), pump_arbiter._flow_target |
| `40106ae90f` | `options/step/entities/sections/indoor/data_description/space_setpoint_low_limit_entity` | Med den skickar Följ planerad effekt efter uppmätt förbrukning aldrig ett värde under det, i stället för att hitta gränsen först när styrenheten kapar en skrivning. | FALSE: start hold writes the open-loop base 35 below a low limit of 45 (pump_arbiter._feedback returns base) |
| `8cf29e78cf` | `options/step/entities/sections/indoor/data_description/space_setpoint_low_limit_entity` | Används bara av det alternativet; lämnas den tom ändras ingenting. | FALSE: frost hold _hold_floor_c raises to the low sensor (40, not 25) with the loop off |
| `18408e2c9c` | `options/step/building/sections/room_source/data_description/room_source_a_rated_kw` | Märkeffekt (kW) utan effektmätare och övre gräns för lagrad avgivning. | FALSE: rated_kw is used for flag-only instant sources but never caps stored output (room_source.slot_forecast step_cap=max(release, rated), line 649; _step_stored ignores it) |
| `a3c0c1fb37` | `options/step/tuning/sections/risk/data_description/confidence_margins_enabled` | Med detta på höjs komfortgolvet med exakt det förväntade felet — begränsat till 0,8 °C och krympande mot noll när träffsäkerheten förbättras — så djupa prisridande svalningar tas bara där modellen förtjänat förtroendet. | coordinator._confidence_margins = min(sigma*(1-trust), 0.8): sigma 0.6, trust 0.5 gives 0.3, not 'exactly the expected error' (coordinator.py ~8880) |
| `ebaa498e93` | `options/step/entities_metering/sections/meters/data_description/heat_pump_heat_energy_entity` | En mätare som också räknar varmvatten delas upp med driftlägesentiteten, efter den tid pumpen värmde huset och tanken; utan en sådan, eller i ett kombinerat läge, räknas inte en timme som värmde tanken som husvärme. | FALSE: the actual-duty entity also splits the hour (heat_energy.observed_duty served first), with no mode entity or a combined mode |
| `510142693b` | `options/step/entities_metering/sections/meters/data_description/heat_pump_power_entity` | Med den blir verkningsgraden mätbar, de beräknade kostnaderna får något att stämmas av mot, och en vedpanna kan upptäckas säkert. | FALSE: power meter alone gives accuracy.cop_observability == not measurable (needs metered heat) |
| `86dc1df450` | `options/step/rooms/data_description/room_lift_enabled` | Det ger vika för Ekonomiläge, öppet fönster, borta, helgdag, en manuellt planerad värmeperiod och tvåzonsmodellen. | rooms.resolve gate 'holiday' means a holiday-calendar date (lov), not a Swedish helgdag: 25 Dec with no calendar still lifts (rooms.py:322-332) |
| `631385cb8b` | `options/step/entities_pump/data_description/pump_duty_mode` | Av (standard) skriver aldrig pumpens driftläge eller börvärden. | FALSE: with no_cooling_circuit on, supply_hold.return_heating writes Heating to the mode select while duty control is Off |
| `295f96ed74` | `options/step/entities_pump/data_description/pump_duty_mode` | Observera skriver inte heller något och för en 24-timmarslogg, i diagnostiken, över vilken uppgift varje planerat steg bad om och vad pumpen gjorde (från effektentiteten, driftläget och tanktemperaturen). | FALSE: same, supply_hold.return_heating writes the mode in Observe; ledger part ok |
| `b3cf48af65` | `options/step/entities_pump/data_description/pump_duty_mode` | Styrning skriver driftläget ovan (bara varmvatten på steg med bara varmvatten, bara värme på steg med bara rumsvärme, oförändrat på vilande steg; på ett steg som planerar båda bara varmvatten under stegets varmvattendel och sedan värme, där en andel under 5 minuter går till den andra uppgiften; de kortaste perioderna nedan förlänger eller slår ihop perioder, och pumpen lämnar varken en varmvattenperiod, eller en värmeperiod mellan två varmvattenperioder, tidigare eller går in i en som planen håller kortare; Värme + varmvatten medan en boost eller en legionellacykel kräver båda, och närhelst planen inte styr), varmvattnets börvärdesentitet (varmvattnets börvärde från varmvattensidan, eller legionellatemperaturen under en cykel) och rumsvärmens börvärdesentitet (för ett framledningsbörvärde ett mål som följer den planerade effekten — värmeframledningen (55 °C, eller Högsta framledning vid värme) vid full effekt, mot 5 °C (eller Minsta höjning över inkommande vatten) över den första färska avläsningen av värmepumpens retur, ackumulatortanken, golvreturen eller ventilens utlopp (35 °C när ingen är inställd) vid moduleringsgolvet — på steg som värmer huset, 25 °C på steg som inte gör det (20 °C för ett Returtemperatur-börvärde, eller entitetens eget minimum om det är högre), och 35 °C eller värmekurvan, det som är högst, när planen inte styr; för ett inomhusbörvärde den planerade rumstemperaturen). | FALSE: with learned hot-water->heating stop duty_switch.served_leg serves heating FIRST on a both step (duty_legs.leg_rule) |
| `6ddd97ceb7` | `options/step/entities_pump/data_description/pump_duty_mode` | Där driftläget saknar ett läge för bara en uppgift, som i GCHV Modbus-paketet, sänks i stället den andra uppgiftens börvärde: varmvattnets till 30 °C, ett framledningsbörvärde till samma 25 °C (20 °C för Returtemperatur), ett inomhusbörvärde till 5 °C, aldrig under entitetens eget minimum. | FALSE: tank 20 C: hot-water set-point lowered to 20, not 30 (pump_arbiter._dhw_gate_c = min(30, tank+hysteresis)) |
| `4ea799204b` | `options/step/entities_pump/data_description/pump_duty_mode` | Medan Optimeraren aktiv är på skrivs varje ändring av entiteterna som optimeraren inte gjorde tillbaka direkt; stäng av Optimeraren aktiv för att ändra pumpen för hand. | FALSE: a hand-set Cooling mode is left alone (pump_arbiter.desired returns no writes in cooling mode) |
| `f23dafe09c` | `options/step/entities_pump/data_description/heat_pump_backup_heater_entity` | Värmen räknas fortfarande: det är verklig värme in i huset, och husets inlärning fortsätter. | FALSE: with a power meter, _interval_space_power returns None while backup heater on, so the house heat-loss learner gets no interval |
| `b47550e229` | `options/step/hot_water_tank/sections/tank/data_description/shower_flow_lpm` | Används bara för att räkna om tankens innehåll till duschminuter på sensorn DHW Mixed Water. | shower flow only feeds shower minutes, but the Swedish UI names that sensor 'Varmvatten blandat', not 'DHW Mixed Water' |
| `f38cfbdd18` | `options/step/hot_water_tank/sections/disinfection/data_description/dhw_disinfection_switch_entity` | I läget observera läses bara dess tillstånd och visas bland varmvattensensorns attribut; i läget styra slår integrationen på den när en desinfektionscykel börjar och av den när cykeln är slut. | DisinfectionSwitch.view() reaches coordinator.data (coordinator.py:7738) but no sensor attribute carries its state: sensor.py never reads dhw_disinfection_switch (DHWTemperatureSensor.extra_state_attributes, sensor.py:1278-1301) |
| `3d39cdc020` | `options/step/hot_water_tank/sections/disinfection/data_description/dhw_elastic_legionella_enabled` | Låt legionellacykeln köras en dag eller två tidigare när elen är ovanligt billig, i stället för att alltid vänta till sista dagen. | _dhw_legionella_due: runs any time after min interval; interval 14 d, default min 5 d => 9 days early (dhw_planner.py:614-619). True only at defaults 7/5 |
| `b069742773` | `options/step/grid_fees/data_description/grid_fee_rules` | En regel per rad, till exempel "Nov-Mar Mån-Fre 06:00-22:00 = 0.25". | parse_rules turns newlines into commas and reads digit,digit as a decimal comma (grid_fee.py:255-258): two lines '= 0.1' / '06:00-22:00 = 0.2' are refused (invalid_grid_fee_rules) |
| `c813169c21` | `options/step/learning_features/sections/weather/data_description/outage_recovery_enabled` | Med detta på öppnar ett långt uppehåll i uppdateringarna ett tvåtimmarsfönster där effektavgiften tas på allvar från första kW och varmvattnet köar 45 minuter bakom husvärmen, om inte tanken är riktigt låg. | coordinator._solve_hubs sets threshold 0 only when no peak is recorded yet (np.isfinite test, coordinator.py:6138); with 6 kW peaks the tariff is NOT taken seriously from the first kW |
| `fbd29d6603` | `options/step/factory_reset/description` | Välj vad som ska återställas: - **Inställningar**: varje inställning på de här sidorna (komfort, varmvatten, priser och avgifter, den termiska modellen, lägen och funktioner) återgår till sitt standardvärde. | factory_settings keeps ecl110_mqtt_qos/retain (and other _WIRING keys), which are settings on these pages (entry_config.py:515-536) |
| `c7729de85e` | `options/error/pv_forecast_no_unit` | Prognosserien saknar en godkänd effekt- eller energienhet (W, kW, MW, mW, Wh, kWh eller MWh). | pv_forecast._unit_scale: Wh/kWh/MWh only for forecast_kind=period; a sample series in Wh gets pv_forecast_no_unit (narrow path) |
| `04f374be2c` | `selector/wood_packing/options/packed` | Tvad (travad) | wood_fuel packing 'packed' is stacked wood ('travad'); 'tvad' means washed |
| `836bc487ce` | `issues/price_feed_stale/description` | Den här notisen försvinner av sig själv när en hämtning lyckas. | coordinator._tibber_fetch_recovered clears only if _tibber_outage_cycles>0; after an entry reload (e.g. new price entity/token) a successful fetch leaves the notice (coordinator.py:6798) |
| `fee013550d` | `issues/solve_failures/description` | De senaste {count} optimeringskörningarna misslyckades, så integrationen visar fortfarande — och agerade tills nyligen på — en plan beräknad {last_success}. | _note_solve_failure raises at 3rd failure; at 15-min interval that is 45 min, below plan_stale limit 90, so the plan is still actuated, not 'until recently' (coordinator.py:673, :808) |
| `fa157cfb46` | `issues/dhw_disinfection_write_failed/description` | Skrivningen görs om vid varje uppdatering, och meddelandet försvinner av sig självt så snart en går igenom. | ON writes are capped at ON_ATTEMPTS_PER_BOOST=2 per boost: 6 updates give 2 calls, not 6 (disinfection.py turn_on) |
| `b0eefd9bcc` | `issues/dhw_legionella_off_step/description` | Meddelandet försvinner av sig självt när inställningen ligger på ett steg. | OffStepNotice.check returns early when signature==None on a new instance (legionella.py:109); after the options save reloads the entry the notice is not cleared |
| `760fffc3bd` | `issues/price_currency_mismatch/description` | Beloppsfälten i alternativdialogen är märkta {configured}, men nätavgifter, avtalspriset och vedpriset ska också anges i {feed}. | options money fields are labelled in the feed currency (EUR/kWh on a SEK instance), currency.figure_currency (currency.py:77), not {configured} |
| `dfc0d1dac1` | `issues/lower_floor_modelled/description` | Ange "Givare för temperaturen på nedre plan" under zonalternativen så sluts den kretsen; då försvinner meddelandet. | the field 'Givare för temperaturen på nedre plan' is on the options page 'Givare och entiteter' (page 'entities'), not under any zone page (config_flow.py:1598) |
| `dac4364af3` | `issues/dhw_setpoint_below_disinfection/fix_flow/step/confirm/description` | Det här skriver minst {target} °C till den enheten, desinfektions- eller minimumtemperaturen som redan är konfigurerad. | Fix writes the floor bounded by the entity max: max 55, target 60 -> writes 55 (setpoint_check.py:186, repairs.py) |
| `5a027e5294` | `issues/pump_fault_hold/description` | För att slå av eller på pumpen för hand, stäng först av Optimeraren aktiv, annars slår optimeraren på den igen inom en minut. | user-off switch with plan ON: the 1-min tick writes only on a changed or held command, arbiter.apply skips an off pump; next ON is the cycle (default 30 min) (pump_arbiter.py:2160) |
| `93fa84b48e` | `issues/pump_write_ignored/description` | Så länge Optimerare aktiv är på är optimeraren den enda som skriver till pumpen: den skickar värdet igen var femte minut, och meddelandet försvinner så snart pumpen behåller det. | quotes 'Optimerare aktiv'; the switch is labelled 'Optimeraren aktiv' (entity.switch.optimizer_active.name) |
| `57ec6c020a` | `issues/pump_write_ignored/description` | Stäng av Optimerare aktiv först om du vill ändra pumpen för hand. | quotes 'Optimerare aktiv'; the switch is labelled 'Optimeraren aktiv' |
| `3736e16d4a` | `services/set_thermal_parameters/fields/quiet_silent_windows/description` | Där en styrning kan hålla dem (en brytare som kapacitetsbegränsad entitet, eller värmepumpens eget nattschema) begränsar planen elektrisk effekt inom dem till pumpens uppmätta tystlägestak, annars till den tysta effektfaktorn av märkeffekten; ett reparationsmeddelande visas när ingen styrning kan hålla dem. | FALSE part: measured_ceiling_kw uses the power entity's LIVE reading (any time, silent mode or not) as the ceiling, not a measured silent-mode ceiling; rest (control gating, fraction fallback) holds |
| `afa69514d3` | `services/set_thermal_parameters/fields/silent_mode_power_fraction/description` | Andelen av märkeffekten som värmepumpen behåller inom ett tyst fönster, 0,6 till 1,0 (ett lägre värde höjs till 0,6); ett uppmätt tystlägestak, där pumpen har ett, används i stället. | FALSE part: fraction floor 0.6 holds, but the replacing 'measured silent-mode ceiling' is the power entity's live reading (quiet_windows.measured_ceiling_kw) |
| `b8d0df3410` | `services/restore_learned_snapshot/description` | Rulla tillbaka varje inlärningsmodell till den senaste veckovisa ögonblicksbild som togs medan alla insignaler var friska och prognosträffsäkerheten låg inom sitt band. | newest healthy in-band weekly snapshot holds, but NOT every learner: the duty-switch restart learner (coordinator._learner_snapshot_payloads lacks it) is not rolled back |
| `3b3450c653` | `services/diagnose_interval/description` | Resultatet publiceras på givaren Prognosträffsäkerhet och returneras som tjänstens svar. | sv entity.sensor.prediction_accuracy.name is 'Prognosnoggrannhet', not 'Prognosträffsäkerhet' |

### D6-s8-02 (low): RELEASE_NOTES.md: wrong merge counts, one PR in the wrong release, false change notes

Three of 41 release sections state a merge count that the tags do not give: v11.0.0 says 30 and 31 pull requests were merged, v10.4.11 says 8 and 9 were merged, v10.2.6 says 12 and 11 were merged. v10.2.6 also lists #4207, which was merged after it. Three change notes are false at their own tag: a restored boost is held to its own length, not to two hours (v10.1.16); the learned approach is a lower bound on the hot-water leg minimum, not an addition to it (v10.4.2); #4170 moves no store loader (v10.2.5).

Cause: Two of the three wrong counts equal the merged pull requests less the delivery-record pull request the stamp lists under its own bullet (#4796, #4309). #4207 is listed under both v10.2.6 and v10.3.0 and was merged after v10.2.6.

Measured: 3 release sections with a wrong merge count, of 41, by `REPO=<full clone> python3 dev/audit/rounds/round12/D6/s8/rn_checks.py --counts`. Perturbation: state 31 instead of 30 merges for v11.0.0 in a copy passed with --notes; observed 3 -> 2.

Fix scope: Correct the false rows, and make the stamp count the delivery-record pull request it lists.

| release | text | what the history or code shows |
|---|---|---|
| v11.0.0 | **Round 11 closeout stamp: 30 merges since v10.4.22 (major version per audit-round numbering).** | 31 pull requests merged v10.4.22..v11.0.0 |
| v10.4.11 | **Patch stamp: 8 merges since v10.4.10: user solar forecast sensor option (`#4294`), two-zone lower-zone learner at rest (`#4290`), refreshed setup screenshots and docs (`#4304`), and Antigravity seat tooling (`#4300`, `#4299`, `#4306`).** | 9 pull requests merged v10.4.10..v10.4.11 |
| v10.4.2 | - #4224 The optimizer learns, per install, how long the pump takes to bring the supply temperature up to the tank at the start of a hot-water charge, and raises the hot-water leg minimum by that approach so a short charge is not cut before it delivers heat (#3 | tag v10.4.2 duty_legs.entry_rule: minimum = max(configured, approach), NOT raised BY the approach (10 min with 6 min approach stays 10) |
| v10.2.6 | **Patch stamp: 12 merges since v10.2.5: `set_thermal_parameters` refuses hot-water keys on an install without hot water and takes an optional `entry_id`, setup and health text follows the install's layout, and two catalogue descriptions name the wood-mix probe | 11 pull requests merged v10.2.5..v10.2.6 |
| v10.2.6 | - #4110, #4204, #4207 record: delivery rows. | #[4207] merged after v10.2.6 |
| v10.2.5 | - #4170 The store's cell loaders move into their own seam. | tag diff of #4170 (v10.2.5): only whole= declarations and a night-register bound in store.py/arbiter_record.py; no def moved, no module added |
| v10.1.16 | A length other than two hours is kept across a restart, and a restored boost is held to two hours before any cycle runs. | boost.restore_boost holds a restored BOOST to its OWN length (a 6 h boost stays 6 h); only a restored BLOCK is held to 2 h (also true at tag v10.1.16) |

### D6-s8-03 (medium): Fee rules typed one per line, as the help says, are refused when a line starts with an hour

The Swedish help of grid_fee_rules says "En regel per rad". Two rules that are each accepted alone are refused when the second line starts with a time range: 10 of 30 ordered pairs of six ordinary rules, among them "Nov-Mar Mån-Fre 06:00-22:00 = 0.25" followed by "22:00-06:00 = 0.1". The multi-line field shows an invalid-rules error for text that follows its own instruction.

Cause: grid_fee.parse_rules replaces each newline with a comma and then reads a comma between two digits as a decimal comma, so the rate that ends one line and the hour that starts the next become one token.

Measured: 10 refused pairs of 30, by `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12/D6/s8/fee_rules.py`. Perturbation: parse_rules splits on the newline before it reads commas (fee_rules.py --perturb); observed 0.

Fix scope: Split the text on newlines and semicolons before the decimal-comma rule is applied, with a test that joins valid rules line by line.

## Non-findings

- Units of the two files whose executed check returned True: 1788 units of sv.json and 497 of RELEASE_NOTES.md (`REPO=<full clone> PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s8/ledger.py`)
- Pull requests merged in a release range that its section does not name: 0 over 41 releases (`REPO=<full clone> python3 dev/audit/rounds/round12/D6/s8/rn_checks.py --counts`)
- Option keys removed by a release that says option keys are unchanged; the one removed step id is the options menu "advanced" at v10.4.17, whose note speaks of leaf pages: 0 keys, 0 leaf pages over 8 releases (`REPO=<full clone> python3 dev/audit/rounds/round12/D6/s8/rn_history.py`)
- Backticked names of the release notes that do not occur in the tree at that tag: three group ids and the composed action name heatpump_optimizer.set_boost, none a false claim: 4 names, 0 false (`REPO=<full clone> python3 dev/audit/rounds/round12/D6/s8/rn_checks.py`)
- Letters from another script in the other five translations: 0 strings in da, de, en, fi, nb (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s8/foreign_script.py`)
- Links and anchors in the two files: 0, so no HEAD request was owed (`grep -cE 'https?://|\]\(#' RELEASE_NOTES.md custom_components/heatpump_optimizer/translations/sv.json`)
- Candidate false sentences withdrawn on the second reading because a fair reader takes them as true, among them "golvet" for the temperature floor, "läge" for the valve setting and "Alternativ" for the options flow: 12 rows (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s8/run_checks.py 2 3 5 6 9`)

## Unfinished

- D6.M2: 195 claim rows (165 in sv.json, 30 in RELEASE_NOTES.md) stay unverifiable: no offline check was found or built that decides them; LEDGER.tsv gives the reason per row.
- D6.M2: How far the true rows reach: an evenly spaced sample of 40 true rows of checks/part1.py to part7.py was read again; 25 checks test the whole sentence, 15 test only part of it or read source text, and none was wrong. Rows whose note holds "SRC:" rest on the source of the deciding function rather than on running it. For tooling bullets of the release notes, true means that the pull request was merged in the range and its title or paths share at least two words with the bullet.
- D6.M2: C731 and C735 are not_reached because they also name files outside this round's two; their parts in RELEASE_NOTES.md and sv.json were examined (C276, C464).
- D6.M1: Every other redispatched item names a file outside the two this round assigns to the seat, so it was not measured and is not_reached. The live Pages site is in neither file and was not read.

## Leads

- unknown: `custom_components/heatpump_optimizer/legionella.py` `signature, check`: After an options save reloads the entry, a new notice object starts with signature None and returns before it clears dhw_legionella_off_step, so the repair stands until Home Assistant restarts.
- unknown: `custom_components/heatpump_optimizer/coordinator.py` `_tibber_fetch_recovered`: price_feed_stale is cleared only when this session counted a failed cycle; an entry reload during the outage resets the count, and the repair then stays after prices recover.
- unknown: `custom_components/heatpump_optimizer/disinfection.py` `ON_ATTEMPTS_PER_BOOST`: A refused switch-on is tried twice per boost and then not again, while the repair text promises a retry on every update.
- unknown: `custom_components/heatpump_optimizer/room_source.py` `rated_kw`: The rated output is described as the upper limit of stored release, but the cap is max(release, rated_kw), so it never binds.
- unknown: `custom_components/heatpump_optimizer/sensor.py` `disinfection switch view`: The observed disinfection-switch state reaches the coordinator payload, but no hot-water sensor attribute publishes it, though the help says it is shown there.
- unknown: `custom_components/heatpump_optimizer/strings.json` `the keys listed under D6-s8-01`: Most sentences found false in sv.json say the same in strings.json, en.json and the other translations.
- unknown: `tools/release/stamp.py` `stated merge count`: The v11.0.0 and v10.4.11 counts are one short, each by the delivery-record pull request the section lists last.

## Harnesses

- `dev/audit/rounds/round12/D6/s8/sv_units.py`
- `dev/audit/rounds/round12/D6/s8/run_checks.py`
- `dev/audit/rounds/round12/D6/s8/checks/part1.py`
- `dev/audit/rounds/round12/D6/s8/checks/part2.py`
- `dev/audit/rounds/round12/D6/s8/checks/part3.py`
- `dev/audit/rounds/round12/D6/s8/checks/part4.py`
- `dev/audit/rounds/round12/D6/s8/checks/part5.py`
- `dev/audit/rounds/round12/D6/s8/checks/part6.py`
- `dev/audit/rounds/round12/D6/s8/checks/part7.py`
- `dev/audit/rounds/round12/D6/s8/checks/part8.py`
- `dev/audit/rounds/round12/D6/s8/checks/part9.py`
- `dev/audit/rounds/round12/D6/s8/ledger.py`
- `dev/audit/rounds/round12/D6/s8/rn_checks.py`
- `dev/audit/rounds/round12/D6/s8/rn_history.py`
- `dev/audit/rounds/round12/D6/s8/foreign_script.py`
- `dev/audit/rounds/round12/D6/s8/fee_rules.py`
- `dev/audit/rounds/round12/D6/s8/perturb.py`

The commands that read release tags need `REPO` set to a full clone.

## Exposure

Read as the contract asks: the finder contract, the D6 brief, the audit README, the release notes and local git history of the merges they name. No GitHub, no network, no earlier finding, register or verdict was read.
