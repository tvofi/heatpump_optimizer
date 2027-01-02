# G53 Row 5 — `R13-TEXT-DOCS` & `R12-TEXT-product-strings` Inventory and Truth Check

## Scope & Base
- Joined tree checked (read-only): `2f84075bd919e20df1bef111db879414b2e34b6d` (`refs/heads/handoff-wip/r13-hold-ledger-joined2`).
- Roster reference: `origin/handoff/audit-r13-roster` (`846b108c502ce26066e30a9cbcf82dbbab1ab9b3`).
- Languages checked word by word: `en` (`strings.json` == `translations/en.json`, 2,229 leaf keys) and `sv` (`translations/sv.json`, 2,229 leaf keys, 0 missing/extra keys, 0 placeholder mismatches), plus Python-embedded `en`/`sv` strings (`presets.py`, `comfort_band.py`, `narrative.py`, `settings_index.py`, `topology.py`), `services.yaml`, `thermal_model.py:1184`, `store_schema.py`, and `disinfection.py:88`.
- User docs checked: `README.md`, `docs/configuration.md`, `docs/how-it-works.md`, `docs/heat-curve.md`, `docs/dashboard-card.md`, `docs/architecture.md`, `docs/setup.md`, `docs/CONTRIBUTING.md`, `docs/ecl110.md`, `docs/index.html`, `docs/automations.md`, `blueprints/automation/*.yaml`, and `RELEASE_NOTES.md` (top section, carry L1273, L1153).
- Exclusions strictly honoured: `SECURITY.md`, private/diagnostics boundaries, D15, `SENSOR-PLACEMENT`, `PRICE-SOURCES`, `FAMILY-VIEW`, and `FINDER-RECORDS` (`excluded` rows emit neutral placeholders only).
- Note: no production/doc source files were modified; this branch contains inventory, proposed repairs, and logs only.

## Totals (`INVENTORY.tsv`)
- Total rows: **2120**
- `R13-TEXT-DOCS`: **856** (`true=689`, `false=16`, `stale=6`, `mismatch=66`, `unverified=21`, `excluded=58`)
- `R12-TEXT-product-strings`: **1264** (`true=981`, `false=11`, `stale=2`, `mismatch=166`, `unverified=28`, `excluded=76`)
- Combined verdicts: `true=1670`, `false=27`, `stale=8`, `mismatch=232`, `unverified=49`, `excluded=134`.
- Simple labels checked OK and summarized without individual rows: S6 = 368, S7 = 390, S8 = 363 (total 1,121 clean labels across `en` and `sv`).

## Top `false` findings verified against `2f84075bd919`
- `README.md:68` & `docs/index.html:488`: claims fuse headroom advisor acts inside the metering window (`power_guard.py:102-196`, `fuse_advisor.py:19,64-85`).
- `README.md:400,432` (+ `mermaid-setup-flow.png` / `-dark.png`) & `docs/setup.md:252`: reverses Quick setup vs device pre-fill order (`config_flow.py:3066-3068`).
- `README.md:792`: says 31 fields on `set_thermal_parameters` (`services.yaml` has 32 incl. `entry_id`; `docs/configuration.md:1970` states `31 optional model fields + entry_id`).
- `docs/setup.md:189`: says Quick setup is 2nd page of group 1 (it is 3rd: `config_flow.py:1500-1506`).
- `docs/configuration.md:2176`: says 5 self-tests (`debugger.py:952-959` runs 6: stores, accuracy, solver, sensors, setup, feeds).
- `docs/how-it-works.md:487` (#4908): omits combi-store combined volume check (`thermal_model.py:324-327`).
- `docs/heat-curve.md:291`: claims removing the integration writes nothing (`__init__.py:464-472` calls `async_let_go(..., "remove")`).
- `docs/dashboard-card.md:829`: claims external hot-water station has no litres (`process_plant.py:230` emits `volume_l=p.dhw_tank_volume` unconditionally).
- `docs/automations.md:18,21` & `blueprints/automation/charge_ev_from_grid_headroom.yaml:8`: tariff-only install stays unavailable when `sample_factor(now) == 0.0` (`coordinator.py:6213-6228`, `tariff.py:168-183`).
- `docs/automations.md:58`: suggests writing kW headroom directly into an amperes current entity (`sensor.py:2404,2413`).
- `RELEASE_NOTES.md:1273` (`D6-s8-02`): says restored block is held to 2 h (`boost.py:854-869` keeps stored length).
- `translations/en.json:369` & `sv.json:369` (`#4531`): says top sensor alone enables two-tank gate (`thermal_model.py:1148-1150` takes top OR bottom).
- `translations/en.json:1249` & `sv.json:1249`: says `sensor or number` / `ett tal` (`config_flow.py:1823` accepts `sensor` and `input_number`, not `number`).
- `translations/en.json:2000` & `sv.json:2000`: says `six tenths` / `sex tiondels` (0.6 K/wk) vs `curve_learning.py:46` (`MAX_DOWN_PER_WEEK = 0.5`).
- `translations/en.json:2001` & `sv.json:2001` (`#4531`): says 0–3x configured value vs `fabric_learning.py:277` (`3 * max(internal_gains, 0.05)`).
- `translations/en.json:2193` & `sv.json:2189`: points to non-existent page name instead of `Thermal model (expert)` / `Termisk modell (expert)` (`config_flow.py:1842`).
- `translations/en.json:2682` & `sv.json:2682`: says disinfection write is retried on every update (`disinfection.py:88,186` caps ON attempts at 2).
- `translations/sv.json:3688,3692`: translates `wood_type` / `wood_packing` enum literals into Swedish (`const.py:387-388` accepts English tokens only).
- `custom_components/heatpump_optimizer/topology.py:801` (`en`) & `:158` (`sv`) (#4544): still say standing loss is modelled for two zones only (`zone_physics.py:275-277,1039`; also `de:320-321`, `fi:420`, `nb:519-520`, `da:619-620`).

## Carry & Automation Receipts
- Already repaired in `2f84075bd919`: `docs/configuration.md:1235,1241,1297` (`unmeasured`), `en/sv.json:1784` (`pump_duty_mode`), `en/sv.json:85,983` (`max_temperature`, #4450).
- Carry `#4379` (>40-word prose sentences): `docs/configuration.md`=87, `docs/how-it-works.md`=82, `README.md`=10, `docs/dashboard-card.md`=4, `docs/architecture.md`=3, `docs/CONTRIBUTING.md`=2, `docs/heat-curve.md`=1, `docs/setup.md`=1 (`logs/check_docs_and_sv.log`, rc 0).
- GitHub-style local link/anchor check: 0 broken links or anchors across `README.md` and `docs/*.md` (`logs/check_refs_and_services.log`, rc 0).
- `docs/index.html` local `href`/`src` note: 73 relative paths target generated site pages (`*.html`) or repo-root markdown paths (expected for `tools/site/build_docs.mjs` output; not flagged broken in markdown).
- All logs carry exact outputs under `logs/` (all scripts exited `rc=0`).
