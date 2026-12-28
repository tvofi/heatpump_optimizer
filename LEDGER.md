# R12-TEXT-verify-docs Verification Ledger

Base ref: `origin/handoff/r12-batch-v-docs` (`b7c3b21b6ff176e73a2200c287aaaa81132fc006`)
Docs commits pushed to `refs/heads/handoff/r12-batch-v-docs-r2`: `55d3dce9e8` (factual/reverted fixes), `f56d21dc92` (>40-word prose splits, `#4379`).
Note: `b7c3b21b6f` merged `origin/handoff/r12-batch-r-r4` onto `origin/main` and accidentally reverted 31 hunks of `docs/configuration.md` from `#4965` and `#4968` while also dropping `zone_learning.py` from `docs/architecture.md`. Every item below was re-verified against production code at `b7c3b21b6f` and corrected where drifted.

## R12-TEXT-docs-setup — Issues (15)

- `#4367` (`D5-k1-1`, `D5-k2-36`): cured by `#4965` — `docs/setup.md` lists up to five finish-setup answers matching `config_flow.async_step_finish_setup`.
- `#4368` (`D5-k1-2`, `D5-k2-37`): corrected here — `batch-r-r4` merge reverted `#4965` hunks 1, 11, and 23 in `docs/configuration.md` (field placement, comfort-table deduplication, Wood furnace row); restored and verified against `config_flow.py` and `check_one_home()`.
- `#4373` (`D5-k1-5`): cured by `#4965` — `docs/CONTRIBUTING.md` provides `./tests/run.sh` and links `tests/README.md`.
- `#4375` (`D5-k1-6`): cured by `#4965` — `README.md` HACS and Marketplace steps include `https://github.com/tvofi/heatpump_optimizer` and category **Integration**.
- `#4376` (`D5-k2-35`): cured by `#4968` — `README.md`, `docs/setup.md`, and `docs/how-it-works.md` state savings deduct estimated firewood cost (`wood_fuel.py` `saving_wood_cost`).
- `#4432` (`D17-k1-A2`): cured by `#4965` — `docs/configuration.md` AI setup assistant table states empty submit is refused with an error (`config_flow.HeatPumpOptimizerOptionsFlow.async_step_assistant`).
- `#4455` (`D17-k3-5`): corrected here — `batch-r-r4` merge reverted `#4965` multi-entry refusal text in `docs/configuration.md`; restored here to match `services.py:handle_set_thermal_params` (`_refuse_presence_without_tank` refuses the entire call before writing).
- `#4475` (`D10-k2-9`): cured by `#4965` — `README.md` entity table documents `Second Heat Source Status`, `Second Heat Source`, and `Second Heat Source Manual Control`.
- `#4519` (`D6-k1-1`, `D6-k1-3`): cured by `#4965` — `README.md` states the step-response arm check (`zone_groups` / missing constants, not slab refusal) and that only the first plan without an indoor sensor assumes 21 °C.
- `#4520` (`D6-k1-2`): cured by `#4965` — `docs/index.html` `03-menu.png` alt text lists all five finish-setup menu options.
- `#4521` (`D6-k1-4`, `D6-k1-6`, `D6-k1-7`, `D6-k1-8`): corrected here — `batch-r-r4` merge reverted all 54 box-field `, N steps` removals and related table fixes in `docs/configuration.md`; restored and verified against `config_flow.py`.
- `#4523` (`D6-k1-10`, `D6-k1-11`, `D6-k1-12`): cured by `#4965` — `docs/setup.md` states Reconfigure screens, Quick setup wood-furnace detection toggle precondition, and device pre-fill scope.
- `#4529` (`D6-k1-19`): cured by `#4965` — `docs/CONTRIBUTING.md` states `## Contribution licence` refuses `n/a` (and `## Head` requires the 40-char commit SHA).
- `#4537` (`D6-k2-11`, `D6-k2-13`): cured by `#4965` — `docs/img/setup/01-first-screen.png` / `render_first_screen.mjs` include the optional scenario savings checkbox and `README.md` / `docs/img/readme/` cover Tibber and price-sensor sources.
- `#4576` (`D14-k2-D4`): cured by `#4965` — `tests/doc_claims.py` pins `README.md`'s 6-languages count and named list directly against `SHIPPED_LANGS` with null control.

## R12-TEXT-docs-setup — Carries (8)

