# D5-s1, audit round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 54 findings, 10 non-findings, 4 leads.

## Method

1. `mech.py` takes the links, anchors, headings, paragraphs, paths and sentence lengths.
2. Helper agents read every comment unit and document sentence beside the code and wrote one to three code anchors per unit (`claims_m4.jsonl`, `claims_m3.jsonl`). An anchor is a pattern run over the file with comments and docstrings blanked (`blank.py`), so a comment cannot confirm itself.
3. Other helpers then tried to refute every contradiction. The seat read the summary of every contradiction that survived, the full text of all comment units among them and of the document sentences behind the main findings, overruled six more as loose wording, and checked the code of the ones users depend on.
4. `truth.py` executes all anchors and writes `LEDGER_M4.tsv` and `LEDGER_M3.tsv`.
5. `reader_paths.py` executes the reader-path troubles; `paths.jsonl` holds the walk of 3 readers over 10 documents. Its dead end at `dev/archive/backlog.md` is an artefact of the export: the baseline ref holds the file.

The helpers were of the kind `frugal:builder`: `frugal:scout` refused the work because it may not write files.
6. Part 2 (a second session) retried the 20 unanswered links with `links_part2.py`, and ran `concise.py` over all 4313 units for C3 and C4; the seat itself judged every candidate (`concise_judged.json`).

## Coverage

| step | universe | examined | not reached |
|---|---|---|---|
| D5.M1 | 10 | 10 | 0 |
| D5.M2 | 485 | 465 | 20 |
| D5.M3 | 4591 | 4591 | 0 |
| D5.M4 | 4313 | 4313 | 0 |

- D5.M1: Each of the 10 documents walked for readers A (new user), B (feature configuration), C (developer): 30 cells in paths.jsonl; reader_paths.py executes the places kept. Known D5-s1-01 to -06 and D5-s2-08, -10, -11 met and not repeated.
- D5.M2: mech.py: 0 broken internal links or anchors, 0 heading defects, 0 repeated paragraphs, 0 orphan documents. Each external URL was requested once; the ones not reached are on hosts or repositories this container's network policy refuses (HTTP 403 from the proxy).
- D5.M3: LEDGER_M3.tsv rows every sentence: 3639 true, 124 false, 133 unverifiable, 695 without a claim. The count is enumerate.py --seat-counts' own for this step.
- D5.M4: LEDGER_M4.tsv: 3680 true, 173 false, 8 unverifiable, 452 without a claim; text_ledger.py check --plant exits 0 with unrowed=0 and plant_refused=1. Redispatched items in files of other seats' cells are not_reached here. Known D5-s9-03 met.

## Findings

### D5-s1-01 (low, D5.M1) 12 places in README, configuration, how-it-works and dashboard-card stop a reader or tell two things

On the three reader paths, 12 sentences point at a heading, row or page that is not there, or contradict the document or code they lean on.

