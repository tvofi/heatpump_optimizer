DONE

# review-late-text-4965-4968-4974

Read at main `5f85c2f1743fcf3e5db7ce83e10010721040c5d1`. No `handoff-wip/r12-cloud-m2-joined*` ref existed when read, so the only later text skipped is what main itself rewrote.

## Answer to the decision

Yes: untrue user text from #4965 and #4968 still stands, and belongs in merge 2 before v12.0.0. 51 items follow. No behaviour changed.

First: **S1-S4** (product strings, seven catalogues each) and **C1-C3**. C1-C3 are the three claims `probe/rev-4965-07fabdfe` blocked #4965 for at head 40e45671a7. The pull request merged with all three in place, and its body does not mention that verdict.

P1-P7 are code or test comments and can wait. #4974 adds nothing to merge 2.

## Review coverage on origin

All 1202 `probe/pre-*`, `probe/rev-*`, `review/*` and `verdict/*` refs were searched for 10-character forms of the member shas.

| member | verdict found | covers the merged text? |
|---|---|---|
| #4965 joined head 40e45671a7 | `probe/rev-4965-07fabdfe`: **blocked**, three stale claims | no; the three still stand (C1-C3) |
| R12-TEXT-product-strings 8fa82d2dd2 | none, though the body says `Fix review: merge` | no |
| R12-TEXT-docs-setup 920181f25f | none, same | no |
| R12-TEXT-docs-mechanics c7a4891f8d | none, same | no |
| R12-TEXT-verify-comments-pre 3f9e9cb71b | none, same | no |
| R12-TEXT-card-and-comments-tests 72bc5a644e | `probe/pre-text-comments-tests-9082a648-local`: merge, at its parent | yes, but for the last commit (4 files, 9 lines) and 4 files re-worded in conflict resolution |
| R12-TEXT-dev-docs 73d03f00fd | `probe/pre-text-dev-docs-081f855e-local`: blocked, for a merge conflict only | its text was read there with three accuracy notes; 2 lines moved after |

"None" means none on origin; a verdict kept elsewhere would not be seen.

## 1. Behaviour of production files

- #4968: all 11 Python files have an identical AST with docstrings removed. services.yaml and two blueprints changed description text only.
- #4965: seven catalogues, same keys, same order, no placeholder changed. Changed leaves: en and strings.json 28, da 31, fi 32, nb 32, de 40, sv 41. Main has since rewritten 2 of them (3 in de).
- #4974: one comment line in quality_scale.yaml, since replaced on main (f3a8cd8d8d).

## 2. Untrue and half-true, by group

Check column: **2x** = found by one read and confirmed by a second run or read of the code; **1x** = one read with the evidence shown. Paths without a folder are under `custom_components/heatpump_optimizer/`.

