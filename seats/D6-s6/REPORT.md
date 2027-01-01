# D6-s6, round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Cells: `translations/de.json` and `docs/how-it-works.md`, steps M1, M2, M3.

## Exposure

Read: docs/how-it-works.md (my cell), the docs/ pages it links to for link checks, tests/stress.py, tests/rolling.py and tests/features.py where the page cites them. No earlier round report, issue, pull request or release note was read. The known-open ids are those the brief lists. Read-only helpers located and quoted code lines; the verdicts and measurements are mine.

## Coverage

| step | universe | examined | not reached |
|---|---|---|---|
| D6.M1 | 4460 | 4460 | 0 |
| D6.M2 | 4460 | 4239 | 221 |
| D6.M3 | 4460 | 4460 | 0 |

- D6.M1: LEDGER.tsv rows every unit; text_ledger.py check --plant exits 0 with unrowed=0, orphan=0, malformed=0. 2556 claim and 1904 no-claim rows. The redispatched items name files of other seats, apart from the how-it-works.md share of C197, which is rowed in full.
- D6.M2: 2556 claims: 2317 true, 18 false, 221 unverifiable. A true row names an executed expression over the production modules, or the deciding code line the sentence was read against; only the false rows and the non-findings were measured by running the mechanism. Known open and near: D6-s1-87, D6-s6-10, D6-s6-13, D6-s6-83. C637 is re-examined here; C878 and C888 span files of other seats.
- D6.M3: rc 0; unrowed=0, plant_refused=1, planted_units=1. C911 names round 12 reports of other seats.

## Findings

### D6-s6-01: how-it-works.md describes five mechanisms the code does not have

docs/how-it-works.md states five mechanisms that production contradicts: (1) line 704, a stalled disinfection cycle "stays due": the next is due only after the whole interval (167.9 h), against 24 h after a shortfall; (2) lines 1473-1507, the experiment fit is a rate regression with a +-0.5 kW ridge and a two-column fallback: a finished experiment calls identify_slab (two-state fit, 0.1 kW prior, learned night gains) 3 of 3 times and the described fit never; (3) line 1583, the snapshot bias alarm uses the CUSUM: it counts days and makes 0 CUSUM updates; (4) line 926, the fuse advisor asks monthly: it asks again every 7 days, 4 times in 27 days; (5) line 1112, the recovery lead is capped at 24 hours: 1 h of margin is added after the cap, 25 h.

