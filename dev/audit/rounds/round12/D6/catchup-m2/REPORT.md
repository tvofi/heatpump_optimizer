# D6.M2 catch-up, round 12

Baseline `d8af6f3341834f62e33cd4fb592d1e2929ca4a17` (#4856's merge; #4861 is an ancestor). Cells: `cells.txt`, the round-12 cut at this SHA, 11 D6 scopes run as one seat.

**Coverage: 6199 of 41154 units have an executed check; 34955 do not** (`not_reached`, by file). Depth varies: many label, menu, path and cross-reference checks prove only that the named thing exists or matches.

## Method

`run.py` binds a quoted sentence to a value production delivers and compares it with what the sentence states (`checks/`, `rows.tsv`). The checks were written by delegated readers. A separate skeptic tried to refute most candidates; H2.py's development-page rows and the translations that drop a constraint were not put to it. `findings.py`, `findings2.py` and `findings_card.mjs` re-measure each finding with a perturbation and, where one applies, a null control. An independent audit of the first version of `findings.py` led to two measurements being dropped and six repaired; `findings2.py` had no such audit.

Weaker perturbations: the development-page rows patch the tools or listings to agree with the text; `ha_stop_writes_missing` adds the restore to the harness's stop; `wood_price_currency` assumes a rate; `start_profiles` truncates the recorded candidates. `removal_handed_back` and `ha_stop_writes_missing` move to 1, not 0, because the disinfection switch has its own restore path.

## Findings

| id | severity | class | value | perturbed | title |
|---|---|---|---|---|---|
| D6-s1-81 | medium | bug | 4.0 | 0.0 | Documented one-per-line time-of-use fee rules are refused |
| D6-s1-82 | medium | bug | 0.5 | 1.0 | Heat-curve lag model advances half as fast as documented at the default interval |
| D6-s1-83 | medium | bug | 5.0 | 0.0 | "Every learner" is rolled back, but five learned values keep the drifted value |
| D6-s1-84 | medium | bug | 9.0 | 1.0 | Docs promise values are written back when Home Assistant stops; nothing is written |
| D6-s1-85 | low | hygiene | 10.0 | 1.0 | README says removal leaves the last command in force; removal hands the actuators back |
| D6-s1-86 | medium | hygiene | 5.0 | 3.68 | how-it-works calls the main fuse a hard ceiling, but the plan exceeds it by default |
| D6-s1-87 | low | hygiene | fire_confirmations=1.0; cop_floor=60; single_step_actuated=2; start_profiles=2; irradiance_sensor_horizon=100; price_factor_guard=9.47; open_window_freeze=4 | fire_confirmations=0.5; cop_floor=80; single_step_actuated=1; start_profiles=0; irradiance_sensor_horizon=500; price_factor_guard=3.0; open_window_freeze=0 | how-it-works.md: seven mechanism sentences the code contradicts |
| D6-s1-88 | medium | bug | long_interval_learner=1; sweep_levels=3; ceiling_probe_length=5 | long_interval_learner=0; sweep_levels=0; ceiling_probe_length=0 | Learner and probes assume a 30 min cycle although 10-120 min is allowed |
| D6-s1-89 | low | hygiene | box_step_rows=54; hold_ceiling=30 | box_step_rows=0; hold_ceiling=35 | configuration.md: 54 rows state a step the field does not enforce, and more |
| D6-s1-90 | low | hygiene | 1.0 | 0.0 | heat-curve.md says off commands your minimum; off publishes 0 |
| D6-s1-91 | low | hygiene | 2.0 | 0.0 | README states two start-up sensor states the integration does not publish |
| D6-s1-92 | low | hygiene | 4.0 | 3.0 | setup.md says three finish answers; the menu has four |
| D6-s1-93 | medium | hygiene | 2.0 | 0.0 | Fallback text says the optimizer actuates nothing; boost and comfort still switch the pump |
| D6-s1-94 | medium | bug | 3.0 | 0.0 | Escape on a slot menu also closes the enlarged view |
| D6-s1-95 | low | bug | 6.0 | 1.0 | The phone legend wraps to six rows in the enlarged view, not one scrolling row |
| D6-s1-96 | low | hygiene | configure_button_slots=26; nonadmin_assign_hint=1; idle_reasons_missing=1 | configure_button_slots=0; nonadmin_assign_hint=0; idle_reasons_missing=0 | dashboard-card.md: three descriptions wider or narrower than the card |
| D6-s2-81 | medium | hygiene | 10.0 | 0.0 | Price-currency repair names the wrong label currency |
| D6-s2-82 | low | hygiene | 1.0 | 0.0 | Lower-floor repair sends the user to a page without the field |
| D6-s2-83 | low | hygiene | 7.0 | 0.0 | Factory reset text omits seven settings that are kept |
| D6-s2-84 | medium | bug | 2.0 | 0.0 | Resetting learned values keeps the learned room heat source values |
| D6-s2-85 | low | hygiene | 2.0 | 0.0 | Two comfort repairs claim a permanent violation that does not occur |
| D6-s2-86 | low | hygiene | feedback_off_lift=2; dhw_gate_low=22 | feedback_off_lift=0; dhw_gate_low=30 | Two pump-control hints state a set-point the arbiter does not write |
| D6-s2-87 | medium | hygiene | 100.0 | 9.0 | What-if wood price is labelled SEK but added in the feed's currency |
| D6-s4-81 | medium | hygiene | 9.0 | 0.0 | Setpoint advice says it covers the heaviest draw when it does not |
| D6-s4-82 | low | hygiene | grade_without_heat_reading=100; card_partload_note=1.1 | grade_without_heat_reading=0; card_partload_note=1.0 | Two card explanations contradict what the backend computes |
| D6-s5-81 | low | hygiene | 8.0 | 0.0 | tests/README.md: eight stale statements about the gate |
| D6-s5-82 | low | hygiene | dev_doc_claims_web_fragments=1; dev_doc_claims_orchestrator=2 | dev_doc_claims_web_fragments=0; dev_doc_claims_orchestrator=0 | Two seat texts omit that harness_headers.py needs the gate lease |
| D6-s5-83 | low | hygiene | dev_doc_claims_dev_readme=1; dev_doc_claims_audit_readme=14 | dev_doc_claims_dev_readme=0; dev_doc_claims_audit_readme=0 | dev/README.md and dev/audit/README.md name a missing job and missing self-tests |
| D6-s6-81 | medium | bug | 24.0 | 0.0 | "Pre-heating before colder weather" is shown during wind, never before cold |
| D6-s6-82 | low | bug | 2000.0 | 0.0 | "Covered by solar surplus" counts energy the surplus did not cover |
| D6-s6-83 | low | hygiene | translation_constraints=18; translated_names=17 | translation_constraints=0; translated_names=0 | Translations drop constraints and name labels that are not shown |
| D6-s7-81 | low | hygiene | 1.0 | 0.0 | CONTRIBUTING.md says CodeQL always runs after a merge; light pushes skip it |
| D6-s7-82 | low | hygiene | 1.0 | 0.0 | fixer.md cites a decision file at a path that moved |

Ids start at 81 so that they cannot collide with the round's own D6 seats.

## Non-findings

- README: the learner converges towards a 35 % larger heat loss without overshoot, cuts the comfort breach, and leaves a correct model alone: `SLOW=1 PYTHONPATH=tests/hastub python3 tests/rolling.py` -> rc 0; the six learner checks ok
- configuration.md:490: switching the hot-water schedule off costs more. Off is cheaper as shipped in 16 of 16 moving-price cells, but only because the assumed draws differ; at equal draws it is cheaper in 2 of 16: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/catchup-m2/dhw_schedule_cost.py` -> eq_cheaper_adj_moving_prices=2 of 16; flat 0 of 3
- README: anti-legionella is on by default at 60 C every 7 days: `ThermalParameters() defaults` -> True, 60.0, 7.0
- strings.json and translations/en.json are byte-identical: `cmp strings.json translations/en.json` -> rc 0
- Free-text window, tariff, COP map and manual-slot parsers accept every documented form (wood slots were not driven over formats): `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/catchup-m2/run.py --only B3` -> only the fee-rule checks are false
- Second passes over option texts, topology strings and the remaining service, issue and entity sentences: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/catchup-m2/run.py --only F3 (and G4)` -> units_false=0 in both
- Candidates dismissed on reading (rows.tsv keeps them as false): README:752 six more disabled entities; configuration.md:270 and 346; how the derate limit rounds to 0.17; the ErP hint; apply_manual_plan's 20 h clamp; register 711; 'leaving the house warm'; notify blueprints; architecture.md:91 and 448; dashboard-card.md:318, 777 and 831; the room-spread name; INSTRUMENTS.md's heading; services.yaml's source comment; set_boost's block text: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/catchup-m2/run.py` -> reading-dependent, disclosed elsewhere, or not shown to a user

## Leads

- `custom_components/heatpump_optimizer/config_flow.py` async_step_thermal / async_step_zones: After Quick setup, 'Continue setup' with direct values renders factory defaults; submitting them unchanged overwrote 9 derived values (leads.py).
- `custom_components/heatpump_optimizer/dhw_planner.py` _apply_dhw_min_run: A local search from the plan's own schedule found cheaper hot-water plans: median 1.7 %, max 9.8 % on moving prices, 0.1 % flat (dhw_schedule_cost.py). Tank-only simulation, synthetic profiles.
- `custom_components/heatpump_optimizer/services.py` assign_entity: Accepted a sensor the building page refuses as shared with room source A (room_source_entity_shared). Seen once in a draft check, not in a harness.
- `custom_components/heatpump_optimizer/sysid.py` ceiling probe: At a 120 min interval the probe ran 04:00-06:00, past the documented 23:00-05:00 window. One run, not in a harness.

## Not finished

34955 of 41154 units have no executed check, listed per file in not_reached: mostly translated prose, the card's and topology.py's non-English text, the 2026-09 plan, HANDOVER history and release history.

## Exposure

docs/ and README (D6's own text). Round 11's D6 coverage rows (enumerator, not_reached) were read, and its checkers were run for leads; some of their output replays round 11 rows and was not used. No round-12 finder output was read.

Security or privacy matters met: 0.