- Value: 12 places from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/reader_paths.py`
- Perturbation: reader_paths.py --perturb DOC: the quoted sentences of DOC are dropped in memory; troubles_in_<DOC> goes to 0, the other documents keep theirs. Observed: 0
- Property: A cross-reference, field name or statement a reader follows resolves in the documents and agrees with them.

Rows of TROUBLE in reader_paths.py: the quote, its kind and the file that contradicts it. The setup-order and evidence contradictions are findings 02 to 05, not repeated here.

### D5-s1-02 (low, D5.M3) README, setup.md and configuration.md put the device pre-fill after Quick setup; the wizard runs it first (7 units)

7 units state a setup order the config flow does not have: the device page runs before the house questions and leads to them, not to the menu.

- Value: 7 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 02: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: The described order of the setup pages is the order config_flow.py returns them in.

- `README.md#81184b8af4` line 393: Quick setup runs the device-read page first and the house questions after it (config_flow.py async_step_quick_setup), not device read after Quick setup; and the expert 'Two-zone and solar' page has no buffer tank field, which is asked on the Thermal model page (config_flow.py async_step_thermal / async_step_zones).
- `docs/configuration.md#3bd3be8603` line 150: The pre-fill screen comes before the Quick setup questions, not after (config_flow.py async_step_quick_setup calls async_step_device_prefill first); it only reappears afterwards for late suggestions.
- `docs/setup.md#1a75b8a2f8` line 263: The device pre-fill screen comes before the questions page; submitting the page goes to any late suggestions or to the finish menu (config_flow.py async_step_quick_setup, _keep_answers).
- `docs/setup.md#619dc2fe51` line 278: On the quick path the flow goes from the device page to the Quick setup questions, not the menu (config_flow.py _after_device_page).
- `docs/setup.md#836bfb72bf` line 312: On the quick path (where the sentence's screen always appears) declining goes to the Quick setup questions, not the menu (config_flow.py _after_device_page).
- `docs/setup.md#d67697d905` line 197: Quick setup is the third entry of System overview & setup, after Your system, as configured and Set-up check.
- `docs/setup.md#25cf989882` line 0: Says submitting the Quick setup page moves to the device pre-fill screen and the wizard then continues to the menu, but the pre-fill runs before the questions on the quick path and continues to the Quick setup page (config_flow.py:3072-3085, 2996).

### D5-s1-03 (medium, D5.M3) Docs promise nothing is written in Off, Observe or cooling; 9 units contradict pump_arbiter/supply_hold writes

9 units say the optimizer leaves the pump alone in a state in which the code still writes a mode, a set-point, a frequency or a circulation pump.

- Value: 9 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 03: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: A state the documents call "writes nothing" has no reachable service call in the code.

- `docs/configuration.md#40be79f91e` line 1107: Turning Optimizer active off does write the fallback row: the ROW release writes the baseline mode and hot-water set-point (and night values) on mode-off (custom_components/heatpump_optimizer/pump_arbiter.py:2196-2220,2327).
- `docs/configuration.md#0f55492113` line 1162: Cooling does not stop every write: the compressor frequency command only checks _plan_let_go (not the cooling mode), and the night-schedule registers are written without a cooling check (custom_components/heatpump_optimizer/coordinator.py:7736, pump_arbiter.py:1652-1675).
- `docs/configuration.md#aa873c5cce` line 1216: With No cooling circuit on, Observe does write: a cooling mode is written back to heating regardless of the pump duty setting (custom_components/heatpump_optimizer/supply_hold.py:278).
- `docs/configuration.md#0abb6bfcc5` line 1216: Off keeps no ledger but still writes the mode to return a cooling mode to heating while No cooling circuit is on (custom_components/heatpump_optimizer/supply_hold.py:278).
- `docs/configuration.md#07c5b43176` line 1162: The circulation pump is not switched on: it is restored to the on/off state it read before the first write, so it can be switched off (custom_components/heatpump_optimizer/circulation.py:127-129,262-266, off_restore.py:531-539).
- `docs/configuration.md#9f7f52f2b6` line 1022: An idle step does write the mode in one case: with space heating alone blocked and hot water enabled, the hot-water mode is written (custom_components/heatpump_optimizer/pump_arbiter.py:1146-1147).
- `docs/configuration.md#2e32b20e3e` line 1086: A system-identification experiment does not get the fallback row: it is served as a space, idle or (sweep) hot-water step (custom_components/heatpump_optimizer/pump_arbiter.py:1324-1326,1340-1349).
- `docs/automations.md#fd5cb04922` line 3: Pump duty control at Control also actuates (mode and set-point entities written, pump_arbiter.py) with no switch, heat-curve or frequency path; README.md:236 adds "as long as Pump duty control stays Off".
- `docs/configuration.md#7830743463` line 101: Pump duty control at Control also writes the pump mode and set-point entities with no switch, heat-curve or frequency path (pump_arbiter.py); README.md:236 adds that condition.

### D5-s1-04 (medium, D5.M3) Docs say a heat pump power meter alone gives a real COP; cop_observability also needs heat or a COP sensor (5 units)

5 units misstate which sensors make the COP measured: a power meter alone does not, a COP sensor alone does.

- Value: 5 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 04: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: The evidence a document names for a measured figure is what the code requires for it.

- `docs/how-it-works.md#4f325978e8` line 1215: A power meter alone does not give a real (measured) COP: that also needs a heat reading or COP sensor; otherwise the efficiency is the model's own (thermal_model.py:1443-1447).
- `docs/how-it-works.md#401bc82ee0` line 1279: A power meter alone does not make COP observable: without a heat reading the scale trains on the commanded-versus-measured power ratio and the efficiency stays the model's own (thermal_model.py:1443, thermal_learning.py:1075).
- `docs/how-it-works.md#e0f2af6e90` line 1292: A COP is also measured from a configured COP sensor (not marked estimate), and the heat side also counts a flow meter with supply and return probes, not only a heat energy or thermal power meter (thermal_model.py:1527-1540,1443).
- `docs/configuration.md#d6412c8d6a` line 805: A COP sensor marked as metered gives a measured, graded COP with no heat reading: cop_observability returns the sensor state before it tests measured_heat (accuracy.py:927), and cop_measured accepts cop_sensor alone (thermal_model.py:1448).
- `docs/architecture.md#56265508ed` line 517: With a COP sensor configured, cop_observability returns a COP-sensor state before testing measured heat (accuracy.py:920-926), so an electric meter with no measured heat does not then read "not measurable".

### D5-s1-05 (medium, D5.M3) Docs accept either wood-tank probe; a bottom probe alone gives no wood temperature and no free heat (5 units)

5 units describe wood-tank behaviour for a bottom-only or probe-less house, or a top-over-bottom test, that external_heat.py does not have.

- Value: 5 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 05: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: What a document says a wood-tank probe enables is what wood_mean_temperature and the detector return for it.

- `docs/how-it-works.md#86c346323c` line 1023: Only a top probe (with or without bottom) can initialise the wood tank: a bottom-only probe selects the two-tank layout but the wood temperature reads None and the model falls back to one tank (external_heat.py:85-101, coordinator.py:4334).
- `docs/how-it-works.md#c1799d9080` line 1023: Without the top probe there is no free heat at all: displacement returns early when wood_top is None, so a burn is not the bounded free heat (external_heat.py:516-521); only suppression of hot water remains.
- `docs/setup.md#cca59bcf45` line 238: A bottom probe alone selects the two-tank layout but the wood tank temperature reads None without a top probe, so the two-tank physics does not run (external_heat.py:95, coordinator.py:4334).
- `docs/how-it-works.md#20be1e94cd` line 1004: The fade ends early only when the wood tank mean (top/bottom average) is no more than 2 K above the pump tank, i.e. no surplus energy; stratification (hot top over cold bottom) is never tested (external_heat.py:85-112,624).
- `docs/setup.md#db3b2e5e25` line 243: The charge counts as spent only when the top/bottom mean is no more than 2 K above the pump tank; stratification is not tested (external_heat.py:100-112,624).

### D5-s1-06 (medium, D5.M3) AI setup review: "leaving the form unchanged writes nothing", but it is pre-filled with proposals that save (2 units)

Submitting the review form unchanged stores the proposed values, and zone proposals carry comfort temperatures the page says are never proposed (2 units).

- Value: 2 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 06: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: The consent wording of the review page states what submitting it stores.

- `docs/configuration.md#2ce98b85f0` line 1822: The review fields are pre-filled with the proposed values as suggested_value, and every submitted value that differs from the stored one is written, so submitting the form unchanged saves the proposals; only cleared fields write nothing (assistant_flow.py _review_fields/_approved_changes, config_flow.py:2227).
- `docs/configuration.md#5d2c449e80` line 1825: Zone suggestions carry day_c and night_c, which are comfort target temperatures (5-28 °C), and the brief asks the assistant for them (assistant.py _zones_brief; zone_answers.py SUGGESTED_RANGES).

### D5-s1-07 (low, D5.M3) how-it-works.md describes a one-state sysid regression that production never runs (5 units)

5 units explain the harness-only identify() fit; a live experiment is fitted by the two-state identify_slab() with another prior, width and weight.

- Value: 5 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 07: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: The described identification fit is the one production runs.

- `docs/how-it-works.md#935aacc505` line 1473: A live experiment is fitted by identify_slab, a two-state (room plus declared slab) rollout fit of UA, room capacity and gains; the one-state regression on (T_room - T_out), power and a constant is harness-only (sysid.py:2262-2267).
- `docs/how-it-works.md#8c0eef230a` line 1489: The prior is the house's learned night free heat in kW (night_gains_prior_kw) with a fixed 0.1 kW width, not configured gains over thermal mass with a noise-calibrated weight (sysid.py:1946,2697); that form is the harness-only one-state fit.
- `docs/how-it-works.md#2a276fcdc9` line 1489: The production slab fit makes no first residual pass and uses a fixed prior width of 0.1 kW, not 0.5 kW (sysid.py:631,2697).
- `docs/how-it-works.md#b5a741ba18` line 1489: The prior weight in the production fit is a constant (0.1 kW width), not scaled by the night's measured noise (sysid.py:2697).
- `docs/how-it-works.md#c4708c2f88` line 1497: The production two-state fit has no two-column fallback and always reports a gains figure; the degradation exists only in the harness-only identify() (sysid.py:2506-2532, 2262).

### D5-s1-08 (low, D5.M3) README lists two repair notices that are retired and only ever cleared (2 units)

2 notices in the README list can never be raised: their issue ids are only cleared by setup_history.py.

- Value: 2 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 08: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every notice the README lists is raised by some path.

- `README.md#bc13bff1b1` line 1032: No such repair notice exists: its issue id return_sensor_shared is retired and only cleared (setup_history.py:330-331).
- `README.md#9e067a3341` line 1033: No such repair notice is raised: floor_return_implausible is retired and only cleared (setup_history.py:330-331); a reading over 12 K above the room is just ignored (slab_seed.py).

### D5-s1-09 (low, D5.M3) README.md: 5 further sentences contradict the code

In README.md, 5 sentences outside findings 02 to 08 state a behaviour, limit, name or count the code does not have.

- Value: 5 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 09: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every mechanism sentence of the document is true of the code path it describes.

- `README.md#468cd7b1c0` line 450: The two-zone/solar wizard page (async_step_zones) asks no buffer tank volume; buffer volume is asked on the preceding Thermal model page (config_flow.py async_step_thermal).
- `README.md#37dfa257b5` line 496: A sensor that waits for configuration or evidence reports unavailable, and Home Assistant drops extra attributes of an unavailable entity, so it cannot say which it is waiting for on the entity (sensor.py _WaitsForEvidenceMixin.available; the card keys the reason by sensor instead, www/heatpump-optimizer-card.js HEALTH_WAITING).
- `README.md#09f83e7379` line 518: CUR in the tables is not the instance currency where the price feed declares one: the feed's code is used first, then the last adopted one, then the instance's (currency.py figure_currency; coordinator.py self.currency).
- `README.md#5f882f810e` line 855: The price source's own field (Tibber token or price entity) is also vol.Required, so the flow does not proceed without it either (config_flow.py _price_page, about line 2861).
- `README.md#8b462bcc79` line 867: The capacity tariff is not a cap: it is a priced term (peak_cost / peak_cost_smooth) in the solver's objective (optimizer.py:147-149, tariff.py:1212); only the fuse guard caps power.

### D5-s1-10 (low, D5.M3) docs/architecture.md: 4 further sentences contradict the code

In docs/architecture.md, 4 sentences outside findings 02 to 08 state a behaviour, limit, name or count the code does not have.

- Value: 4 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 10: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every mechanism sentence of the document is true of the code path it describes.

- `docs/architecture.md#fe8bf10e5f` line 87: Open-Meteo and Tibber are reached over HTTP with aiohttp (open_meteo.py; price_model.py:1008-1013), not through a Home Assistant entity or service.
- `docs/architecture.md#c6e1870c4c` line 91: open_meteo.py is not the only network client: Tibber prices are fetched by price_model.py:1008-1013 with a session from coordinator.py (about line 4481), and config_flow.py also calls Tibber.
- `docs/architecture.md#5d3a66432d` line 431: PV surplus does not replace the import price: prices stay the raw import prices and the optimizer charges consumption piecewise against the surplus passed as pv_surplus (coordinator.py _pv_surplus_series, about line 4935).
- `docs/architecture.md#bb44819856` line 521: The Zone groups options pages edit stored fields but are built by zone_flow.py's own step functions, not from config_flow's field registry.

### D5-s1-11 (low, D5.M3) docs/configuration.md: 22 further sentences contradict the code

In docs/configuration.md, 22 sentences outside findings 02 to 08 state a behaviour, limit, name or count the code does not have.

- Value: 22 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 11: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every mechanism sentence of the document is true of the code path it describes.

- `docs/configuration.md#49d894d11a` line 84: On this wizard screen the box is pre-ticked: after_user_step stores scenario_savings_enabled=True before showing it (scenario_offer.py:724-726) and _field_marker defaults to the stored value (config_flow.py:2015-2018).
- `docs/configuration.md#574aa1e1ec` line 253: The zones page stores an explicit two_zone_mode answer, and off models one zone whatever the fields hold; key presence only switches two zones on under the automatic mode (zone_flow.py zones_submitted, config_flow.py async_step_zones).
- `docs/configuration.md#99ac75706c` line 384: Set-up check is not read-only: its confirm step writes the accepted figure to the entry options (setup_page.py _confirm_apply).
- `docs/configuration.md#0862ae5798` line 384: Pages do write other pages' values: Quick setup and the Building questionnaire derive thermal-model, buffer and zone settings, and Set-up check writes thermal or hot-water figures (config_flow.py _preset_save, quick_setup.reanswer).
- `docs/configuration.md#4f44912c4e` line 870: With no return sensor the floor is anchored on the buffer tank, floor return or valve outlet reading, and falls to 35 °C only when none of them reads (flow_anchor.py:62, pump_arbiter.py:639).
- `docs/configuration.md#36403cbcac` line 920: The headroom required is the configured lift (_floor_lift_k: flow_min_lift_k, raised to the heating start hysteresis), not a fixed 5 K (pump_arbiter.py:735-737).
- `docs/configuration.md#5e7b01745e` line 1211: Under Control any Heating, DHW or Heating + DHW reading is marked as the optimizer's own whoever set it, so a mode set by someone else is not a limit and is rewritten (custom_components/heatpump_optimizer/pump_arbiter.py:456-472).
- `docs/configuration.md#6a117f9d52` line 1216: Any pass of a step with the latch holding marks the row device-fault, so a fault starting in the first minutes of a 15-minute step latches (10 min) within that same step and it does not keep its own verdict (custom_components/heatpump_optimizer/duty_ledger.py:130,224).
- `docs/configuration.md#bb53b590dd` line 1216: Mode writes are recorded with the reasons step, lead or release, not with plan, boost, early cut-off, supply hold or frost hold, which name supply-switch writes (custom_components/heatpump_optimizer/pump_arbiter.py:1475,1505, duty_ledger.py:56).
- `docs/configuration.md#aa6ebc4c79` line 1332: When the indoor sensor is unset or unreadable, the room list's mean is what the model runs on (single zone), with the lift setting off (custom_components/heatpump_optimizer/coordinator.py:1762-1770,4255-4257).
- `docs/configuration.md#51346b7059` line 1333: With the lift off a room list still changes the plan when the indoor sensor is unset or unreadable: the room mean becomes the model's room temperature (custom_components/heatpump_optimizer/coordinator.py:1762-1770, rooms.py:95-106).
- `docs/configuration.md#59ac43d001` line 1333: The raise is capped at 1 °C, so with the default 19/21 °C floor and target the plan holds only up to 20 °C, not the target (custom_components/heatpump_optimizer/rooms.py:212,354,422).
- `docs/configuration.md#bffc1258b3` line 1404: The 0-10 bound is multiplied by the currency's money scale (for example 50 for HUF, so 0-500), not fixed at 0-10 in the price currency (custom_components/heatpump_optimizer/config_flow.py:559-566, currency.py:36-41).
- `docs/configuration.md#d40142addf` line 1455: The learner adapts nothing without a throttling valve, and several kinds on any one floor keep every floor at nameplate, not only that floor (custom_components/heatpump_optimizer/emitters.py:427-441,498).
- `docs/configuration.md#c7df663538` line 1463: Only four of the ten derived keys are on Thermal model (expert); the other six are on the Two-zone model page (custom_components/heatpump_optimizer/config_flow.py:721-732,1839-1861).
- `docs/configuration.md#0758c57241` line 1463: Derivation also runs at initial setup and on a Quick setup submit from Configure, not only on a save of this page (custom_components/heatpump_optimizer/config_flow.py:3178-3179,3655-3658, quick_setup.py:315-340).
- `docs/configuration.md#3ad7f5da2d` line 1489: Automatic treats any install with a power switch and no frequency entity as on/off, with or without a set-point, so a switch alone is not treated as modulating (custom_components/heatpump_optimizer/thermal_model.py:1475-1477).
- `docs/configuration.md#ab6dacf0fb` line 1665: A failed or unconfirmed ON is attempted at most twice per boost, then not retried until the boost ends (disinfection.py ON_ATTEMPTS_PER_BOOST = 2, turn_on returns False); only the OFF is re-sent on every update.
- `docs/configuration.md#765f2287a9` line 1767: The ceiling is 10 times money_scale(currency), not 10: in a small-unit currency (e.g. HUF 50x) a rate above 10 per kWh is accepted (grid_fee.py fee_bound).
- `docs/configuration.md#1b33070272` line 1914: With a combi store the hot-water edge leaves the buffer tank, not the heat pump (topology.py layout_edges).
- `docs/configuration.md#f3f4ade5ac` line 2001: The Away switch and the Away Expected Return datetime do not call the set_away service; they call coordinator.async_set_away directly (switch.py:147,151; datetime.py:47), the same writer the service uses.
- `docs/configuration.md#4d81106e62` line 2154: Six checks run within the 15 minutes, not five: besides the listed five there is a 'setup' check (setup_history.async_report) (debugger.py, _async_finish).

### D5-s1-12 (low, D5.M3) docs/dashboard-card.md: 35 further sentences contradict the code

In docs/dashboard-card.md, 35 sentences outside findings 02 to 08 state a behaviour, limit, name or count the code does not have.

- Value: 35 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 12: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every mechanism sentence of the document is true of the code path it describes.

- `docs/dashboard-card.md#cf0573d63d` line 46: That command does not re-take every screenshot on the page: img/model/card-dhw-band-weekly.png is written by docs/img/model/make_card_weekly_figure.mjs.
- `docs/dashboard-card.md#a44c253dc1` line 53: The code tests 'Planning…' before the Comfort/Boost and Fallback pills, so it outranks both; the table lists it after them (statusPill).
- `docs/dashboard-card.md#2e38c75868` line 63: The wait is bounded by the optimization interval plus the 1800 s worker deadline (60 min at the 30-minute default), not one interval.
- `docs/dashboard-card.md#c79211eae7` line 73: The 'Calculating the first plan…' text lasts up to the optimization interval plus the 1800 s worker deadline (60 min by default), not one interval.
- `docs/dashboard-card.md#105dfb5e0a` line 124: Only the two pump series are electricity price over COP; 'Heat price, second source' is the second source's own fuel cost per kWh of heat.
- `docs/dashboard-card.md#1557938637` line 143: There are many more screenshots of the shipped card further down than these two: the plan, plan-why, savings, health, process-card and valve pictures are taken the same way.
- `docs/dashboard-card.md#9c73ea5708` line 158: The optimizer judges comfort against each floor (zone) separately; the solid 'room' line is only the area-weighted mean of the zones, not what it plans against.
- `docs/dashboard-card.md#2ccfd73fcb` line 190: The chip's title lists only the extra traces' names; the sentence explaining the dashes is drawn as a visible note under the chips (legend-note).
- `docs/dashboard-card.md#d7eedd5ac6` line 200: The card labels each row with its own reasons.* strings built from the sensor's items; the sensor's lines are only the fallback.
- `docs/dashboard-card.md#ab2092066f` line 215: The backend publishes a reason code with every ungraded part, and the card then shows that code's sentence (e.g. 'Waiting for the first scored day.'); 'No evidence yet' is only the fallback for an unknown code.
- `docs/dashboard-card.md#7bc04407e3` line 223: The floor line appears only when the minimum-temperature term is the largest of the run's effects; if another term is larger, a run that keeps a floor gets no such line.
- `docs/dashboard-card.md#95be861122` line 237: The savings figures are null only before a plan has been solved; after that the last solve's values stay between runs.
- `docs/dashboard-card.md#f4a9d054c1` line 358: The chrome is not sized in em: its text and spacing are px tokens (--hpo-text-*, --hpo-space-*) multiplied by --hpo-type-scale, which scaleFont writes along with the dialog's font size.
- `docs/dashboard-card.md#5a9b078e7e` line 370: The buttons are also drawn for a plan too short to zoom whenever recorded history extends the pannable range (leftBound < floor), which is the case on any frontend with the history API.
- `docs/dashboard-card.md#86c45ddec4` line 384: Past plans are partly stored: the accuracy store keeps the day's promise (room and cumulative cost of the first plan of the midnight hour), which the Savings page draws.
- `docs/dashboard-card.md#5f07301204` line 392: Each 12-hour window costs two history requests, a lean numeric one and a separate one with attributes for the action sensor.
- `docs/dashboard-card.md#af69e86acd` line 455: The lane's spoken label is 'Heating lane. Press Enter to add or edit a slot.', not '... Press Enter to add a slot'.
- `docs/dashboard-card.md#969f5a5166` line 482: The wood cost is added to the schedule estimate (the 'extra' term wood_sek), so a wood slot sent with a comfort change does change this figure.
- `docs/dashboard-card.md#ba61d7384e` line 517: The selector offers more than those three: the seven single weekdays (Monday to Sunday) as well.
- `docs/dashboard-card.md#c0e65e909a` line 542: A third button, Reset, also acts on the draft (it discards it), and Save is shown only to administrators.
- `docs/dashboard-card.md#e63f0ffee3` line 644: The card's heading is "More advice" (heatpump-optimizer-card.js:384), not "More advice, once turned on"; the tile gating itself is as described.
- `docs/dashboard-card.md#0ad03aac59` line 673: The heading is "More advice" (heatpump-optimizer-card.js:384), not "More advice, once turned on"; the four offers are as listed.
- `docs/dashboard-card.md#ff29ff1a06` line 709: The Debug collection row is read from the debug_collect service response, not a sensor (heatpump-optimizer-card.js:15813), and the card computes ages and percentages itself (e.g. healthVersusSettings).
- `docs/dashboard-card.md#ebfdb322df` line 712: The card does read sensor reason codes: the savings sensor's waiting_for and the score sensor's reasons (heatpump-optimizer-card.js:15525-15540); only some rows are keyed by sensor.
- `docs/dashboard-card.md#5bac29daa3` line 720: The list omits three states the row can show: "Unknown unit", "No flow while running" and "Not set up" (heatpump-optimizer-card.js:154-156; inputs.py:1250,1452,1465).
- `docs/dashboard-card.md#6cf33f63e9` line 733: The Lower floor row is also shown before it is learned, while the learner publishes a phase, with that progress text (heatpump-optimizer-card.js:15730-15735).
- `docs/dashboard-card.md#4ecc10c2ef` line 761: A zone's disc follows its configured emitter (slab for floor heating, radiator, fan, several), so an upper floor can show the slab and a lower floor a radiator (heatpump-optimizer-card.js:7138,9106).
- `docs/dashboard-card.md#21e998fbdc` line 796: Empty slots are not drawn: they are folded behind an "N optional inputs not set" line and their rows appear only when the box is opened (heatpump-optimizer-card.js:8575-8592,9045).
- `docs/dashboard-card.md#76529a072f` line 816: An unanswered heat pump inlet is drawn typical but adds no legend words once "how the tanks are joined" is answered: the legend reads only coupling.typical and parts (heatpump-optimizer-card.js:20749,20809).
- `docs/dashboard-card.md#6c3541a826` line 816: The plumbing controls are drawn above the drawing, not under it, and the exchanger control appears on any layout with a separate hot-water tank (heatpump-optimizer-card.js:23381, process_plant.py:191).
- `docs/dashboard-card.md#1efc2ae107` line 819: An external-station combi tank part is published with volume_l = dhw_tank_volume (200 L by default), so the card prints litres on it (process_plant.py:229, heatpump-optimizer-card.js:20511).
- `docs/dashboard-card.md#d6f43d6574` line 826: The status "cooling", the running Cooling box and "Cooling output" need the pump running and not on hot water; with the mode reading cooling and the pump idle it says "idle" (heatpump-optimizer-card.js:19632,20245-20257).
- `docs/dashboard-card.md#28ca37a0db` line 932: Not everything clickable is a real button: the setup rows and Configure chips are SVG rects with role="button", as are schedule slots (heatpump-optimizer-card.js:8927,9003,17321).
- `docs/dashboard-card.md#80e903bf42` line 1088: Moving a temperature slider runs simulate_plan on Home Assistant after a 400 ms debounce with no button, and there is a Reset button too; so not only the Simulate, Save and Apply buttons reach it (heatpump-optimizer-card.js:18500,18746).
- `docs/dashboard-card.md#bd8d931fbd` line 1167: Chips without data are not disabled: they are italic with a dashed border and dimmed dot, remain buttons and still toggle and persist (heatpump-optimizer-card.js:9645-9655,13923).

### D5-s1-13 (low, D5.M3) docs/heat-curve.md: 1 further sentences contradict the code

In docs/heat-curve.md, 1 sentences outside findings 02 to 08 state a behaviour, limit, name or count the code does not have.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 13: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every mechanism sentence of the document is true of the code path it describes.

- `docs/heat-curve.md#f44ec26712` line 284: A failed write back stays armed and is retried every cycle while the mode is Off (and on a stale plan or cooling), not only at the next off or unload (coordinator.py:2553, off_restore.py async_cycle).

### D5-s1-14 (low, D5.M3) docs/how-it-works.md: 20 further sentences contradict the code

In docs/how-it-works.md, 20 sentences outside findings 02 to 08 state a behaviour, limit, name or count the code does not have.

- Value: 20 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 14: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every mechanism sentence of the document is true of the code path it describes.

- `docs/how-it-works.md#29af460989` line 109: On two floors the two continuation starts are not added to the six: _with_continuation moves the six and keeps only the lowest two (optimizer.py:1575-1589, 5358), and the hot-water path runs no continuation without zone groups (optimizer.py:271).
- `docs/how-it-works.md#abee764443` line 229: The DHW tank is derated on every plant, but the buffer is derated only behind a throttling valve (cop_flow_carnot), and their charging offsets differ (10 K against 5 K with a supply probe), so the two do not cost the same per kWh at the same water temperature (thermal_model.py:2975-2984, flow_lift.py:159-168).
- `docs/how-it-works.md#20db0b7abb` line 356: There is no ThermalModel._zone_loss; the weather factor is zone_groups.zone_loss, where the lower floor has exposure_factor 0.5 on wind and rain (zone_groups.py:405, 495-510).
- `docs/how-it-works.md#f5bc6cf018` line 404: Without a sensor the lower zone is reset to the room reading on every cycle (coordinator.py:4286), so it is re-seeded each interval and does not accumulate drift over a long cold spell.
- `docs/how-it-works.md#846231e346` line 507: Outside the frames the planner still holds a floor, the DHW idle minimum temperature (default 20 °C) (dhw_planner.py:820-844, const.py:1767).
- `docs/how-it-works.md#18f3321713` line 530: Silent rows cap the compressor only where a control can hold them (capacity-limited slot is a switch, or the GCHV night-mode numbers with one daily window); otherwise the plan is not capped and a not-enforced marker and repair are raised (quiet_windows.py:291-308).
- `docs/how-it-works.md#9784a1b232` line 573: After the six listed passes a further one, ship_charges, commits charge runs and holds them to the hour in every solve, so the pipeline has more than six (dhw_planner.py:1150, dhw_charges.py:552-562).
- `docs/how-it-works.md#e374462cc8` line 575: The cheapest-first passes restrict candidate steps to the last max_lead_steps (the tank hold time) before a shortfall, and reach earlier only if none of those is usable (dhw_planner.py:1003-1047, 2011).
- `docs/how-it-works.md#bea195fb0a` line 693: The next attempt waits a day only with a tank sensor and no stall; with no probe, a stalled tank, or a configured pump outlet or combi store limit below the target, it waits the whole interval (legionella.py:843-847, running_cycle.py judge).
- `docs/how-it-works.md#e77f9d2b97` line 740: Draw statistics are reservoirs keyed by the demand window's spec string only; a window that applies on both weekdays and weekends shares one, with no weekday/weekend split (dhw_draws.py, dhw_learning.py:767-771).
- `docs/how-it-works.md#65af954395` line 884: The free level is the k-th highest recorded peak (lowest of the top peaks_averaged, default 3), not the month's highest, so an 8 kW hour beside a 9 kW peak still raises the bill once lower peaks fill the top three (tariff.py:394-414).
- `docs/how-it-works.md#e4c88ff7e8` line 912: The guard engages once the projection exceeds the billed threshold or fuse minus the peak guard margin (default 0.5 kW), before the threshold itself is crossed (power_guard.py:187, const.py:609).
- `docs/how-it-works.md#cd14d6585c` line 926: The fuse advisor re-asks every 7 days (and at each new month), not monthly (fuse_advisor.py:19,90).
- `docs/how-it-works.md#87810985fd` line 947: With a compressor frequency sensor configured the starts are counted from that sensor; the power meter is only the fallback (running_signal.py:81-96).
- `docs/how-it-works.md#d6d24eae22` line 1107: There is no datetime-helper option: the return time comes from the integration's own set_away/return-time override or the calendar event end (resolve is passed return_raw=None; away_return_entity is migrated away) (coordinator.py:6896, away.py:611).
- `docs/how-it-works.md#798e62a91d` line 1200: An unreadable (unavailable, stale, missing) mode entity is not "no evidence": the last good capability is kept for up to 180 minutes (pump_signals.py docstring; const.py:1957).
- `docs/how-it-works.md#683233583e` line 1529: The draw quantiles are kept per demand-window label, with no weekday/weekend split (the split is in the hourly profile); only the count ramp applies to them (dhw_draws.py:58-125).
- `docs/how-it-works.md#225d79e35b` line 1534: The option lowers the coldest indoor temperature the plan accepts (the comfort floor) by 1 K, never below 15, not the heating target (coordinator.py:4032-4039, strings.json open_window_relax_enabled).
- `docs/how-it-works.md#f83a1b5d21` line 1583: The snapshot bias alarm does not use the CUSUM: it counts consecutive out-of-band days; only the ventilation and COP-health detectors use Cusum (snapshots.py:100-140, thermal_learning.py:415-417).
- `docs/how-it-works.md#23e8c838da` line 1664: The test asserts only the final learned scale is at most true error + 0.15; intermediate values are not bounded (tests/rolling.py:501).

### D5-s1-15 (low, D5.M3) docs/setup.md: 3 further sentences contradict the code

In docs/setup.md, 3 sentences outside findings 02 to 08 state a behaviour, limit, name or count the code does not have.

- Value: 3 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 15: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every mechanism sentence of the document is true of the code path it describes.

- `docs/setup.md#be1fc284e9` line 3: Only eight pictures exist; the price page, scenario step, building, heat pump, hot water and weather sensitivity screens have none.
- `docs/setup.md#b493ee1ef5` line 39: The runtime proceeds without a forecast, planning on current conditions (coordinator.py:4801-4805); it is only the setup form that requires a weather entity.
- `docs/setup.md#0a95e4f4f2` line 321: The temperature page has eight fields, including the allowed drop below the minimum at night (config_flow.py async_step_temperature).

### D5-s1-16 (low, D5.M4) .claude/hooks/pre-bash.sh: 3 comment units contradict the code (C1)

In .claude/hooks/pre-bash.sh, 3 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 3 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 16: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `.claude/hooks/pre-bash.sh#f3e6899510` line 2: The hook also has a second arm that refuses git checkout/switch/reset/pull/merge/rebase/stash/clean/restore in the orchestrator checkout, not only kills by name (.claude/hooks/pre-bash.sh:186-235, 259-261).
- `.claude/hooks/pre-bash.sh#962a6ac49d` line 186: Carrying a subshell cd past its close can also refuse less: from the orchestrator checkout "(cd /elsewhere && ls); git pull" is allowed (.claude/hooks/pre-bash.sh:213-219; reproduced, exit 0).
- `.claude/hooks/pre-bash.sh#f6dbb2d7dd` line 440: Not every case above drives decide: the drive() rows run the whole script with the payload on stdin and check exit status and stderr (.claude/hooks/pre-bash.sh:346-358).

### D5-s1-17 (low, D5.M4) .claude/hooks/pre-edit.sh: 2 comment units contradict the code (C1)

In .claude/hooks/pre-edit.sh, 2 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 2 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 17: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `.claude/hooks/pre-edit.sh#f061164a8c` line 2: The hook refuses every edit to manifest.json off main, not only a change of its version (.claude/hooks/pre-edit.sh:67-72, STAMPED path test only).
- `.claude/hooks/pre-edit.sh#f6390d7ea4` line 171: Five end-to-end cases follow (four generated-file refusals and one allow), then more, not two (.claude/hooks/pre-edit.sh:186-227).

### D5-s1-18 (low, D5.M4) .claude/hooks/session-start.sh: 2 comment units contradict the code (C1)

In .claude/hooks/session-start.sh, 2 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 2 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 18: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `.claude/hooks/session-start.sh#4c9e50e420` line 2: It installs three things, not one (claim driver, ledger driver, pre-push guard: .claude/hooks/session-start.sh:102, 110, 132), and the behind-main distance lines are printed fourth and fifth, not fifth and sixth (session-start.sh:124-130).
- `.claude/hooks/session-start.sh#534d9d2294` line 106: The driver covers more than three JSON ledgers: also bugclasses.json, case_closures.json, the D6 claims.json and claims.md, and tests/closures_recorded/ (tools/merge/ledger_merge.py:98-116).

### D5-s1-19 (low, D5.M4) .claude/hooks/stop-selfcheck.sh: 3 comment units contradict the code (C1)

In .claude/hooks/stop-selfcheck.sh, 3 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 3 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 19: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `.claude/hooks/stop-selfcheck.sh#84b2307e32` line 2: The second pass exits 0 silently: it says nothing (stop-selfcheck.sh:251 `[ ... = yes ] && exit 0`); the linter also runs for worktree, staged and untracked changes, not only the three-dot diff (277-278).
- `.claude/hooks/stop-selfcheck.sh#38992f8a37` line 89: The helper cases above now number 20 (15 touches_policy, 1 corpus coverage, 4 active), not 13.
- `.claude/hooks/stop-selfcheck.sh#cfb27f6552` line 163: With the red stub the arm cases would still exit 0: the branch diff and worktree then hold only custom_components/heatpump_optimizer/optimizer.py, which POLICY_PREFIXES does not match, so the linter is never run (stop-selfcheck.sh:28, 279).

### D5-s1-20 (low, D5.M4) custom_components/heatpump_optimizer/off_restore.py: 4 comment units contradict the code (C1)

In custom_components/heatpump_optimizer/off_restore.py, 4 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 4 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 20: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `custom_components/heatpump_optimizer/off_restore.py#7e76b0fabb` line 306: async_disarm is also called when a signed-in person turned the switch off, i.e. the entity is not at its neutral (on): _watch_hold (off_restore.py:648-650) and _disarm_unwatched (off_restore.py:669-670).
- `custom_components/heatpump_optimizer/off_restore.py#0e8e76d00e` line 577: async_restore is also called by async_let_go on stop/remove (off_restore.py:829), by async_setup and async_expire (off_restore.py:754, 783) and by number_restore.async_release_on_off (number_restore.py:80), not only on mode off, async_unload_entry and async_cycle.
- `custom_components/heatpump_optimizer/off_restore.py#bdc87f97d1` line 245: An armed value can also be a bare float: _armed_of loads a stored number as finite_float(stored) (off_restore.py:330-331).
- `custom_components/heatpump_optimizer/off_restore.py#c4911690f1` line 822: The unload keeps the switch listeners while a stop switch is still armed (_unwatch with owed=True, off_restore.py:685, 775), so there can be a listener since the unload at removal.

### D5-s1-21 (low, D5.M4) custom_components/heatpump_optimizer/open_meteo.py: 1 comment units contradict the code (C1)

In custom_components/heatpump_optimizer/open_meteo.py, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 21: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `custom_components/heatpump_optimizer/open_meteo.py#f0ae54869f` line 86: open_meteo.py also imports .drift and .replay_doc (open_meteo.py:59-60), and tests/open_meteo.py loads const, drift, replay_doc and open_meteo (tests/open_meteo.py:88).

### D5-s1-22 (low, D5.M4) custom_components/heatpump_optimizer/optimizer.py: 15 comment units contradict the code (C1)

In custom_components/heatpump_optimizer/optimizer.py, 15 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 15 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 22: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `custom_components/heatpump_optimizer/optimizer.py#ad55911d1c` line 3444: The buffer and wood stores (buffer_temps, wood_temps, source_kw) have no default, while defaulted fields include ranked_dhw_breach_cost and stamped, which are not loads or stores (optimizer.py:3448-3468).
- `custom_components/heatpump_optimizer/optimizer.py#6beb17c71c` line 4285: The scalars never enter the initial guess (price weights times _anticipatory_weights, optimizer.py:5332, 5481); they bias the published ECL110 displace schedule (optimizer.py:6035-6043, fed at 3972) and are published in predictive_info (4665).
- `custom_components/heatpump_optimizer/optimizer.py#791354c108` line 5461: No solve has the joint vector [P_space, P_dhw]: hot water is built by DhwPlanner (_dhw_build, optimizer.py:5474) and the descent's variables are the n space powers only, bounded by the headroom DHW leaves (optimizer.py:645-655).
- `custom_components/heatpump_optimizer/optimizer.py#ca248410d2` line 6016: The low end is the config's min_temp (optimizer.py:6019), not the floor in force at that time: night steps have floor min_temp - night_min_offset (default 0.5 K) and holidays may lower it further (get_temp_bounds).
- `custom_components/heatpump_optimizer/optimizer.py#b5fbab0c6c` line 1075: There is no _wood_share_vec; the function is valve_store.wood_share (valve_store.py:728).
- `custom_components/heatpump_optimizer/optimizer.py#e82690a601` line 2454: baseline_cost is not a constant-temperature strategy: it is a thermostat following the per-step comfort schedule, day and night targets (optimizer.py:3483 passes h.comfort_targets to _compute_baseline_power).
- `custom_components/heatpump_optimizer/optimizer.py#1ca5da2300` line 2511: store_flux is declared (optimizer.py:2512) and never assigned or read anywhere, so it is None on a combi store too.
- `custom_components/heatpump_optimizer/optimizer.py#81bf6cb52f` line 2676: There is no 30-second Home Assistant update: the coordinator's update interval is in minutes (coordinator.py:2748, DEFAULT_OPTIMIZATION_INTERVAL 30 minutes, const.py:1837) and the worker's deadline is 1800 s (work.py:50).
- `custom_components/heatpump_optimizer/optimizer.py#91246195ea` line 2942: The savings baseline does not simulate with external_heat_kw: _compute_baseline_power calls simulate_step without it (optimizer.py:5900-5904), so the reference thermostat gets none of the free heat (owner ruling: the reference has no wood).
- `custom_components/heatpump_optimizer/optimizer.py#f9adef5311` line 3853: Per store both twins do one multiply and one subtraction, coef * max(0, cap - end) (optimizer.py:3857, 3890); the mass*survival multiply is folded once in _terminal_row_cost, not done elementwise.
- `custom_components/heatpump_optimizer/optimizer.py#af5618625e` line 4342: pre_heat_urgency reads no electricity price: it is computed from the wind and rain factors and the solar reduction only (optimizer.py:4345-4349).
- `custom_components/heatpump_optimizer/optimizer.py#6ac9be6a03` line 748: Says an engaged solve always prices a start (start_price). _engaged (optimizer.py:215) is start_price>0 OR clamp_planned_levels, so a clamped install is engaged with start_price 0 and prices no start.
- `custom_components/heatpump_optimizer/optimizer.py#cd5ffaba8d` line 1032: _level_held_state also overwrites wood_tank_temperature with _NO_WOOD_TANK_C when two_tank_modelled, so not every other field stays as measured (optimizer.py:1079-1082).
- `custom_components/heatpump_optimizer/optimizer.py#168fe97d51` line 1354: _lbfgsb_run is also called by the _resolved_runs re-solves (optimizer.py:696) and _served_space (optimizer.py:778); the one run that moves a start is _with_continuation (optimizer.py:1584).
- `custom_components/heatpump_optimizer/optimizer.py#36382b3637` line 1642: Docstring says runs are in lockstep. Code runs starts through run_sequentially (no side-by-side batching) whenever len(bounds)>=64 (optimizer.py:1666, shared_memos at 1657); only run_in_order (lockstep.py:261) runs side by side, for smaller bounds.

### D5-s1-23 (low, D5.M4) custom_components/heatpump_optimizer/whatif.py: 1 comment units contradict the code (C1)

In custom_components/heatpump_optimizer/whatif.py, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 23: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `custom_components/heatpump_optimizer/whatif.py#d9fa39ae20` line 76: The key is also present with no pair at all: for a schedule ask price_tiles.schedule_figure returns monthly_steady_cost_delta while the pair is skipped (price_tiles.py:279, coordinator.py:8083-8085).

### D5-s1-24 (low, D5.M4) custom_components/heatpump_optimizer/work.py: 1 comment units contradict the code (C1)

In custom_components/heatpump_optimizer/work.py, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 24: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `custom_components/heatpump_optimizer/work.py#27b4a2015b` line 237: house_cools_too_fast and tank_empties_in_a_step, reasons about what the house is, are checked after the day's price reasons flat_prices and negative_prices (work.py:255-259), not in the stated house, user, day order.

### D5-s1-25 (low, D5.M4) custom_components/heatpump_optimizer/zone_answers.py: 1 comment units contradict the code (C1)

In custom_components/heatpump_optimizer/zone_answers.py, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 25: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `custom_components/heatpump_optimizer/zone_answers.py#815e322033` line 1: build_groups stores more than the answers: it replaces onto the stored group, so actuation_slot, sensor_entity and exposure_factor are kept as stored and are not the house's (zone_answers.py:150-166).

### D5-s1-26 (low, D5.M4) custom_components/heatpump_optimizer/zone_groups.py: 1 comment units contradict the code (C1)

In custom_components/heatpump_optimizer/zone_groups.py, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 26: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `custom_components/heatpump_optimizer/zone_groups.py#ff943ebb73` line 380: The upper floor's slab mass and transfer are not parameters: floor_slabs derives them from area and fit and clamps them with max(..., THERMAL_MASS_FLOOR) and max(..., 1e-6) (emitters.py:278-281), and legacy_zone_groups copies them (zone_groups.py:394).

### D5-s1-27 (low, D5.M4) custom_components/heatpump_optimizer/zone_learning.py: 3 comment units contradict the code (C1)

In custom_components/heatpump_optimizer/zone_learning.py, 3 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 3 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 27: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `custom_components/heatpump_optimizer/zone_learning.py#8e8f8d98b6` line 1: The freeze question, replay, apply and save are done by ThermalLearning in thermal_learning.py (_async_learn_splits), not by the coordinator.
- `custom_components/heatpump_optimizer/zone_learning.py#668323c7e6` line 185: The owner passed is the ThermalLearning instance (watch_of(self, params) in thermal_learning.py), not a coordinator.
- `custom_components/heatpump_optimizer/zone_learning.py#656739a2a9` line 421: The quarter rule is applied only when params.emitter_output (learned emitter outputs) is non-empty; without it quarter_zones returns every zone and the ratio learns whatever the emitter gave.

### D5-s1-28 (low, D5.M4) custom_components/heatpump_optimizer/zone_physics.py: 1 comment units contradict the code (C1)

In custom_components/heatpump_optimizer/zone_physics.py, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 28: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `custom_components/heatpump_optimizer/zone_physics.py#089cb8f9ca` line 44: With default parameters and a throttling valve the 35 L tank makes the worst rate about 28.7/h (ua/c_buf, custom_components/heatpump_optimizer/zone_physics.py:147), ratio 7.2 at 15 min, so nzone_substeps gives 8 sub-steps: far from 0.05 and not only extreme configurations.

### D5-s1-29 (low, D5.M4) custom_components/heatpump_optimizer/zone_solver.py: 1 comment units contradict the code (C1)

In custom_components/heatpump_optimizer/zone_solver.py, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 29: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `custom_components/heatpump_optimizer/zone_solver.py#e979087861` line 524: A house without groups is judged by the last table row (the lower floor, or the only room) whatever its emitter (zone_solver.py judged = range(len(zones) - 1, len(zones))); with radiators there that zone is not slab-fed.

### D5-s1-30 (low, D5.M4) docs/img/card/make_card_figures.mjs: 1 comment units contradict the code (C1)

In docs/img/card/make_card_figures.mjs, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 30: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `docs/img/card/make_card_figures.mjs#18e5cdfade` line 58: An instant slightly before the first sample still has data inside [now, now+hours], so defaultWindow takes no fallback and the marker is drawn; and the real clock is later than the payload's 2026-01-15 start, not earlier (card.js defaultWindow; tests/plan_view.py:16).

### D5-s1-31 (low, D5.M4) tests/arch_score.py: 2 comment units contradict the code (C1)

In tests/arch_score.py, 2 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 2 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 31: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tests/arch_score.py#16655fbe6d` line 2: The score check's docstring is wrong on two points: main() runs every spelling and generated-corpus check even with --stored (tests/arch_score.py main, only calibrate.collect takes `stored`), and 'no red-team attempt reads IMPROVES' holds only for GAME cases; KNOWN-OPEN red-team attempts are required to read IMPROVES.
- `tests/arch_score.py#fd6375e3a9` line 180: Plants do not all go into the scheduled cycle: hub_spellings places them in the cycle, an event callback, a package callback or a wrapped callback according to `where` (tests/arch_score.py hub_spellings anchors).

### D5-s1-32 (low, D5.M4) tests/arch_score_head.py: 2 comment units contradict the code (C1)

In tests/arch_score_head.py, 2 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 2 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 32: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tests/arch_score_head.py#66f8b06a58` line 105: The control plants seven parameters on hold_demand_kw, not one (tests/arch_score_head.py:92-93, 118).
- `tests/arch_score_head.py#34bbea8e29` line 37: hub_solve_writes.roots is the cycle, the solves, the what-if and also every event callback (tools/audit/archscore/metrics/hub_solve_writes.py:199-202), not only the cycle and the what-if.

### D5-s1-33 (low, D5.M4) tests/assistant.py: 3 comment units contradict the code (C1)

In tests/assistant.py, 3 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 3 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 33: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tests/assistant.py#11df6bf3be` line 359: The catalog checked is built from the local all_on config (tests/assistant.py:360-381), not the coord_all_features golden scenario.
- `tests/assistant.py#4f1400395e` line 572: The block under it rejects NaN only inside a JSON string (tests/assistant.py:573-574) and then tests the 12-item cap; no direct non-finite value is passed there.
- `tests/assistant.py#2516b094ab` line 831: The block only asserts atomic refusal (tests/assistant.py:832-850); it makes no multi-page hand-edit equality comparison.

### D5-s1-34 (low, D5.M4) tests/env_drift.py: 17 comment units contradict the code (C1)

In tests/env_drift.py, 17 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 17 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 34: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tests/env_drift.py#496c995876` line 1: A claim file byte-identical to the fork point's passes even though it claims the baseline's list (tests/env_drift.py claims_hygiene_verdict, `carried`), and a record PR may keep non-empty lists unchanged rather than leave them empty (record_pr_claims_error).
- `tests/env_drift.py#a766b3067f` line 1451: _may_drift returns the 4183/4952 code-declared names and any file entry, not only SENSITIVE ones, and MAY_DRIFT_ALLOWED includes the 4183 and 4952 sets besides SENSITIVE, 1208 and 1207 (tests/env_drift.py:250-253, _may_drift).
- `tests/env_drift.py#9433bb9eb7` line 1519: MAY_DRIFT_ALLOWED also admits the RUNNER_CONDITIONAL_4183 and RUNNER_CONDITIONAL_4952 names, which the docstring's enumeration omits (tests/env_drift.py:250-253).
- `tests/env_drift.py#623847eb2a` line 1612: run.sh does not skip this script entirely when the ref is unreachable: it always runs --claims-only (tests/run.sh:599), which calls claim_version_error.
- `tests/env_drift.py#fb0166011c` line 1875: Comment lines are not inert: _may_drift reads may-drift comment lines as exemptions, and merge_marker_decision exists because the union may not decide them.
- `tests/env_drift.py#c6ef12950c` line 2542: A three-dot touching neither integration Python nor the card can still move claimed fixtures and is exempt from the unchanged-files rule if it touches CAPTURE_SOURCES (tests/golden.py, profiles.py, harness.py).
- `tests/env_drift.py#9f52c0cd83` line 2585: dev/programme/HANDOVER.md has no 'trap 11' (nor a numbered trap list); the reference does not resolve.
- `tests/env_drift.py#b4df48c465` line 2651: inherited_claims_error does not refuse a byte-identical inherited list (claims_hygiene_verdict skips `carried` files); such lines are kept from the stale arm by excusing_claims instead.
- `tests/env_drift.py#b0f2018763` line 215: A claim naming confidence_margins is not refused: _may_drift pops the code-declared entry for a claimed name, so may_drift_error sees no overlap (tests/env_drift.py _may_drift).
- `tests/env_drift.py#533d206c89` line 262: The may-drift marker declares any MAY_DRIFT_ALLOWED fixture, including runner-conditional ones that are not in SENSITIVE (tests/env_drift.py:250-253).
- `tests/env_drift.py#3112b88f24` line 284: The may-drift category is not 'those five fixtures': MAY_DRIFT_ALLOWED adds the 1208, 1207, 4183 and 4952 names (tests/env_drift.py:250-253).
- `tests/env_drift.py#6287023c58` line 368: The interpreter's switches (and TZ/LANG) are matched by exact name in CACHE_ENV_NAMES, not by prefix, so a new PYTHON* switch is not covered without an edit (tests/env_drift.py:372-382).
- `tests/env_drift.py#45b6b162c5` line 816: The worker has two callers, not one: check_fixtures (tests/env_drift.py:1323) and main (tests/env_drift.py:3172), both using mkdtemp.
- `tests/env_drift.py#509c3bc052` line 872: The merge driver keys a shape claim on its whole line body, so two sides rewriting one shape line into different shapes make two new keys that are both kept, not refused (tests/env_drift.py _claim_blocks/_decide_per_key).
- `tests/env_drift.py#bc2f9c7644` line 2640: The decision priced two instances (the two it names; tests/issue996_count.py:3-5); the constant is 3, the count at which the decision reopens (tests/env_drift.py:2644).
- `tests/env_drift.py#0ea45619f5` line 2957: The nightly's level 3 report runs `env_drift.py --all` with DRIFT_VALUE_REPORT=1 (.github/workflows/nightly.yml:687-692), not --fixtures.
- `tests/env_drift.py#067849ac0c` line 3129: The inherited-claims checks read the baseline's claim files with git show (_claimed_at/_show_at, tests/env_drift.py:2755-2756, 2810); the worktree is only used for the baseline capture and its VERSION (tests/env_drift.py:3154-3171).

### D5-s1-35 (low, D5.M4) tests/features_plan.py: 21 comment units contradict the code (C1)

In tests/features_plan.py, 21 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 21 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 35: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tests/features_plan.py#d504d12190` line 5326: The test covers seven variants (min_above_target, max_below_target, night_above_day, day_window_empty, day_outside_band, night_outside_band, night_below_limit; tests/features_plan.py assertion set), and comfort_band.py emits those seven.
- `tests/features_plan.py#fb37489b5e` line 6061: _start_gap_cost is not source-free: it takes source_price and values the start side with it, and _settle_horizon passes end_price there (optimizer.py:5913-5926, 5953); the test only calls it without source_price.
- `tests/features_plan.py#46ff7664ac` line 6087: Item 3 is contradicted: with a source price the balanced stored_gap == 0 case does change, because the house share alone is re-priced under the cap (optimizer.py:5779-5782), and the test asserts posc differs by hc - h0 and negc != neg0.
- `tests/features_plan.py#7ed871a3e8` line 6821: The two emitter fields are not read only by emitter evidence: told_entries (emitters.py:154-158) reads them and floor_slabs (emitters.py:~572) uses it to decide which floor has a slab.
- `tests/features_plan.py#7602a46131` line 7065: The only production caller passing dead_band=0.0 is DhwPlanner._dhw_shortfall (dhw_planner.py:1466); there is no combi caller.
- `tests/features_plan.py#447eed6897` line 7379: No _hot_water_score exists; _co_optimize ranks with _hot_water_better (optimizer.py:4082), which prices the shortfall through _walked_breach (optimizer.py:1771).
- `tests/features_plan.py#bbc31f3f55` line 7496: No P1 spies sit above this comment: they are defined in tests/plants.py and imported directly below it (features_plan.py:7501).
- `tests/features_plan.py#5c0598b866` line 7653: The all-off arm stands at the lower bounds (zero, or a pin's floor), not at its initial guess, which only sets its scope (optimizer.py:4889, 1976-1980).
- `tests/features_plan.py#b3cd8eb71d` line 7883: The arm ships the ninth round's build (range(6 + 3) at optimizer.py:1826; the check asserts 9 flips), not the third's.
- `tests/features_plan.py#58c05d3d6d` line 7951: _self_priced_descent calls objective(*plan[:2], avail) with no None argument (optimizer.py:1865-1866).
- `tests/features_plan.py#1c89a72aff` line 8592: Tomorrow's half of the plan peaks at 5.0 kW, not 6 kW (features_plan.py:8593); today's billed peak is the 6 kW one.
- `tests/features_plan.py#f4261dbdbd` line 8915: The store is counted as both: the check requires the stored gap to equal buffer mass plus DHW capacity (two disjoint tanks), and _stored_thermal_energy adds both (optimizer.py:5985-5988).
- `tests/features_plan.py#5952266abd` line 10712: Not every number has more decimals than its row: setpoint 20.5 and price 1.0 are published exactly as given (features_plan.py:10719, 10745).
- `tests/features_plan.py#f28abf30db` line 268: The table under this heading (tests/features_plan.py:269-275) tests no temperature: it checks early_cutoff._plant_exempt, whether a defrost flag or a cold tank exempts the pump from the early cut-off.
- `tests/features_plan.py#b7a01ce548` line 1115: No function named under() exists; the tolerance comparison the text describes is duty_legs.short_of (duty_legs.py:92), which the check below the comment calls.
- `tests/features_plan.py#ab42cedac3` line 1853: tests/features.py does not set these price bands on _CT_PRICES; it only imports the array and uses it unchanged, and the matching [:20]=0.8 / [64:80]=4.0 bands are on _CR_PRICES in tests/features_model.py:16147-16148.
- `tests/features_plan.py#cc2c48b3ac` line 1: The file's fixtures are imported from harness, plants and profiles (tests/features_plan.py:41-43, 71), and it holds many spans the list omits (Batch C/D, R11-SEAM-*, a long run of R12 sections, e.g. :8775).
- `tests/features_plan.py#5ae5ff4a5d` line 292: The fourth element is `_peak_excess(...) is None`, True when the scalar has NO excess (tests/features_plan.py:295).
- `tests/features_plan.py#6b39fc12e9` line 7155: Each call records the walk and hot_water_breach_cost (summed gaps times shortfall_price, money), not the worst shortfall in K, and the third return is the result, not a tank trajectory (tests/features_plan.py:7172-7185, dhw_planner.py:173-177).
- `tests/features_plan.py#a5bb09a409` line 9629: It returns only the held-start solve count and the answer without solve_time_ms; the pump's maximum is used to build the ask and not returned (tests/features_plan.py:9628-9655).
- `tests/features_plan.py#4f62b792f2` line 13467: The check below never calls coordinator._weather_series: it calls plan_step.hold_current_hour directly and solves with HeatPumpOptimizer (tests/features_plan.py:13477-13495), while the live path is coordinator.py:4877.

### D5-s1-36 (low, D5.M4) tests/features_surface.py: 22 comment units contradict the code (C1)

In tests/features_surface.py, 22 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 22 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 36: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tests/features_surface.py#69e6e6ff1a` line 5196: The stated matrix runs each key alone and beside a physics field for absent installs, but the combi-store install only beside house_thermal_mass (the final _AS_PRESENT loop, tests/features_surface.py:5340ff; the routing rows use only the tank entry), so combi store x key alone is never run.
- `tests/features_surface.py#13ae5a4b7f` line 5362: update_failed and tibber_fetch_failed keep an {error} slot and _raise_update_failed fills it from the exception (error=str(err), coordinator.py:8189).
- `tests/features_surface.py#0def630ecd` line 5846: The service also reaches manual_plan_invalid_expires_at (unparseable expires_at, services.py ~1333), which the loop never drives.
- `tests/features_surface.py#239d333a09` line 6428: Emitter answers do change the catalog: describe_setup draws every catalog entry's edges with kinds=_floors_kinds(p), so valve_upper_direct_slab and slab_shunt edges move with the answers (topology.py ~1085-1125), which the test itself excludes.
- `tests/features_surface.py#96557571ba` line 6603: describe_setup does read the external-heat flag (its plant, process_plant.py:252, gives room_heat_source), and three axes add text, not two: the room-source rows add slots as well.
- `tests/features_surface.py#99e2a195f4` line 6897: _propagated_slab never returns None; it returns a dict, empty when there is no plan or replay (thermal_learning.py:1494-1506, emitters.py:309-316).
- `tests/features_surface.py#5dd33bd04e` line 7374: Firing lasts burn_h=1.5 h (07:00-08:30), so 09:00 is 2 h after ignition, not after 2 h of firing.
- `tests/features_surface.py#f2d2918db9` line 8581: Line 649 of scenario_savings.py is not the skip; the already-backfilled skip is at scenario_savings.py:690-691.
- `tests/features_surface.py#7437559d5c` line 14557: Only the space run covers steps 1 and 2 (range(1, 3)); the hot-water run is range(1, 2), step 1 only, and step 2's dhw reason is idle (tests/features_surface.py, _why_res).
- `tests/features_surface.py#970cbc2907` line 71: The banner heads the 'Batch C: what one interval settles, teaches and heats' section (line 74); the pump fault record section is at line 1903.
- `tests/features_surface.py#c8d3532c5e` line 2395: No W1067-G7b-1 table exists above in this file; those device-route roles are pinned in tests/features.py (the '#1067 W1067-G7b-1' section).
- `tests/features_surface.py#825c60bcf4` line 3304: Several checks in the span have no null control, e.g. 'an ON passes and ends a hold' and 'a held write (None) passes unchanged' have no option-off or warm-side twin, nor do the strings/translation or floor checks.
- `tests/features_surface.py#3b7dfd91c5` line 3637: Replay minutes count from _SA_T0 = 06:00 UTC, so the sensor is stale at 14:00-16:00 (m 480-600), not 08:00-10:00, and the -6 °C low (m 720) falls at 18:00, not noon.
- `tests/features_surface.py#85df8a29bd` line 3833: Ten actions are admin-gated, not eight: _ad_admin holds ten, and the check asserts gated == set(_ad_admin) ('the eight write actions and two assistant actions').
- `tests/features_surface.py#a9a7d9a449` line 3893: There is no file _ad_const.py; _ad_const is the local alias for const.py (from heatpump_optimizer import const as _ad_const).
- `tests/features_surface.py#314523de0d` line 4651: The coordinator loop runs 97 quarter-hour steps (for _i in range(97)), not two intervals.
- `tests/features_surface.py#289168f83d` line 5140: _as_apply returns three values, (response, each entry's options, the entry objects), at tests/features_surface.py:5151, and callers unpack all three (e.g. :5159).
- `tests/features_surface.py#38b8e6ca28` line 12720: _sf_write can also return "nothing" (no refusal and nothing saved), at tests/features_surface.py:12724, and a check at :12748 expects that value.
- `tests/features_surface.py#bb9ca6f11f` line 14045: _ze_day returns only (min_temp, max_temp, comfort_temp_day) per instant, with no night target (tests/features_surface.py:14050-14051).
- `tests/features_surface.py#e37b31f866` line 11022: The product at tests/features_surface.py:11036-11038 runs zone counts x (valve, wood, bypass) x second source x room heat; no combi-draw axis exists.
- `tests/features_surface.py#bddd96477b` line 11156: The sub-step rate also takes (conductance + node loss) over each water-heated air or slab mass (custom_components/heatpump_optimizer/zone_physics.py:156-158), and the next check at tests/features_surface.py:11165-11170 asserts a light room's circuit counts.
- `tests/features_surface.py#d2bfecb0d1` line 13993: The plumbing rows of _ZE_HOUSE (two-zone mode, layout, valve mode, wood probe) each list one value, e.g. ("off",) and ("none",), not two (tests/features_surface.py:14004-14008).

### D5-s1-37 (low, D5.M4) tests/finite_boundary.py: 18 comment units contradict the code (C1)

In tests/finite_boundary.py, 18 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 18 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 37: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tests/finite_boundary.py#81431ccf79` line 1: The docstring says the test has two arms, but the file also runs Arm 3 (publish), Arm 6 (declared domain) and more, and the docstring itself goes on to list Arm 4 and Arm 5 (tests/finite_boundary.py:1068, 3056).
- `tests/finite_boundary.py#2405c4b450` line 1494: It returns whatever datetime.fromisoformat parses, naive ones included (tests/finite_boundary.py:1500); callers then test inst.tzinfo.
- `tests/finite_boundary.py#c648c89744` line 1522: Int-like dict keys are yielded as 2-tuples (("<key>",) + path + (k,), None), not as ("key", path, k) (tests/finite_boundary.py:1531).
- `tests/finite_boundary.py#50b758ffc6` line 1669: _a4_owned skips coordinator attributes including _ctx (tests/finite_boundary.py:1672), so _current_state and _opt_config are never walked.
- `tests/finite_boundary.py#da5548b2d1` line 3367: Not each check covers every declared store: D1-s2-71 drives only fault_log and accuracy, and D1-s2-74 only synthetic race_* keys (tests/finite_boundary.py:3461, 3485).
- `tests/finite_boundary.py#ca7727d531` line 432: The code books three month means (spot_price, scenario_live_start, scenario_backfill_basis), not one, and assigns the draw reservoir directly instead of through a writer (tests/finite_boundary.py:440-443).
- `tests/finite_boundary.py#2186d80f4b` line 459: async_save is a no-op only while anchor is None, and anchor is last_cycle or counted_from, so a countdown with no completed cycle is saved too (legionella.py:453, 758).
- `tests/finite_boundary.py#cf846e94a2` line 1441: The oracle does not cover every object the coordinator owns: _a4_owned excludes _ctx (tests/finite_boundary.py:1672), so _current_state and _opt_config are not walked.
- `tests/finite_boundary.py#91881abca0` line 2025: More than two stores hold legitimate futures (manual_plan has a lead at coordinator.py:3141, the ledger's fuse_advisor_due is ahead_h=7*24 at store_schema.py:513), and the boost writer is driven with the default 2 h press (finite_boundary.py:2029, boost.py:110), not its longest lead of BOOST_MAX 8 h (boost.py:80).
- `tests/finite_boundary.py#ce893404b0` line 2222: The domain table is store_schema.DOMAINS (store_schema.py:305); store.py neither defines nor imports DOMAINS, and the test reads _store_schema.DOMAINS.
- `tests/finite_boundary.py#d14f889354` line 2255: Days 1, 2, 5 and 6 before t0 (2026-01-14, finite_boundary.py:1573) are Tue 13, Mon 12, Fri 9 and Thu 8 January, all weekdays; no weekend day is observed, so the weekend row (weekday() >= 5, price_model.py:184) does not learn.
- `tests/finite_boundary.py#84318973f1` line 2302: The seeded DrawRange sets no map rows, approach config or sweep, and as_dict omits map_rows, approach and sweep then (draw_range.py:710-713), so the declared draw/map_rows, draw/approach and draw/sweep leaves (store_schema.py:241-261) are not driven.
- `tests/finite_boundary.py#7a82ce6574` line 2396: A snapshot restore also writes the duty-switch record and the room-source store (coordinator.py:944-959), which _A6_RESTORED omits.
- `tests/finite_boundary.py#0640c5d1cc` line 3282: _dhw_inlet_c (coordinator.py:2107) only returns reader.read(...).ok_value; the inclusive bound is window[0] <= value_c <= window[1] (inputs.py:305) over DHW_INLET_RANGE_C (const.py:2086), and nothing at coordinator.py:1371 has that expression.
- `tests/finite_boundary.py#e4d264e0ca` line 3294: FlowCurveBias.from_dict's isfinite guard is at flow_lift.py:485; line 210 of flow_lift.py is blank.
- `tests/finite_boundary.py#31979efa0b` line 3305: The residual_var restore is max(0.0, v) at price_model.py:419, not max(0.0, float(v)) at line 368.
- `tests/finite_boundary.py#809852ea7c` line 3317: The open_kwh parse is at dhw_draws.py:158, not line 136.
- `tests/finite_boundary.py#226d4cb0bb` line 3328: MonthlyLedger.add's non-finite guard is at ledger.py:596; line 117 of ledger.py is blank.

### D5-s1-38 (low, D5.M4) tests/structure.py: 10 comment units contradict the code (C1)

In tests/structure.py, 10 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 10 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 38: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tests/structure.py#d49bdd39fd` line 479: HA_CONVENTION_METHODS is not keyed on the member name alone on the measured path: is_ha_method_root (tests/structure.py:440-441) returns has_entity for those names, so only Entity-family classes are silenced.
- `tests/structure.py#d079117696` line 5407: Not every ratchet under tests/ uses this barrier: tests/ci_ratchet.py never calls cap_problem and validates its table with its own budget_problems/_finite_number (tests/ci_ratchet.py:378-411).
- `tests/structure.py#fb65120004` line 2: The docstring says every metric is a count "plus one fraction", but the fraction metric was retired: measure() budgets counts only and the cross-seam fraction is printed as evidence in the tables (tests/structure.py:552-561, 4948-5070).
- `tests/structure.py#f9ea03b6ac` line 604: module_references is not used by the dead-method screen: its only caller is self_check (tests/structure.py:8242); dead methods come from live_census (and max_abs_component is imported at coordinator.py:278, not :353).
- `tests/structure.py#2c699efba8` line 733: Not every module-scope binding is yielded: imports, for/while targets and augmented assignments fall to the walrus-only else branch (tests/structure.py:733-780).
- `tests/structure.py#990c9e7a0b` line 1875: A non-constant name is rewritten when it is a local only ever bound to literals: getattr/setattr/hasattr/delattr(x, n) is spelt out per literal (tests/structure.py visit_Call, self.literals).
- `tests/structure.py#c06ed46745` line 5414: Not every ratchet calls cap_problem: tests/cycle_lane.py json-loads cycle_budgets.json and compares it unchecked (run, about line 356), and ci_ratchet.py uses its own budget_problems.
- `tests/structure.py#d417412754` line 2499: scan yields three-element call events ("call", unit, False), not ("call", unit) (tests/structure.py seam_metrics.scan).
- `tests/structure.py#b4b5340e53` line 3296: bindings also records the kinds "param", "unpack" and "import", not only self, cls, ann, val and ? (tests/structure.py ReceiverTypes.bindings).
- `tests/structure.py#8dfc685f04` line 7402: normalized_window only folds a valued AnnAssign to Assign (visit_AnnAssign returns a bare one unchanged, tests/structure.py:1537); bare annotations are dropped by function_windows (tests/structure.py:1601).

### D5-s1-39 (low, D5.M4) tools/audit/classes/n_record_before_send.py: 1 comment units contradict the code (C1)

In tools/audit/classes/n_record_before_send.py, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 39: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tools/audit/classes/n_record_before_send.py#28ae1c964d` line 2: The send list omits write_setpoint, which SEND_CALLS includes (n_record_before_send.py:21); shape A also only looks at later statements of the same block, not the whole function (lines 66-72).

### D5-s1-40 (low, D5.M4) tools/audit/classes/n_registry_leak.py: 1 comment units contradict the code (C1)

In tools/audit/classes/n_registry_leak.py, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 40: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tools/audit/classes/n_registry_leak.py#0a3322ccf4` line 2: Rule 2 names the lifecycle keys as entry_id, eid, entry, coord, coordinator, but the hass.data arm tests keys with the same LIFECYCLE_IDS as rule 1, so hass, self and _store_key count too (tools/audit/classes/n_registry_leak.py:59, 603).

### D5-s1-41 (low, D5.M4) tools/audit/classes/n_stale_step_actuation.py: 4 comment units contradict the code (C1)

In tools/audit/classes/n_stale_step_actuation.py, 4 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 4 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 41: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tools/audit/classes/n_stale_step_actuation.py#1831b48544` line 1: A decorated class is not necessarily undecided: _reshaped allows PLAIN_CLASS_DECORATORS = {"dataclass"} (tools/audit/classes/n_stale_step_actuation.py:84, :362), which PLAIN_DECORATORS does not name.
- `tools/audit/classes/n_stale_step_actuation.py#6f4aa89d9e` line 97: The method is targets(self, call, rec); there is no ctx parameter (tools/audit/classes/n_stale_step_actuation.py:428).
- `tools/audit/classes/n_stale_step_actuation.py#e822f9f0ce` line 182: There is no _attrs; the collected stores are read by attr_classes (tools/audit/classes/n_stale_step_actuation.py:400) and method (:352).
- `tools/audit/classes/n_stale_step_actuation.py#9cfe0aa750` line 647: _command_frequency does not call _commanded_power; it reads the cut through _commanded_split (custom_components/heatpump_optimizer/coordinator.py:7739).

### D5-s1-42 (low, D5.M4) tools/audit/classes/n_step_grid.py: 1 comment units contradict the code (C1)

In tools/audit/classes/n_step_grid.py, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 42: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tools/audit/classes/n_step_grid.py#5abc3df33b` line 1: --perturb-write replaces inputs.write_setpoint's `on_entity_grid(hass, entity_id, value)`, not `_on_step(...)` (tools/audit/classes/n_step_grid.py:285), and the snap set also includes `on_entity_grid` (:74).

### D5-s1-43 (low, D5.M4) tools/audit/classes/n_uncleared_issue.py: 1 comment units contradict the code (C1)

In tools/audit/classes/n_uncleared_issue.py, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 43: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tools/audit/classes/n_uncleared_issue.py#c937018256` line 141: issues.py has a second literal-id raise besides note_price_outage: note_shortened raises 'solve_shortened' (issues.py:224).

### D5-s1-44 (low, D5.M4) tools/audit/classes/n_unreleased_hold.py: 2 comment units contradict the code (C1)

In tools/audit/classes/n_unreleased_hold.py, 2 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 2 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 44: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tools/audit/classes/n_unreleased_hold.py#e9cd2ef9ad` line 2: The scanner has no _register_number_restore rule (only register_consumer/register_release count), and a module registering is not enough by itself: the module must also arm, except via the cross-module caller rule (n_unreleased_hold.py:48, 292-318).
- `tools/audit/classes/n_unreleased_hold.py#21c7190131` line 308: No import is checked and the caller module need not register: the test requires the write site's own module in mod_registers and a by-name caller in fn_arms (n_unreleased_hold.py:309-311).

### D5-s1-45 (low, D5.M4) tools/audit/classes/p11_write_record.py: 1 comment units contradict the code (C1)

In tools/audit/classes/p11_write_record.py, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 45: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tools/audit/classes/p11_write_record.py#cc861810c2` line 514: _bind_slots records only typed attributes, parameters and dataclass fields; an assignment to a local name records nothing (local names are followed separately through self.locals in _names_writer).

### D5-s1-46 (low, D5.M4) tools/audit/classes/p1_nonfinite_input.py: 1 comment units contradict the code (C1)

In tools/audit/classes/p1_nonfinite_input.py, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 46: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tools/audit/classes/p1_nonfinite_input.py#e817cf7f97` line 2: The attr-plausibility flag is cleared by a two-sided comparison on any name in the function, not necessarily the converted value: guarded = _calls(...) or _has_two_sided_bound(own) (p1_nonfinite_input.py attr-plausibility block).

### D5-s1-47 (low, D5.M4) tools/audit/classes/p7_dst_compare.py: 1 comment units contradict the code (C1)

In tools/audit/classes/p7_dst_compare.py, 1 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 1 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 47: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tools/audit/classes/p7_dst_compare.py#cce583445d` line 2: Only Compare nodes whose sides all lack a type are printed UNTYPED and counted; untyped min/max/sorted/bisect calls, and a comparison with one typed non-datetime side, are skipped silently (p7_dst_compare.py:108-110).

### D5-s1-48 (low, D5.M4) tools/plan/group_costs.py: 3 comment units contradict the code (C1)

In tools/plan/group_costs.py, 3 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 3 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 48: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tools/plan/group_costs.py#af039e9819` line 2: The prior is not class mean then role mean: it is the class mean only with >=4 observations, else same role+size across models, else role mean, and an XL class under 4 uses 1.5x the L mean (tools/plan/group_costs.py:267-277); and "with zero new samples, nothing moves" fails after a clamped run, because raw is recomputed and re-clamped around the new previous value (group_costs.py:293, 326).
- `tools/plan/group_costs.py#811d2b93e4` line 209: The default ref is not always the newest round roster branch and a fallback exists: default_roster_ref returns MAIN_REF when that branch is absent in the clone and reads main's roster (tools/audit/seat/roster_lib.py:390-394).
- `tools/plan/group_costs.py#610a69f074` line 568: No assertion compares an open PR with a fresh group of a larger size: the test only asserts G-OPEN and G-NEW p50 > 0, and G-NEW is size S, smaller than G-OPEN (M) (tools/plan/group_costs.py:537, 570).

### D5-s1-49 (low, D5.M4) tools/plan/replan.py: 15 comment units contradict the code (C1)

In tools/plan/replan.py, 15 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 15 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 49: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tools/plan/replan.py#5eec92b7de` line 2: With the default stamp_unit "batches" a patch stamp is cut after stamp_every production batches (and only if more production work remains), not after stamp_every production fixes (tools/plan/replan.py, DEFAULT_CAPS and build_plan._commit_batch).
- `tools/plan/replan.py#323c89c11c` line 1063: substantive returns True for any added or removed non-blank non-comment line, so a whitespace-only change to a code line (re-indent, trailing space) counts as substantive; only blank-line changes are ignored (tools/plan/replan.py substantive).
- `tools/plan/replan.py#dee85d7284` line 148: By default the patch cadence counts production batches, not fixes (stamp_unit "batches"; prod_batches_carry += 1 per batch in tools/plan/replan.py build_plan).
- `tools/plan/replan.py#e3111d4386` line 952: B is an S instrument and plans 8 + 1 x 4 = 12 h, not 18 h (tools/plan/replan.py MEASURED_FIXTURE and group_hours); H is 24 h as said.
- `tools/plan/replan.py#0f5d056abc` line 1192: Post-closure groups are inside the reported closure: summary.closure is closure_at, the later of the round-close stamp and the last post-closure finish (tools/plan/replan.py build_plan), and check_plan requires it.
- `tools/plan/replan.py#d229729a73` line 1342: The exempt set also receives non-critical-path groups: the speculative deadlock-prevention loop picks from all of ready with cap_exempt=True and adds them to exempt and exempt_coord (tools/plan/replan.py build_plan).
- `tools/plan/replan.py#49932285a8` line 1514: The loop admits every ready group, not only those that unblock waiting finished work, and uses a free real slot when there is one (tools/plan/replan.py build_plan deadlock block).
- `tools/plan/replan.py#9db373fc91` line 1678: The sort is claim_epoch first, then the unit's earliest merge time u[0], and only then priority (tools/plan/replan.py:1678 block).
- `tools/plan/replan.py#9f3fb2b595` line 1700: In the default 'batches' stamp unit no patch is cut when more_prod is false, so the round-close stamp can carry a full `every` production batches, not fewer; check_plan refuses only more than `every`.
- `tools/plan/replan.py#d59b6f7d7f` line 2616: In the default 'batches' stamp unit the patch cadence counts production batches (plus credited groups), not every `every` production fixes; only the legacy 'groups' branch counts fixes.
- `tools/plan/replan.py#91582aad21` line 3123: The null-control repo has remote branches for two rounds (newest-3 and newest-2), not round N only, and a literal round-10 ref would pass that case since it wants round 10.
- `tools/plan/replan.py#c1151d6c7a` line 3182: The arms and the mutation table below cover far more than six behaviours (dozens of mutations, from capacity-warp to gate-cancellation).
- `tools/plan/replan.py#a44f274dce` line 3257: Every started group now starts at t=0 past the slot cap, so neither TALL nor PROD is queued under any key; the arm asserts both are inherited and compares sort_key only.
- `tools/plan/replan.py#bd73af45a6` line 3311: The refusal is as described, but no roster group carries size XS: wave-r10 to r13 use only S, M, L and XL.
- `tools/plan/replan.py#4ea0a4bc2f` line 3366: Interim stamps are patch or minor: a production feature cuts a minor stamp.

### D5-s1-50 (low, D5.M4) tools/plan/size_durations.py: 3 comment units contradict the code (C1)

In tools/plan/size_durations.py, 3 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 3 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 50: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tools/plan/size_durations.py#72fd59fc49` line 2: The module docstring says a group with no merged PR is listed under `unmeasured`; no code builds any such list: group_rows just skips it (tools/plan/size_durations.py:328).
- `tools/plan/size_durations.py#18b519cbbd` line 181: fetch_rest makes two reads per merged PR (commits and issue comments) plus one list read per page of 100, not three reads per PR (tools/plan/size_durations.py:189-197).
- `tools/plan/size_durations.py#968523e7c4` line 522: carry_hours and carry_baseline, which the docstring attributes to `carry_model`, are computed by model itself (tools/plan/size_durations.py:540-541); carry_model returns only the carry_part_hours/carries_per_part keys.

### D5-s1-51 (low, D5.M4) tools/release/stamp.py: 2 comment units contradict the code (C1)

In tools/release/stamp.py, 2 comment or docstring units state what the code beneath them, or the code they name, does not do.

- Value: 2 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py`
- Perturbation: truth.py --perturb-finding 51: the false units are dropped in memory, as a rewrite would; every other finding keeps its count. Observed: 0
- Property: Every comment unit of the file is true of the code it sits on (D5-criteria C1).

- `tools/release/stamp.py#057d6c939e` line 550: `blind_merges` is defined above `unattributed_direct_pushes` (tools/release/stamp.py:535 vs :550), not below it.
- `tools/release/stamp.py#d34c61acd3` line 1809: `main()` is not the last function: `stamp_run` is defined after it (tools/release/stamp.py:3338).

### D5-s1-52 (low, D5.M4) 183 comment units in 30 files hold a sentence over 40 words (C5)

183 of the 4303 comment units of the cells carry a sentence of more than 40 words.

- Value: 183 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/mech.py`
- Perturbation: mech.py --perturb plants one unit with a 41-word sentence in memory; the count rises by one. Observed: 184 with one planted
- Property: No comment sentence exceeds 40 words.

Largest: custom_components/heatpump_optimizer/optimizer.py 43, tools/release/stamp.py 41, tests/env_drift.py 31, tests/structure.py 24, .claude/hooks/pre-bash.sh 4, .claude/hooks/pre-edit.sh 4. Same class as known D5-s3-03, D5-s5-15, D5-s10-08 and D5-k3-119 to 136; units those already name are duplicates, the sites are in mech.tsv.

### D5-s1-53 (low, D5.M4) 10 comment units in 3 files only restate the statement they sit on (C3)

10 of 4313 comment units state nothing the identifiers of their own statement do not already say. Eight are one-line docstrings of optimizer.py (n_steps "Number of optimization steps.", dt_hours "Time step in hours.", OptimizationConfig "Configuration for the optimizer."), one is env_drift._inside, one a comment banner repeated by the R.section call under it. Units: custom_components/heatpump_optimizer/optimizer.py#052f2e7882, custom_components/heatpump_optimizer/optimizer.py#26d13bda7b, custom_components/heatpump_optimizer/optimizer.py#546766a800, custom_components/heatpump_optimizer/optimizer.py#5480af31e3, custom_components/heatpump_optimizer/optimizer.py#8d17c9afd0, custom_components/heatpump_optimizer/optimizer.py#9112304d32, custom_components/heatpump_optimizer/optimizer.py#c66b5c2b31, custom_components/heatpump_optimizer/optimizer.py#c9b581c2c2, tests/env_drift.py#74c9cf88f3, tests/features_surface.py#a8274fc844.

- Value: 10 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/concise.py`
- Perturbation: concise.py --perturb custom_components/heatpump_optimizer/optimizer.py drops its judged units in memory, as deleting them would. Observed: c3_fail 10 -> 2; the other two files keep theirs
- Property: A comment unit states a fact its own statement does not.

### D5-s1-54 (low, D5.M4) 4 comment units in 3 files hold only history (C4)

4 of 4313 comment units recount what a test, a table or an import used to be, and deleting them loses no reason or constraint. A retired mutant row, the queue order before 2026-11-01, where imports were moved from, and the one row an empty table once held. Units: tests/arch_score_head.py#fd246efbc5, tests/features_plan.py#9d8b4eca4a, tools/plan/replan.py#3519b45419, tools/plan/replan.py#791d0ace8d.

- Value: 4 units from `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/concise.py`
- Perturbation: concise.py --perturb tools/plan/replan.py drops its judged units in memory, as deleting them would. Observed: c4_fail 4 -> 2; the other two files keep theirs
- Property: A comment unit gives a reason, constraint or unit, not only history.

## Non-findings

- Every internal link and anchor of the 10 documents resolves (S2). `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/mech.py` -> broken_internal_links=0; 1 with one planted
- No paragraph stands twice across README.md and docs/*.md (S3). `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/mech.py` -> duplicate_paragraphs=0; 1 with one planted
- No heading skips a level and each document has one h1. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/mech.py` -> heading_defects=0
- Every document is linked from another one, docs/CONTRIBUTING.md included: known open D5-s2-02 does not reproduce. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/mech.py` -> orphan_docs=0
- known open D5-s9-03 still reproduces: tests/structure.py:246 names tools/audit/README.md, absent from the tree. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/mech.py` -> 1 dead_path row in mech.tsv
- The other 9 dead_path rows are no defect: globs cut at the star, slash lists, node_modules, and the exact-match examples of stamp.py record_class_paths. `grep '^dead_path' dev/audit/rounds/round13/D5/s1/mech.tsv` -> 9 of 10 read and cleared
- A blind second reading of 200 units drawn with seed 13 from those the first reading rowed true found none false. `python3 dev/audit/rounds/round13/D5/s1/truth.py` -> 0 of 200 (95 % upper bound 1.5 % if the second reader is as sensitive as the first)
- 64 first-reading contradictions were loose wording, not contradictions, and are rowed true with the reason in their note. `grep -c 'loose wording' dev/audit/rounds/round13/D5/s1/claims_m4.jsonl dev/audit/rounds/round13/D5/s1/claims_m3.jsonl` -> 53 comment units, 11 document sentences
- The omission control holds: a planted unit is refused as unrowed. `python3 tools/audit/text_ledger.py check --dim D5 dev/audit/rounds/round13/D5/s1/LEDGER_M4.tsv --plant --seat D5-s1 --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` -> unrowed=0 orphan=0 malformed=0 plant_refused=1
- No other unit of the cells is judged to fail C3 or C4: 99 further C3 and 369 further C4 candidates were read and pass, among them 58 of the 67 the first reading flagged for C3 and 5 of its 7 for C4. `PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/concise.py` -> c3_screen=21, c4_screen=368, c3_first_reading=67, c4_first_reading=7, unjudged=0

## Leads

- custom_components/heatpump_optimizer/optimizer.py `store_flux` (unknown): Declared field that no statement assigns or reads: dead on a combi store, where its comment promises a value.
- .claude/hooks/pre-bash.sh `HPO_PRE_BASH_GUARD_PY` (unknown): From the guarded checkout, `(cd /elsewhere && ls); git pull` is allowed: the subshell cd is carried past its close.
- tests/finite_boundary.py `price-shape seed at line 2255` (unknown): The seed days are Tue, Mon, Fri, Thu, so the weekend shape row never learns and its leaves are not driven.
- tests/features_surface.py `_OR_OWN` (unknown): The exemption set names away_setpoint, a field that exists nowhere in the package.

## Unfinished

- D5.M2: 20 external link rows were not answered. Obstacle, tried in two sessions with curl (links_part2.py: 0 of 20 answered): the session proxy refuses the host (CONNECT 403), or github.com answers 403 for a repository outside the session scope. A seat with open network access settles them with one request each.
- D5.M3: 133 sentences are rowed unverifiable (outside products, measurements, history). A true row says its one to three code anchors hold, not that every clause was driven at run time.
- D5.M4: C3 and C4 have no fully executed criterion: concise.py screens every unit by word overlap and history markers, and one reader judged what the screen or the first reading named; a failing unit that both missed stays unseen. Long units were judged on their opening 260 (C3) or 330 (C4) characters unless they looked borderline. Issue numbers were not resolved: the seat reads no GitHub.
- D5.M4: C1 was executed as one to three code anchors a unit, chosen by reading; 8 units are unverifiable. The suites were not run.

## Harnesses

- `dev/audit/rounds/round13/D5/s1/truth.py`
- `dev/audit/rounds/round13/D5/s1/mech.py`
- `dev/audit/rounds/round13/D5/s1/reader_paths.py`
- `dev/audit/rounds/round13/D5/s1/concise.py`
- `dev/audit/rounds/round13/D5/s1/links_part2.py`

## Exposure

README.md and docs/ were read, as D5 requires. Comments cite earlier finding ids; none was looked up. The list of known open D5 findings in the task was read. The export holds earlier rounds' files under dev/audit/rounds: only file names were seen, in one listing. No GitHub was read.