Mechanism: The code moved (two-state fit, weekly re-ask, day counter, margin after the cap, interval kept on a stall) and these sentences did not.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_false_rows.py how` gives 5; with `--perturb` 0. Each sub-harness prints its own control (no valve, a shortfall retry, the English title, no entered target, the seven other wirings), and --perturb gives 0.

Fix: Rewrite the five passages of docs/how-it-works.md to what the code does; whether the stall rule should instead change is the owner of legionella.py to decide.

Run the command, then each h_*.py the INFO line names for the single figures. It resembles the open D6-s1-87, whose seven sentences are not named in the brief; some of these may be among them.

### D6-s6-02: de.json states five behaviours the code does not have

translations/de.json states five behaviours that production contradicts: (1) the setup-check notice title says the house loses not as much heat as the answers say, and the same notice is raised when it loses 3.00x as much; (2) buffer_tank_temp_entity and buffer_cooling_rate say the cooling rate is learned once a buffer sensor is set: in all 3 throttling valve modes it never is; (3) price_tiles_enabled says a what-if tile is priced after every scheduled optimization: 8 of 12 solves take one; (4) mixing_valve_write_entity says the recommended target is written: with a target of 20 entered, 20 is written while the recommendation sensor says 23; (5) compressor_modulation says automatic counts as on/off only for a switch plus a set-point: a switch alone counts as on/off too.

Mechanism: Conditions the code tests (valve mode, power-cap turn, entered target, switch without set-point, direction of the deviation) are missing from the sentences. All but the first are equal in en.json; the title is wrong in German alone.

`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_false_rows.py de` gives 5; with `--perturb` 0. Each sub-harness prints its own control (no valve, a shortfall retry, the English title, no entered target, the seven other wirings), and --perturb gives 0.

Fix: Correct the five strings in de.json; the four shared with en.json belong in strings.json, en.json and the other languages in the same change.

Run the command, then each h_*.py the INFO line names for the single figures. It resembles the open D6-s6-13 and D6-s6-83, whose sentences are not named in the brief.

### False rows

| unit | line | what the code does |
|---|---|---|
| `de.json#49266734ff` | 0 | Not with a throttling mixing valve: in all 3 throttling modes the rate is never learned |
| `de.json#49266734ff.1` | 0 | Not with a throttling mixing valve: in all 3 throttling modes the rate is never learned |
| `de.json#49266734ff.2` | 0 | Not with a throttling mixing valve: in all 3 throttling modes the rate is never learned |
| `de.json#cd9f67d06a` | 0 | It writes the entered room target (20) while the recommendation sensor says 23 |
| `de.json#654607e925` | 0 | 8 of 12 scheduled solves take a tile: the power-cap turn takes none within six hours |
| `de.json#54c37c7f94` | 0 | A power switch alone, with no set-point and no frequency entity, also counts as on/off |
| `de.json#654607e925.1` | 0 | 8 of 12 scheduled solves take a tile: the power-cap turn takes none within six hours |
| `de.json#12407d9d11` | 0 | The same question is raised when the learned loss is above the answers (3.00x), where the house loses more |
| `de.json#0dd797d047` | 0 | Not with a throttling mixing valve: in all 3 throttling modes the rate is never learned |
| `how-it-works.md#a2a54ed90a` | 704 | After a stall the next cycle is due only after the whole interval (167.9 h), not at once |
| `how-it-works.md#cd14d6585c` | 926 | The fuse advisor asks again every 7 days |
| `how-it-works.md#11dfa95c54` | 1112 | The estimate is capped at 24 h, then a 1 h margin is added: 25 h |
| `how-it-works.md#935aacc505` | 1473 | Production fits with identify_slab: a two-state fit, 0.1 kW intercept prior, learned night gains; this fit is never entered |
| `how-it-works.md#8c0eef230a` | 1489 | Production fits with identify_slab: a two-state fit, 0.1 kW intercept prior, learned night gains; this fit is never entered |
| `how-it-works.md#2a276fcdc9` | 1489 | Production fits with identify_slab: a two-state fit, 0.1 kW intercept prior, learned night gains; this fit is never entered |
| `how-it-works.md#b5a741ba18` | 1489 | Production fits with identify_slab: a two-state fit, 0.1 kW intercept prior, learned night gains; this fit is never entered |
| `how-it-works.md#c4708c2f88` | 1497 | Production fits with identify_slab: a two-state fit, 0.1 kW intercept prior, learned night gains; this fit is never entered |
| `how-it-works.md#f83a1b5d21` | 1583 | The snapshot alarm counts consecutive days out of band (observe_bias); it does not use the CUSUM |

## Non-findings