- `D5-s1-03`: cured by `#4965` — `docs/setup.md` finish menu (up to five answers), `docs/img/setup/01-first-screen.png`, and `README.md` agree with `config_flow.py`.
- `D5-s1-04`: cured by `#4965` — `README.md` and `docs/heat-curve.md` state heat-curve settings are configured in Options (not initial setup) and both sensors start disabled by default.
- `D5-s1-07`: corrected here — `README.md` already states 25 settings pages among 29 options pages (`#4965`), while `batch-r-r4` merge reverted `docs/configuration.md` to `twenty-four`; restored `twenty-five` matching `config_flow._OPTION_PAGES` (29 total: 25 settings, 2 read-only, 1 search, 1 action).
- `D6-s1-89`: corrected here — `batch-r-r4` merge reverted `docs/configuration.md` box-step rows, bare 35 °C / 30 °C ceiling hold (`pump_arbiter.py:807-813`), and five power/energy meters; restored all three here and added the 2 mm/h full-strength rain-multiplier clarification (`thermal_model.py:3164-3166`).
- `README.md` fact 6 (`writes again every 5 minutes`): cured by `#4965` — `README.md` states it writes again on each optimization cycle and every 5 minutes while the plan keeps the heat pump power switch on (`supply_hold.py`).
- `D6-s7-25`: cured by `#4965` — `docs/CONTRIBUTING.md` states `## Contribution licence` refuses `n/a` and that a light push to `main` decides each CodeQL leg like a PR and skips `python` (`tools/pr/codeql_scope.py`).
- `D6-s1-91`: cured by `#4965` — `README.md` states `Heat Pump Action` is unknown before the first plan and `Optimization Schedule Steps` is `0` before the first solve (`sensor.py`).
- `docs/configuration.md` forecast-row size (`1.1 to 1.8 kB`, `8 to 13 MB`): corrected here — `batch-r-r4` merge reverted it back to `1 kB` / `8 MB`; restored `1.1 to 1.8 kB` and `8 to 13 MB` here.

## R12-TEXT-docs-mechanics — Issues (13)

- `#4369` (`D5-k1-3`, `D5-k2-41`): cured by `#4968` — `docs/heat-curve.md` counts all 14 settings, includes UI labels, and links `configuration.md`.
- `#4370` (`D5-k1-4`): cured by `#4968` — `docs/how-it-works.md` names `Grid peak tariff` and 15- and 60-minute windows (`grid_fee.PEAK_WINDOW_OPTIONS`).
- `#4371` (`D5-k2-39`, `D5-k2-40`): cured by `#4968` — `docs/how-it-works.md` states lower-floor `wind_speed * 0.5` / `precipitation * 0.5` and one-zone (5) vs two-zone (6 + 1 continuation, 7 in `_dhw_space_starts`) start counts (`optimizer.py`).
- `#4372` (`D5-k2-43`): cured by `#4968` — `docs/how-it-works.md` names the `tests/stress.py` winter scenario and plain-thermostat reference for the Savings column and gives provenance for every figure.
- `#4526` (`D6-k1-15`): cured by `#4968` — `docs/how-it-works.md` names `Learning Run System Identification`, `SWEEP_FRACTIONS` (`0 %, 50 %, 25 %, 100 %, 75 %`), and shipped UI labels (`strings.json`).
- `#4522` (`D6-k1-9`): cured by `#4968` — `docs/heat-curve.md` states off and unload write displace `0` (or stored baseline for kind persistent), matching `heat_curve.py`.
- `#4525` (`D6-k1-14`): cured by `#4968` — `docs/dashboard-card.md` states ~8px font at 540 px column, `Configure -> Savings, grid & solar -> Savings vs comfort`, `show_stats`, and the five tabs.
- `#4377` (`D5-k2-38`): cured by `#4968` — `docs/ecl110.md` is linked from `README.md`, `docs/heat-curve.md`, and `docs/configuration.md`; `n_orphan_doc.py` reports `orphan_doc=0`.
- `#4378` (`D5-k2-42`): cured by `#4968` — `docs/architecture.md` states 10 admin-only actions (8 mutating + 2 read-only AI assistant) and 9 with `supports_response` (`services.py`).
- `#4379` (`D5-k2-44`): corrected here — `#4968` deferred 235+ >40-word prose sentences; split every editable >40-word prose sentence across all 10 docs-surface files (`text_ledger.py` remaining editable >40w prose = 0).
- `#4535` (`D6-k2-1`): cured by `#4968` — `docs/automations.md` and `blueprints/automation/economy_mode_on_price_peak.yaml` state current price includes spot plus configured DSO transfer fee.
- `#4536` (`D6-k2-10`): cured by `#4968` — `docs/automations.md` and `blueprints/automation/notifications.yaml` state `heatpump_optimizer_input_stale` covers required and optional tracked inputs.
- `#4534` (`D6-k2-8`): cured by `#4968` — `custom_components/heatpump_optimizer/services.yaml` header lists all 10 admin-only actions matching `services.py`.

## R12-TEXT-docs-mechanics — Carries (16)