| id | file | sentence | verdict and evidence | shortest true wording | check |
|---|---|---|---|---|---|
| S1 | strings.json quick_setup wood_furnace (config, options) and all 6 languages; same claim docs/setup.md:237 | "stands the pump down while the fire is lit" | UNTRUE. dhw_planner.py:1249-1263 drops only planned hot-water charges the tank can do without, for at most 2 h. Planned space heat in the first 2 h, one zone, no valve: 10.73 kWh with fire, 10.73 without. The fire's heat is counted only with valve-outlet, wood-tank-top and pump-side tank readings (external_heat.py). "No valve required" is true. | "Once Detect a wood furnace or other heat source is on, hot-water charging the tank can do without is held back while a fire is detected. With the wood tank top, pump-side tank and after-valve sensors the plan also counts the fire's heat. No throttling mixing valve is required." | 2x |
| S2 | strings.json max_temperature (config, options) and all 6 languages | "measured up to 0.18 K at the default comfort weight" | UNTRUE as a bound. No recorded measurement found (only the group roster, the strings and the test pinning them). Two-zone runs at weight 5 went over by 0.046, 0.138, 0.25 and 0.255 K. "Less firmly" is true (optimizer.py:4007-4011). | Delete the bracket. tests/entities.py pins the string. | 1x |
| S3 | strings.json pump_duty_mode and all 6 languages | "unchanged on idle steps (except when space heating alone is blocked ...)" | UNTRUE: a second exception is missing. pump_arbiter.py `_served` returns "space" while Frost hold runs, so an idle step then writes Heating. | add "or while Frost hold keeps the pump on, which writes heating" | 2x |
| S4 | strings.json factory_reset and all 6 languages | "the hot water tank (including combi tank type and buffer volume) ... are kept" | HALF-TRUE. `dhw_tank_volume`, `wood_tank_volume`, `combi_potable_volume_l` are not in `entry_config.FACTORY_KEPT`; they are reset. | "the hot water tank's presence and type and the buffer volume (not the hot water or wood tank volumes)" | 2x |
| S5 | strings.json partload_derate_above_limit and all 6 languages | "below 0.44 ..., below 0.16 for a 4-5 kW one" | UNTRUE at the edge. Limits 0.4444 and 0.1667; `_partload_errors` accepts 0.44 and 0.16, refuses 0.17. | "at most 0.44 ..., at most 0.16 ..." | 2x |
| S6 | strings.json quick_setup wood_buffer_tank and all 6 languages | "once a probe is assigned ...; without one this only records the tank" | HALF-TRUE. A bottom probe alone gives no usable tank temperature, a stored single-tank layout switches the model off, and "without one" has no clear referent. | "once the wood tank top sensor is assigned, a throttling mixing valve is set up and two or more zones are enabled, unless a single-tank layout is chosen; otherwise this only records the tank" | 1x |
| C1 | docs/configuration.md:276 | "20 or more behaves like an ordinary thermostat" | UNTRUE. The field ends at 20. Blocked in probe/rev-4965-07fabdfe and never fixed. | "20 (the maximum) holds it closest" | 2x |
| C2 | docs/configuration.md:533 | Warmest temperature "Priced the same way" | UNTRUE. Cold side 10 x² + 2 x, warm side 5 x² (optimizer.py:4007-4011). Same earlier block, never fixed. | "Priced less firmly than the coldest limit" | 2x |
| C3 | docs/configuration.md:1491 | "0.17 for a 4–5 kW one" | UNTRUE. The limit is 0.1667 and the form refuses 0.17. Same earlier block, never fixed. | "about 0.167" | 2x |
| C4 | docs/configuration.md:269 | "radiators sit far higher" | UNTRUE. `presets.derive` at 100 m²: radiators 0.2, floor 1.0 kW/°C. | "radiators sit lower, but their small store still responds fast" | 1x |
| C5 | docs/configuration.md:356 | "Loss multiplier while it is raining" | HALF-TRUE. Nothing up to 0.1 mm/h, then in proportion, full from 2 mm/h. | "Loss multiplier from 2 mm/h of rain; lighter rain takes a proportional part" | 2x |
| C6 | docs/configuration.md:521 | "The seven weekday fields" | UNTRUE. The screen asks eight (config_flow.py:3095-3104, with the night offset). | "The eight weekday fields" | 2x |
| C7 | docs/configuration.md:393 | "twenty-five times below"; "Every page" | UNTRUE. 26 pages by code count (not rendered), and pages that save nothing lack it. | "Every page that saves settings also ends with ..., described once here" | 1x |
| C8 | docs/configuration.md:639 | "any value above 0 is used as set" | HALF-TRUE. With realised wear on, the cost is the larger of the set and the learned price (coordinator.py:7388-7400). | add "unless *Let realised wear tune the cycling cost* raises it" | 1x |
| C9 | docs/configuration.md:828 | "a shorter one is lengthened" | HALF-TRUE. A share under 5 minutes goes to heating (`SPLIT_MIN_MINUTES` = 5). S3's string has it right. | "one of 5 minutes or more is lengthened; a shorter share is served as heating" | 1x |
| C10 | docs/configuration.md:1363 | "off, unless a wood tank, coil or flue sensor is already set" | HALF-TRUE. External-heat detection also infers it on (wood_fuel.py:77-90). | add "or external-heat detection" | 1x |
| C11 | docs/configuration.md:1371 | "rate above which something is judged to be heating the tank" | HALF-TRUE. Also needs the compressor known off, or a rise beyond what the pump can deliver (external_heat.py:460-478). | add "with the compressor off, or faster than the pump could deliver" | 1x |
| C12 | docs/configuration.md:1814 | "within this many kelvin of its value before the first write" | HALF-TRUE. A hand edit moves the baseline (heat_curve.py:619-628). | add "or of your own later edit" | 1x |
| C13 | docs/configuration.md:642, 1375, 1767, 1770, 1784, 1786 | plain money ranges | HALF-TRUE. All scale with a small-unit currency (`_money`); 639, 770 and 1690 say so. | add "scaled up for a small-unit currency" | 1x |
| C14 | docs/configuration.md:841 | "For space heating, that offset changes plans and costs only when *Price the supply temperature lift* is on" | UNTRUE with a throttling valve and buffer: COP at a 45 °C tank 2.319 without the sensor, 2.12 with it, option off. | add "With a throttling valve and a buffer, the charging offset also changes what filling the buffer costs." | 1x |
| C15 | docs/configuration.md:825; README.md:1038 | writes "on each optimization cycle, and every 5 minutes while the plan holds the power switch on" | HALF-TRUE. Never twice within 5 minutes, cycles included (supply_hold.py). | "on an optimization cycle and by retries, at most once every 5 minutes" | 1x |
| W1 | README.md:556 | Plan Predicted Savings: "`saving_wood_cost` is `estimated` ..." | UNTRUE. That sensor has no such attribute; Plan Monthly Savings has it. | delete the bracket | 1x |
| W2 | README.md:556, 561; docs/setup.md:111; supported_installs.json:86 | counted when "a firewood price and the sensors" are available | HALF-TRUE. Detection must be on (off by default), and wood type and packing set. Price and both sensors with detection off: None; on: 0.63 per kWh. | "when price, wood type, packing, the valve-outlet and wood-tank-top sensors are set and Detect a wood furnace or other heat source is on" | 2x |
| W3 | README.md:304 | arm check refuses "missing room mass, slab mass or slab-to-room coupling" | UNTRUE for both masses: zero or missing takes a floor or default and arms. Only coupling 0 is refused. | "or a slab-to-room coupling of zero" | 1x |
| W4 | README.md:228 | "only the first plan starts from an assumed 21 °C" | HALF-TRUE. The previous plan is held in memory only. | "only the first plan after each start or reload" | 1x |
| W5 | README.md:531 | "`idle` once a plan has no active step" | HALF-TRUE. A step running neither circuit reads `off`. | "`idle` when the plan is empty or has not started" | 1x |
| W6 | docs/automations.md:7-11; blueprints/automation/economy_mode_on_price_peak.yaml:20 | ids "are fixed ... on every install" / "regardless of the entry name" | UNTRUE for a second entry (`_2`) or a renamed entity. | "on a first entry; a second entry's ids end in `_2`" | 1x |
| M1 | docs/how-it-works.md:113-118 | five candidates; two zones "six ... plus one half-price continuation start" | UNTRUE. Beside hot water a one-zone solve has six. Two zones: 6 in 8 out, or 7 in 9 out, as `_CONTINUATION_KEPT` = 2; space-only prices the corner in full. | "A one-zone space-only solve starts from five profiles, six beside hot water. A two-zone solve has six, seven beside hot water, plus the two best continuation starts." | 1x |
| M2 | docs/how-it-works.md:167-168 | "winter scenario in `tests/stress.py` (`winter_single_no_dhw`)" | UNTRUE. The name is in tests/golden.py, not in stress.py. The SEK figures hold. | "in `tests/golden.py`" | 2x |
| M3 | docs/how-it-works.md:1181-1183 | "three of them freeze the learners" | UNTRUE. All four: learning_freeze.py returns REASON_DEFROSTING too. | "all four freeze the learners" and a Defrosting bullet | 2x |
| M4 | docs/how-it-works.md:49-51 | moves to later steps "when the optimization interval is longer than 15 minutes" | UNTRUE. The tick runs on every install (pump_arbiter.py:2035). | "and moves to the plan's next step at each quarter-hour until the next solve replaces it" | 1x |
| M5 | docs/how-it-works.md:891-893 | headroom reads "0.0 kW" with no recorded peaks | HALF-TRUE. Only with no main fuse set and in a billed hour (coordinator.py:6289-6313). | add "with no main fuse set, in a billed hour" | 1x |
| M6 | docs/how-it-works.md:1286-1289 | metered draws cap the COP power floor | HALF-TRUE. draw_range.py returns early when the minimum power is 0. | start "With a minimum power configured, ..." | 2x |
| M7 | docs/heat-curve.md:51 | "off commands 0 °C (neutral)" | HALF-TRUE. A stored curve parameter gets its baseline back; line ~290 says so. | "off returns the offset to 0, or a stored parameter to its baseline" | 1x |
| M8 | README.md:491-492; docs/index.html:568 | heavy-day sensor "available after a single draw occurrence" | UNTRUE. It needs a closed hot-water window, not a draw. | "available once the first hot-water window has closed" | 1x |
| B1 | blueprints/automation/economy_mode_on_price_peak.yaml:18 | "spot plus any configured DSO transfer fee" | HALF-TRUE. Tibber totals carry tax, and entity prices get the set VAT and surcharge. | "including any tax, VAT and surcharge in your price source or settings, plus any configured grid fee" | 1x |
| B2 | blueprints/automation/notifications.yaml:43 | "a tracked input (required or optional)" | HALF-TRUE. Nine push-only inputs are exempt (`QUIET_WHEN_PUSHED_KEYS`, inputs.py:338). | add "; inputs that report only on change are exempt" | 1x |
| L1 | translations/fi.json outage_recovery_enabled (2 keys) | "... kirjattua huippua ja lämmin vesi jonottaa" | UNTRUE as read: no comma, so the hot-water queue becomes a condition of the capacity charge. | "huippua, ja lämmin vesi jonottaa" | 1x |
| L2 | translations/de.json wood_furnace (2 keys) | "sobald dort ..." | "dort" points at nothing; "in Options" was lost. | "sobald in den Optionen ..." (rewrite with S1) | 1x |
| L3 | translations/de.json max_temperature (2 keys) | "kann sie leicht überschreiten" | also reads "can easily exceed". | "kann sie geringfügig überschreiten" | 1x |
| L4 | translations/fi.json factory_reset | "Modbus-esitäyttötunnus" | "identifier", not "prefix". | "Modbus-esitäytön etuliite" | 1x |
| L5 | translations/{da,de,fi,nb,sv}.json apply_topology tank_coupling | "the two tanks" | drops "of the two_tank_4way layout" (older gap in a touched string). | name the layout, as English does | 1x |
| L6 | translations/nb.json space_setpoint_low_limit_entity | "når regulatoren avviser en skriving" | "rejects"; English says "cuts" (older wording in a touched string). | "kapper en skriving" | 1x |
| L7 | translations/de.json solar_aperture_learning_enabled, outage_recovery_enabled (2 keys each) | "konfigurererten"; "Spitze hat ernst genommen" | spelling and a missing comma; meaning intact. | "konfigurierten"; "Spitze hat, ernst genommen" | 1x |
| P1 | config_flow.py:1850 (comment) | heat_curve "publishes nothing while both command topics are empty" | UNTRUE. `heat_curve.commanded({"heat_curve_displace_entity": ...})` is True. | "publishes no MQTT while ..." | 2x |
| P2 | topology.py:841 (docstring) | `_slot_labels`: "Setup-diagram slot titles" | UNTRUE. The advisor calls it too (topology.py:1679). | "Slot titles for the setup diagram and the sensor advisor" | 1x |
| P3 | topology.py:15-17 (docstring) | "other unconfigured sensors are shown" | UNTRUE. `describe_setup({})` omits 16 keys outside ASSIGNED_ONLY. | "a slot whose place is present and that `slot_driven` admits is shown even when empty" | 1x |
| P4 | valve_store.py:78 (comment) | "an install with no supply probe reads 0" | HALF-TRUE. With a pump ceiling set the hot-water offset is 10 (flow_lift.py:166-169). | "the space offset is 0, and so is hot water's unless a pump ceiling is set" | 1x |
| P5 | thermal_model.py:28 (docstring) | rain multiplier "ramps linearly from 0.1 mm/h" | HALF-TRUE. It is rain/2, gated above 0.1, so it steps at the gate. | "none up to 0.1 mm/h, then proportional to rain, full from 2 mm/h" | 2x |
| P6 | mixing_valve.py:9; store.py:347; payload.py:6-7 (docstrings) | "can only cool"; None used for two named cases; "is a type error" | HALF-TRUE, marginal: the tank drifts to its room; two more stores pass None; `.get()` of an unset key is no error. | "pump heat never charges the tank"; "or a store holding none"; "subscripting a key the type does not declare" | 1x |
| P7 | tests/closure.py:9 (docstring) | "a change to the optimizer reaches 38 of 44" | STALE. `closure.select` on main: 39 of 45. The card's "ten" is right. | drop the figure or write 39 of 45 | 2x |