- The defaults, limits, ranges, units and formula constants both files print equal the production values. 131 expressions true, 0 false. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/run_checks.py`)
- The rule sentences with a located deciding line still have that line in production code. 306 anchors found, 0 missing. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/run_anchors.py dev/audit/rounds/round13/D6/s6/checks/b_how.txt dev/audit/rounds/round13/D6/s6/checks/m_de.txt`)
- The comfort-pull paragraph: twice the pull costs about 18 % of the bill for about 0.32 K. 23.28 against 28.32 SEK (17.8 %), mean +0.30 K; the page says 28.55 SEK and 0.32 K, within solver rounding. (`scenario winter_single_no_dhw of tests/stress.py solved at pull 0.025 and 0.05`)
- The comfort-weight table of the docs page holds within the tolerance tests/stress.py allows. weight 5: 19.44 C and 52.2 % (page 19.4 and 53 %); weight 40: 20.39 C and 46.6 %. (`tests/stress.py comfort-weight scenario, weights 5 and 40`)
- A hot-water kWh delivered 24 h ahead keeps about 75 % in a 300 L tank. 2.88 C per kWh, 75 % left after 24 h (page 2.87). (`one-kWh perturbation of the simulated 300 L tank`)
- In two-zone mode a floor's slab cap comes from that floor alone. 22.65 C, unchanged by the upper floor loss or the coupling; 26.06 C when its own loss changes. (`zone_solver.zone_caps with one parameter changed at a time`)
- Keys and placeholders of de.json equal those of en.json. 0 differences. (`set comparison of every key and every {placeholder}`)
- Links and anchors of docs/how-it-works.md resolve at the baseline. 0 broken. (`git cat-file and heading slug check at the baseline`)

## Not reached and unfinished

- 221 claim units have no executed check: the deciding line was searched for and not isolated, or the figure is a past measurement whose input is not in the tree. Each is unverifiable in LEDGER.tsv with its reason.
- Most true rows of behavioural sentences rest on reading the located code line, not on running the mechanism.