- `#4851` (`docs/configuration.md` pump duty verdict `*unknown*` -> `*unmeasured*` in 3 places): corrected here — `batch-r-r4` merge reverted all 3 places back to `*unknown*`; restored `*unmeasured*` (sensor label "Unmeasured") in all 3 pump duty passages while leaving Home Assistant's own `*unknown*` beside `*unavailable*` untouched.
- `D5-s1-01`: cured by `#4968` — `docs/heat-curve.md` and `README.md` state both MQTT topics and heat-curve entities restore neutral (`0` / stored baseline) on off and unload (`heat_curve._mqtt_restorer`).
- `D5-s1-02`: cured by `#4968` — `docs/setup.md`, `README.md`, and `docs/how-it-works.md` state savings deduct estimated firewood cost (`wood_fuel.py`).
- `D5-s1-05`: cured by `#4968` — `docs/how-it-works.md` names `Grid peak tariff`, 15- and 60-minute windows (`grid_fee.PEAK_WINDOW_OPTIONS`), and `0.0 kW` headroom before the month records peaks.
- `D5-s1-06`: cured by `#4968` — `docs/dashboard-card.md` documents all four two-tank plumbing controls (`How the tanks are joined`, `Heat pump inlet`, `Hot-water exchanger`, `Save plumbing`).
- `D5-s1-08`: cured by `#4968` — `docs/heat-curve.md` cites no unreachable working branch for default bands or write caps.
- `D6-s9-02`: corrected here — `#4968` fixed away recovery, feed-first currency, heavy-day sensor, and automations placeholder targets in `docs/index.html` and `README.md` (and `coordinator.py` snapshots `duty_switch`), while `README.md` and `docs/index.html` still described the MQTT heat-curve path as writing an on/off decision and displace together; updated both files here to distinguish the offset command topic (integer displace) from the optional legacy JSON topic (`heat_pump_on`, `heat_curve.py`).
- `D6-s1-85`: cured by `#4968` — `README.md` lists all registered actuator restorers executed on unload/removal (`off_restore.py`).
- `D6-s1-87`: cured by `#4968` — `docs/how-it-works.md` aligns all 6 non-overlapping mechanism rows with production (`external_heat.py`, `draw_range.power_floor_kw`, multi-step actuation per solve, local irradiance sensor step-0/current scope, `price_model.py` clip-then-renormalise, `learning_freeze.py` room-air scope).
- `D6-s1-96`: cured by `#4968` — `docs/dashboard-card.md` lists all 7 exact idle reasons (including silent mode and learned capacity), all 7 input problem words, and notes `Configure` names a primary page while some slots live elsewhere (non-admin picker hint is card behaviour in `R12-SEAM-card-visual-F`).
- `R12-TEXT-act-wrong-first` fact 1 (`no_cooling_circuit` writes Heating under Off and Observe): corrected here — `batch-r-r4` merge reverted `docs/configuration.md`; restored to state writes occur under every *Pump duty control* setting including *Off* and *Observe* (`supply_hold.return_heating`).
- `R12-TEXT-act-wrong-first` fact 2 (disinfection switch Observe not published on hot-water sensor): corrected here — `batch-r-r4` merge reverted `docs/configuration.md`; restored to state Observe keeps switch state in coordinator data rather than publishing `dhw_disinfection_switch`.
- `R12-TEXT-act-wrong-first` fact 4 (anti-legionella up to 9 days early at 14-day interval): corrected here — `batch-r-r4` merge reverted `docs/configuration.md`; restored to state earliest re-run default 5 days (up to 9 days early at 14-day interval), matching `docs/how-it-works.md`.
- `R12-TEXT-act-wrong-first` fact 6 (manual-off return after 10-minute pause and cycle/5-min cooling rewrite cadence): corrected here — `batch-r-r4` merge reverted `docs/configuration.md`; restored cycle and 5-minute power-switch-on rewrite cadence and 10-minute minimum pause return wording (`supply_hold.py`).
- `R12-TEXT-act-wrong-first` fact 7 (supply sensor changes planned DHW efficiency/cost even with lift pricing off): corrected here — `batch-r-r4` merge reverted `docs/configuration.md`; restored to state assigning the supply sensor changes planned hot-water efficiency and cost through its charging offset priors even with *Price the supply temperature lift* off.
- `R12-TEXT-act-wrong-first` fact 8 (power feedback off follows planned power up to ceiling, not inlet plus lift): corrected here — `batch-r-r4` merge reverted `docs/configuration.md`; restored to match `pump_arbiter.py`.

## Additional Merge Regression Found & Corrected (1)

- `docs/architecture.md` module map (`zone_learning.py`): corrected here — `batch-r-r4` dropped `zone_learning.py` from `docs/architecture.md` even though `custom_components/heatpump_optimizer/zone_learning.py` remains on disk (`tests/entities.py` pins the module map to all 147 package modules); restored here.

## Tally

- Total ledger rows: 53 (15 setup issues, 8 setup carries, 13 mechanics issues, 16 mechanics carries/facts, 1 merge regression)
- Corrected here: 16
- Cured by prior PRs: 37 (`#4965`: 16, `#4968`: 21)