Smaller wording points in the languages, meaning intact: sv dhw_windows drops "specific days"; de internal gains "ohne Rückzug" (better "ohne Rückführung"), "Sparmodus" against its own label "Sparbetrieb", room_source_a_factor lacks "Elektro-", tank_coupling and pump_inlet "sie" is ambiguous; sv and nb pump_duty_mode article errors; da "rumkildetyper" against its label "Rumvarmekilder"; fi factory_reset uses three words its labels do not. These were read by a model, not a native speaker.

## 3. Unclear

| file | sentence | why |
|---|---|---|
| strings.json comfort_weight | 20 "behaves almost like an ordinary thermostat" | distance from target 1.02, 0.86, 0.73 K at 5, 10, 20 on one winter day; not shown |
| docs/how-it-works.md:108-109 | 2.6-4.7 kWh | no recorded measurement; deleting is safest |
| docs/how-it-works.md:181-184 | 5 % of the two-zone bill (`tests/stress.py`) | recorded only in an optimizer.py comment; nothing ties it to stress.py |
| docs/how-it-works.md:1486-1488 | about +34 % | recorded only in a sysid.py comment |
| docs/how-it-works.md:1684-1687 | comfort table | re-run gives 52/51/48/47 % against 53/51/49/47, inside the test's 2 points |
| docs/architecture.md:470-473 | Home Assistant 2025.2.0 drops responses | not installed here; "nine of ten" matches the code |
| docs/configuration.md:780, 781, 787, 884 | set-point limits | true of the main path; other limits also act |
| docs/configuration.md:825 | "10 minutes ... or earlier where the plan goes from off to on" | the 10 minutes seems to hold there too (supply_hold.py) |
| docs/configuration.md:1354, 2212-2213 | tank heat; 8-13 MB | depends on swing and pump size; real rows not measured |
| docs/dashboard-card.md, `show_stats` | "hides itself, entirely" | true of the headline row; the newer tiles can remain |
| README.md:328, 338 | HACS steps | needs the live page |
| RELEASE_NOTES.md (#3998, from #4974) | "a restored block is held to two hours" | the earlier verdict notes boosts take the same fallback; not re-read here |

Also wrong but not added by these merges: docs/configuration.md:1373 "SEK/kWh" (should be the price currency), README.md:483 "Run System Identification" (label is "Learning Run System Identification"), README.md:356 "Two things are left behind" above three bullets.

## 4. True

Every other added sentence still on main in these files was read against code and found true, except those under Not checked:
- **strings.json**: tibber_token, dhw_windows, away_presence_entity, space_setpoint_low_limit_entity, outage_recovery_enabled (2 h, 45 min, first kW only with no recorded peak), internal gains 0-3, solar aperture 0.3-2.0, lower_floor_modelled, both comfort-band notices, wood price currency.
- **docs/configuration.md**: labels, pages, defaults and ranges of all table rows, bar those listed above.
- **README, setup, heat-curve, architecture, index.html, automations, dashboard-card, CONTRIBUTING**: the rest, including the 28.47 against 23.28 SEK figure (18 %), re-run.
- **Comments**: the rest of the 11 modules.
- **After the reviewed heads**: `common.py:541` and `store_schema.DOMAINS` both exist as cited.

## Not checked

- The rendered Home Assistant pages, external links, the 20 px dialog text size, and docs/dashboard-card.md:771-774.
- Leg-timing clauses of pump_duty_mode that the merge did not change.
- The kill counts in tests/mutation_table.py, which are stated for an older merge base.
- The re-worded comments in the 4 conflict files of #4968, beyond the two counts in P7.
- The #4974 governance text itself, which has the earlier read only.
- Overshoot (S2) and the thermostat claim rest on one house and one winter day. No test suite was run.

## Carries

- S1
  Carry: R12-TEXT-product-strings
- S2
  Carry: R12-TEXT-product-strings
- S3
  Carry: R12-TEXT-product-strings
- S4
  Carry: R12-TEXT-product-strings
- S5
  Carry: R12-TEXT-product-strings
- S6
  Carry: R12-TEXT-product-strings
- C1
  Carry: R12-TEXT-docs-setup
- C2
  Carry: R12-TEXT-docs-setup
- C3
  Carry: R12-TEXT-docs-setup
- C4
  Carry: R12-TEXT-docs-setup
- C5
  Carry: R12-TEXT-docs-setup
- C6
  Carry: R12-TEXT-docs-setup
- C7
  Carry: R12-TEXT-docs-setup
- C8
  Carry: R12-TEXT-docs-setup
- C9
  Carry: R12-TEXT-docs-setup
- C10
  Carry: R12-TEXT-docs-setup
- C11
  Carry: R12-TEXT-docs-setup
- C12
  Carry: R12-TEXT-docs-setup
- C13
  Carry: R12-TEXT-docs-setup
- C14
  Carry: R12-TEXT-docs-setup
- C15
  Carry: R12-TEXT-docs-setup
- W1
  Carry: R12-TEXT-docs-setup
- W2
  Carry: R12-TEXT-docs-setup
- W3
  Carry: R12-TEXT-docs-setup
- W4
  Carry: R12-TEXT-docs-setup
- W5
  Carry: R12-TEXT-docs-setup
- W6
  Carry: R12-TEXT-docs-mechanics
- M1
  Carry: R12-TEXT-docs-mechanics
- M2
  Carry: R12-TEXT-docs-mechanics
- M3
  Carry: R12-TEXT-docs-mechanics
- M4
  Carry: R12-TEXT-docs-mechanics
- M5
  Carry: R12-TEXT-docs-mechanics
- M6
  Carry: R12-TEXT-docs-mechanics
- M7
  Carry: R12-TEXT-docs-mechanics
- M8
  Carry: R12-TEXT-docs-mechanics
- B1
  Carry: R12-TEXT-docs-mechanics
- B2
  Carry: R12-TEXT-docs-mechanics
- L1
  Carry: R12-TEXT-product-strings
- L2
  Carry: R12-TEXT-product-strings
- L3
  Carry: R12-TEXT-product-strings
- L4
  Carry: R12-TEXT-product-strings
- L5
  Carry: R12-TEXT-product-strings
- L6
  Carry: R12-TEXT-product-strings
- L7
  Carry: R12-TEXT-product-strings
- P1
  Carry: R12-TEXT-verify-comments
- P2
  Carry: R12-TEXT-verify-comments
- P3
  Carry: R12-TEXT-verify-comments
- P4
  Carry: R12-TEXT-verify-comments
- P5
  Carry: R12-TEXT-verify-comments
- P6
  Carry: R12-TEXT-verify-comments
- P7
  Carry: R12-TEXT-comments-tests