- de.json config/step/assistant_setup: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (5a8f618fc7; all in LEDGER.tsv)
- de.json config/step/assistant_setup_ai_task: 3 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (5a8f618fc7.1, be620c16e5, be620c16e5.1; all in LEDGER.tsv)
- de.json config/step/building_describe: 3 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (4569f09b36, c4073b1fad, 7cf06e2096; all in LEDGER.tsv)
- de.json config/step/building_extras: 1 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (4b8eb1734e; all in LEDGER.tsv)
- de.json config/step/dhw: 7 claim units; obstacle: The pre-heat hour follows from the optimum; no single line states it (f5dceb9242, fc199524f5, be511d9291, cb6d92655f, 8787c7530c, f09ba646ee, eb2ecd5dd7; all in LEDGER.tsv)
- de.json config/step/price_sensor: 1 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (5e9aab58cc; all in LEDGER.tsv)
- de.json config/step/price_tibber: 1 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (c094a46611; all in LEDGER.tsv)
- de.json config/step/quick_setup: 4 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (71921b5a14, 4569f09b36.1, c4073b1fad.1, 7cf06e2096.1; all in LEDGER.tsv)
- de.json config/step/reauth_confirm: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (28591d6132; all in LEDGER.tsv)
- de.json config/step/setup_overview: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (dff5a910bd; all in LEDGER.tsv)
- de.json config/step/thermal: 5 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (bf36767415, 4422419c73, 4b8eb1734e.1, 512b25e0be, 63602b10f3; all in LEDGER.tsv)
- de.json config/step/user_sensors: 14 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (555cdd976d, e329667e82, 03b9b472cd, 931dff999f, a31de9a1ae, 4c773202bb, eea6444ac6, 03b9b472cd.1, 931dff999f.1, 4c773202bb.1, eea6444ac6.1, 555cdd976d.1 ...; all in LEDGER.tsv)
- de.json exceptions/comfort_band_day_outside_band/message: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e6fd256774.5; all in LEDGER.tsv)
- de.json exceptions/comfort_band_day_window_empty/message: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e6fd256774.4; all in LEDGER.tsv)
- de.json exceptions/comfort_band_max_below_target/message: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e6fd256774.1; all in LEDGER.tsv)
- de.json exceptions/comfort_band_min_above_target/message: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e6fd256774; all in LEDGER.tsv)
- de.json exceptions/comfort_band_night_above_day/message: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e6fd256774.2; all in LEDGER.tsv)
- de.json exceptions/comfort_band_night_below_limit/message: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e6fd256774.3; all in LEDGER.tsv)
- de.json exceptions/comfort_band_night_outside_band/message: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e6fd256774.6; all in LEDGER.tsv)
- de.json exceptions/simulate_plan_failed/message: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (17579956a3; all in LEDGER.tsv)
- de.json exceptions/simulate_plan_invalid_wood_slots/message: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (adb9e848d2; all in LEDGER.tsv)
- de.json exceptions/simulate_plan_wood_fuel_not_ready/message: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (6a3c20770f; all in LEDGER.tsv)
- de.json issues/comfort_band_contradiction_day_outside_band/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e6fd256774.12; all in LEDGER.tsv)
- de.json issues/comfort_band_contradiction_day_window_empty/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e6fd256774.11; all in LEDGER.tsv)
- de.json issues/comfort_band_contradiction_max_below_target/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e6fd256774.8; all in LEDGER.tsv)
- de.json issues/comfort_band_contradiction_min_above_target/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e6fd256774.7; all in LEDGER.tsv)
- de.json issues/comfort_band_contradiction_night_above_day/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e6fd256774.9; all in LEDGER.tsv)
- de.json issues/comfort_band_contradiction_night_below_limit/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e6fd256774.10; all in LEDGER.tsv)
- de.json issues/comfort_band_contradiction_night_outside_band/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e6fd256774.13; all in LEDGER.tsv)
- de.json issues/dhw_legionella_unreachable_moved/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (cbdada1b5d.1; all in LEDGER.tsv)
- de.json issues/dhw_legionella_unreachable_programme_off/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (cbdada1b5d.2; all in LEDGER.tsv)
- de.json issues/dhw_legionella_unreachable_stopped/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (cbdada1b5d; all in LEDGER.tsv)
- de.json issues/pump_mode_cooling_cool/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (b085108177; all in LEDGER.tsv)
- de.json issues/pump_mode_cooling_cooldhw/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (9d3995349d; all in LEDGER.tsv)
- de.json issues/pump_mode_cooling_kept_cool/title: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (c6abc3c28c; all in LEDGER.tsv)
- de.json issues/pump_mode_cooling_kept_cooldhw/title: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (c6abc3c28c.1; all in LEDGER.tsv)
- de.json issues/setup_check_building/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (53f6fa73ce; all in LEDGER.tsv)
- de.json issues/setup_check_hot_water_answer/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (53f6fa73ce.1; all in LEDGER.tsv)
- de.json issues/setup_check_hot_water_answer/title: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (50cd236a66; all in LEDGER.tsv)
- de.json issues/setup_check_loop_level/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (53f6fa73ce.2; all in LEDGER.tsv)
- de.json issues/setup_check_order/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (53f6fa73ce.3; all in LEDGER.tsv)
- de.json issues/setup_check_outlet_limit/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (53f6fa73ce.4; all in LEDGER.tsv)
- de.json issues/setup_check_power/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (53f6fa73ce.5; all in LEDGER.tsv)
- de.json issues/setup_check_same_sensor/description: 2 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (15515b7885, 53f6fa73ce.6; all in LEDGER.tsv)
- de.json issues/setup_check_same_water/description: 2 claim units; obstacle: A consequence for the plan; no single line states it (6efa053ad0, 53f6fa73ce.7; all in LEDGER.tsv)
- de.json issues/setup_check_tank_level/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (53f6fa73ce.8; all in LEDGER.tsv)
- de.json options/step/all_settings: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e266e738ca; all in LEDGER.tsv)
- de.json options/step/assistant: 9 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (bc35861aa5, 751feaa2c3.1, b1a33303b7.1, f09ba646ee.2, 17a1d8d18b.1, bf36767415.2, ff00f2599e.1, 22ad2844f0.1, f5b28805ec.1; all in LEDGER.tsv)
- de.json options/step/building: 3 claim units; obstacle: Searched for the two-floor condition on the valve outlet reading and did not isolate it (08e8b50d6f, 63602b10f3.1, 769c0c4d3f; all in LEDGER.tsv)
- de.json options/step/building_preset: 9 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (2220ea6955, c4073b1fad.2, 7cf06e2096.2, 4c3ed8599d, 51ee920025, 51ee920025.1, 4c3ed8599d.1, 51ee920025.2, 51ee920025.3; all in LEDGER.tsv)
- de.json options/step/entities: 5 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (64445261ff, f14bad2f14, 931dff999f.2, 555cdd976d.2, e329667e82.2; all in LEDGER.tsv)
- de.json options/step/entities_metering: 5 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (03b9b472cd.2, db96e00558, 11cf059b42, 1da1fab27b, 1da1fab27b.1; all in LEDGER.tsv)
- de.json options/step/entities_pump: 3 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (fc4e3ce6e6, b274461d76, 2cd9bb6bfd; all in LEDGER.tsv)
- de.json options/step/factory_reset: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (f54a389fda; all in LEDGER.tsv)
- de.json options/step/grid_connection: 1 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (dcb4721f12; all in LEDGER.tsv)
- de.json options/step/hot_water: 10 claim units; obstacle: The pre-heat hour follows from the optimum; no single line states it (f5dceb9242.1, 9ffb383805, 57ca4694f2, 77817c64aa, 2970931189, 11a15b0a8b, d393379efd, 318167a485, 0e27807e60, cb6d92655f.1; all in LEDGER.tsv)
- de.json options/step/hot_water_tank: 7 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (b1a33303b7, f09ba646ee.1, 751feaa2c3, 9b297531f8, 17a1d8d18b, c9240fbf99, bd562745fd; all in LEDGER.tsv)
- de.json options/step/modbus_prefill: 2 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (ef159be566, 6f654822ec; all in LEDGER.tsv)
- de.json options/step/quick_setup: 3 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (1b472bf72a, c4073b1fad.3, 7cf06e2096.3; all in LEDGER.tsv)
- de.json options/step/rooms: 1 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (fbcf138c19; all in LEDGER.tsv)
- de.json options/step/setup_check: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (80ee1fca4c; all in LEDGER.tsv)
- de.json options/step/setup_overview: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (cdb07f7708; all in LEDGER.tsv)
- de.json options/step/thermal_model: 9 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (bf36767415.1, ff00f2599e, 22ad2844f0, 2214a58e4b, 4b8eb1734e.2, 776c5c15c1, 81016c72f9, 2dab69a883, 1eb11c5c7d; all in LEDGER.tsv)
- de.json options/step/tuning: 1 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (f5b28805ec; all in LEDGER.tsv)
- de.json services/apply_manual_plan/fields: 1 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (5243f78989; all in LEDGER.tsv)
- de.json services/apply_schedule/description: 2 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (f9ac63629a, 44e6e9d043; all in LEDGER.tsv)
- de.json services/apply_schedule/fields: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (337dc19aa0; all in LEDGER.tsv)
- de.json services/apply_topology/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (0c708a4cd0; all in LEDGER.tsv)
- de.json services/apply_topology/fields: 2 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (54230268c9, df6c43a832; all in LEDGER.tsv)
- de.json services/assign_entity/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (e83533ea22; all in LEDGER.tsv)
- de.json services/assign_entity/fields: 2 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (b34afef7da, 3828bf4adb; all in LEDGER.tsv)
- de.json services/clear_manual_plan/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (14ffedde68; all in LEDGER.tsv)
- de.json services/debug_collect/description: 2 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (2dc0b5c257, b5b3cc6441; all in LEDGER.tsv)
- de.json services/diagnose_interval/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (f9238e40b2; all in LEDGER.tsv)
- de.json services/restore_learned_snapshot/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (45aacaaf40; all in LEDGER.tsv)
- de.json services/run_optimization/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (849d5ae943; all in LEDGER.tsv)
- de.json services/set_boost/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (f8c51fd835; all in LEDGER.tsv)
- de.json services/set_mode/description: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (eaf350ee38; all in LEDGER.tsv)
- de.json services/set_thermal_parameters/description: 2 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (3a167a17a5, 54170e199c; all in LEDGER.tsv)
- de.json services/simulate_plan/description: 2 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (c53474bb65, d8ded7f8fc; all in LEDGER.tsv)
- de.json services/suggest_settings/fields: 1 claim units; obstacle: The setting is read at this line; the line that decides this condition was searched for and not isolated (36234727ab; all in LEDGER.tsv)
- how-it-works.md lines 0-99: 2 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (004dedf0a0, c33dd053c7; all in LEDGER.tsv)
- how-it-works.md lines 100-199: 5 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (8ea6bed356, b5625c708e, 28cfc803c5, 5f876533d1, eb406d70c6; all in LEDGER.tsv)
- how-it-works.md lines 1000-1099: 2 claim units; obstacle: How long the meter stays off the plan follows from the re-plan loop; no single line states it (6c295af75d, 8b3445f5f8; all in LEDGER.tsv)
- how-it-works.md lines 1100-1199: 5 claim units; obstacle: a past measurement whose input the tree does not hold, so it cannot be re-executed here (594157395d, 21b0ecccdc, 28a8b1f93e, d3e22127b6, 100a06b922; all in LEDGER.tsv)
- how-it-works.md lines 1200-1299: 3 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (a5d6016d73, f404608cd6, 34fec5bed7; all in LEDGER.tsv)
- how-it-works.md lines 1300-1399: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (b696339b30; all in LEDGER.tsv)
- how-it-works.md lines 1400-1499: 6 claim units; obstacle: The line that derives the set-points from the first inlet temperature was searched for and not isolated (a6f1268906, 6eb7a1c698, 16c39a8205, a26ab5f423, 8b376373aa, c3714fe54a; all in LEDGER.tsv)
- how-it-works.md lines 1600-1699: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (5ce7cab382; all in LEDGER.tsv)
- how-it-works.md lines 200-299: 6 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (835c90b4e6, 80765b08f7, 656b3496dd, 72d08a4f23, 80386ec420, 71beb07466; all in LEDGER.tsv)
- how-it-works.md lines 300-399: 1 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (c748360c5f; all in LEDGER.tsv)
- how-it-works.md lines 400-499: 4 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (ca2c1ed77a, ba370d9c7a, 0ca7065fdd, 8537df4818; all in LEDGER.tsv)
- how-it-works.md lines 500-599: 2 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (dfcf367bc8, 9f0a52c9e2; all in LEDGER.tsv)
- how-it-works.md lines 700-799: 5 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (c540d8c2df, c8fa832bbc, 61dab783e0, 2a00fc0098, b595e41e2e; all in LEDGER.tsv)
- how-it-works.md lines 800-899: 3 claim units; obstacle: The line that decides this sentence was searched for in the integration and not isolated (ef99070e2b, 46d6197107, 18cfd7f410; all in LEDGER.tsv)
- how-it-works.md lines 900-999: 2 claim units; obstacle: The absence of a projected start count on every entity was not checked entity by entity (2cf1786a77, c51dad51b2; all in LEDGER.tsv)

## Leads

- D6-s3: `custom_components/heatpump_optimizer/translations/en.json`, buffer_tank_temp_entity, buffer_cooling_rate, price_tiles_enabled, mixing_valve_write_entity, compressor_modulation: The English strings carry the same four contradictions as de.json (D6-s6-02, items 2 to 5); not measured against en.json.
- unknown: `custom_components/heatpump_optimizer/legionella.py`, stall handling of the next due time: After a stalled cycle the next one waits the whole interval, while a shortfall retries after 24 h; the docs page promises a retry. Which one is intended was not judged.
