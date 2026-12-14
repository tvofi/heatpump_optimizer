# Design: R11-DOCS-TRUTH-AUDIT (Round 11 doc truthing & zero-omissions audit, size L)

Architect note (`dev/governance/roles/designer.md`). Base `origin/main`
`1e98006662ec5ac48051aeb9899efa2f28e9bb51` (PR #4303); roster
`origin/handoff/audit-r11-roster` `d570448a049fca46c996bd26a3eeaa6ea61842df`.
Predecessor design heads read: `design/r11-seam-docs` (`7a9d662e73`),
`design/r11-docs-supported-installs` (`4ffc77fa50`),
`design/r11-outside-settings-find` (`8896db90f2`),
`design/r11-ai-setup-assistant` (`c2f7dd7b69`),
`design/r11-owner-scenario-savings` (`5823e8b747`),
`design/r11-outside-solar-forecast-sensor` (`c71b344720`),
`design/r11-outside-wood-masonry-heater` (`ce705debc4`),
`design/r11-zero-power-builds-t3` (`5b13f25a88`), plus
`handoff/r11-docs-screenshots` (`d05bfb887a`, PR #4304).
Design only — zero edits to production modules, docs, or `main`. Execution is
gated behind all roster `after` groups (`R11-OPTIONS-FLOW-CONSOLIDATION`,
`R11-DOCS-SCREENSHOTS`, `R11-DOCS-SCREENSHOTS-CARD`,
`R11-OUTSIDE-WOOD-MASONRY-HEATER-P2`, `R11-OWNER-SCENARIO-SAVINGS`,
`R11-D12-TWOZONE-LEARNER-P2`, `R11-ZERO-POWER-BUILDS-T3`) merging to `main` so
audit seats verify one settled post-consolidation codebase.

---

## 1. Facts at the base & mechanical blind spots in `tests/doc_claims.py`

Measured at `1e98006662` with `PYTHONPATH=tests/hastub:custom_components python3`:

- **Surface census (`tests/doc_claims.py --surfaces`)**: `586` surfaces across 11
  `_HOMES` classes (`5 blueprint`, `11 card_option`, `6 card_view`, `84 entity`,
  `5 event`, `258 option`, `27 option_page`, `55 repair`, `16 service`,
  `104 setup_field`, `15 setup_step`). `SURFACE_EXEMPT` holds 1 entry
  (`('option', 'building_preset[questionnaire]')`). `MECHANISM_DEFAULTS` holds
  61 hardcoded regex-to-constant checks.
- **Document unit census (`tools/audit/text_ledger.py units --dim D6`)**: `3,943`
  D6 units across `D6/s1`'s 11 reader docs (`README.md` 645,
  `docs/configuration.md` 1433, `docs/how-it-works.md` 632,
  `docs/dashboard-card.md` 519, `docs/index.html` 202, `docs/setup.md` 182,
  `docs/heat-curve.md` 139, `docs/architecture.md` 88,
  `docs/CONTRIBUTING.md` 50, `docs/automations.md` 49, `docs/ecl110.md` 4);
  adding `DISCLAIMER.md` (53), `ROADMAP.md` (16), and the 5
  `blueprints/automation/*.yaml` files (203) gives **`4,215` D6 units** total.
  `dev/audit/config/scopes.json` caps D6 ledgers at `max_units = 4500` per seat.
- **Confirmed live drift bypassing all CI checks at base**:
  1. `README.md:400` states `"thirteen files under .storage/"` and lines `403–416`
     enumerate 13 suffixes (`README.md:1133` links there), whereas
     `store.DOMAINS` defines **21** store domains (`accuracy`, `away`, `boost`,
     `debug`, `dhw_draws`, `dhw_legionella`, `dhw_profile`, `duty_switch`,
     `energy`, `fault_log`, `hybrid_source`, `ledger`, `manual_plan`, `notifier`,
     `off_restore`, `price_model`, `pump_duty`, `room_history`, `slab_state`,
     `snapshots`, `thermal_learning`). Both `_PROSE_COUNT_SHAPES` and
     `tools/audit/prose_counts_census.py` only match `\d+` digits (`"thirteen"`
     is invisible) and carry no `store.DOMAINS` count shape.
  2. `tests/doc_claims.py:2406` (`check_option_labels`) and
     `tests/entities.py:733` (`_page_labels`) both hardcode
     `for s in ("init", "advanced")` over `strings["options"]["step"]`. Once
     `R11-OPTIONS-FLOW-CONSOLIDATION` introduces multi-level category menus, both
     checks silently skip submenu/sub-submenu pages or fail falsely.
  3. `dev/audit/config/supported_installs.json` holds pre-consolidation `"planned"`
     markers ahead of PR #4304 (`R11-DOCS-SCREENSHOTS`) and late Round 11
     feature gates (`R11-OUTSIDE-SOLAR-FORECAST-SENSOR`,
     `R11-OUTSIDE-WOOD-MASONRY-HEATER-P2`, `R11-OWNER-SCENARIO-SAVINGS`,
     `R11-D12-TWOZONE-LEARNER-P2`, `R11-AI-SETUP-ASSISTANT-P2/-P3`).

Every class of mismatch that `tests/doc_claims.py` and `tests/entities.py` do
**not** catch mechanically:

| Gap class | What current checks verify | Blind spot / undetected drift |
|---|---|---|
| Physics, equations, units & step increments | 61 fixed regex rows in `MECHANISM_DEFAULTS`; C30/C31 defaults & min/max | Behavioural prose, algebraic/COP/Luxtronik formulas, °C vs K, kW vs kWh, 15-min vs 30-min intervals, and `~60 steps` table cells (`prose_counts_census.py:23-25,49`) |
| Spelled-out counts & UI menu paths | `\d+` count shapes in `_PROSE_COUNT_SHAPES`; flat `("init", "advanced")` titles | Spelled-out words (`"eight"`, `"thirteen"`); consolidated multi-level menu DAG (`Top → Category → Page`) and navigation breadcrumbs (`"first menu"`, `"Advanced settings →"`) |
| Diagnostics payload & redaction | Static wording residue (`check_docs_strings_residue`) | `diagnostics.py` top keys (`_VIEWS`, `config_setup`, `config_overridden_by_options`, `room_history`, `heat_curve`, `last_diagnosis`, `inputs`, `plan`, `learning`, `domain`, `debug`) & `TO_REDACT` / entity-ID filtering (`README.md:1136-1139`) |
| Entity attributes & climate modes/presets | Platform totals, sensor enums, no-DHW disabled-by-default | `extra_state_attributes` across 6 entity files (`binary_sensor.py`, `button.py`, `climate.py`, `entity.py`, `sensor.py`, `switch.py`), `_unrecorded_attributes`, `HVACMode`, `PRESET_*` mappings |
| Card deep surfaces & visual editor | 11 top-level `\bconfig\.([a-z_]\w*)` keys & 6 heading names | Nested `series.*` keys (`26` regex hits in `www/heatpump-optimizer-card.js`), tab capabilities (`Setup` AI controls, `Savings` scenario column), editor schema, `localStorage` keys (`FEEDBACK_DISMISS_KEY`, `storageKey*`), admin checks |
| Service runtime contracts | `services.yaml` field count + backticked names (`check_service_fields`) | `services.py` `SupportsResponse` shapes, optional vs required enforcement, admin-only guards (`export_tuning_brief`, `suggest_settings`, etc.) |
| Persistence store list | Nothing for `.storage/` counts or suffixes | `store.DOMAINS` (`21`) + `QuarantiningStore` registry vs `README.md:400-416,1133` |
| Blueprints & roadmap accuracy | Blueprint YAML existence (5 names in `--surfaces`) | Blueprint entity IDs, service inputs, event names (`notifier.py`); already-shipped Round 11 features left on `ROADMAP.md` |
| Screenshot captions, alt-text & diagrams | PNG dimensions/hash (`pages.json` P40), mermaid source SHA (`mermaid_figures.json`), `build_docs.mjs` links/anchors | Semantic accuracy of `docs/img/{setup,card,model,readme}/*` alt-text, captions, post-consolidation screen titles/tabs, and inline Mermaid node claims |

---

## 2. Owning seam

One owner per concern; zero ambiguity on who changes what:

| Concern | Owner | Rule / constraint |
|---|---|---|
| Integration runtime, schemas, UI strings, card JS | **Read-only truth source** (`custom_components/heatpump_optimizer/`) | `dS +0.0000`. Neither audit slices nor fixer edit production files; defects found there log as `CARRY_PROD`. |
| Deterministic inventory extractor & mechanical doc gates | `tests/doc_claims.py` (extended with `--inventory` + new check arms) | Keeps the script inside `R11-DOCS-TRUTH-AUDIT`'s `files`, wired at `tests/run.sh:631`, and permanent in CI (unlike INERT `tools/audit/`). |
| Reader corpus, install matrix & blueprints | `README.md`, `docs/*.md`, `docs/index.html`, `DISCLAIMER.md`, `ROADMAP.md`, `blueprints/automation/*.yaml`, `dev/audit/config/supported_installs.json` | Single canonical home per detail (`check_one_home`); summaries link rather than duplicate. |
| Audit finding capture & unit completeness | 4 disjoint `pro` audit slices emitting `audit-slice-{A,B,C,D}.tsv` | Reconciled by `text_ledger.py check --plant` over slice scopes; no slice edits target files directly. |
| Dependency closure & class-`O` / binary siblings | Consolidating fixer (`./tests/derive_closures.sh --single tests/doc_claims.py`) + explicit carries | `tests/entities.py:733` (`CARRY_O`) and binary PNG recaptures (`CARRY_MEDIA`) are routed if upstream leaves any stale. |

---

## 3. Shape — Verification protocol, inventory script, and partitioning

### 3.1 Claim truthfulness standard & checklist

Every sentence, table row, diagram label, and screenshot caption in the reader
corpus maps to one of 9 categories (`behaviour`, `default`, `formula_unit`,
`entity`, `service`, `ui_path`, `screenshot`, `architecture`, `omission`).
**Evidence rule**: module docstrings, inline comments, and prose restatements
never prove a claim (`dev/governance/dimensions/D6.md`); every `PASS` cites the
exact AST/code symbol plus an executed command or direct formula check under
`PYTHONPATH=tests/hastub:custom_components python3`.

1. **Behavioural claims**: trace the live branch condition and callers (e.g.
   learner-freeze predicates, wood `room_source` gating, fallback orders, two-zone
   disable rules); confirm stated defaults, edge cases, and failure modes match.
2. **Defaults, bounds & slider steps**: cross-check `const.py`,
   `entry_config.py`, `config_flow.py` (`_OPTION_FIELDS`), `services.yaml`, and
   card `DEFAULTS` against prose, tables (all columns including `Range` and
   `steps`), and `strings.json` `data_description`.
3. **Formulas & units**: verify algebraic form, constants, signs, units (°C vs K,
   kW vs kWh, 15-min plan slots vs 30-min solve steps vs hourly price slots,
   fraction vs %), and rounding rules directly in `optimizer.py`, `dhw_lp.py`,
   `thermal_model.py`, `heat_curve.py`, `ledger.py`, `tariff.py`, `pv.py`, and
   `external_heat.py`.
4. **UI / options-flow paths**: compare every menu breadcrumb, category name, page
   title, section heading, button label, and conditional field gate character-for-character
   against `OptionsFlowHandler` + `ConfigFlow` + `strings.json`/`en.json`.
5. **Entities, services, diagnostics & card**: verify every entity key, domain,
   unit, device class, entity category, default-disabled condition, `extra_state_attributes`,
   `HVACMode` + `PRESET_*`, `services.yaml` + `services.py` response/admin rules,
   `diagnostics.py` top keys/`_VIEWS`/`TO_REDACT`, and card tabs/options/`series.*`/`localStorage`.
6. **Screenshots, diagrams & architecture**: verify every PNG/SVG in `docs/img/`
   and every inline Mermaid diagram matches post-consolidation labels, counts, and
   data flow; verify every file/module/CI claim in `docs/architecture.md` and
   `docs/CONTRIBUTING.md`.

### 3.2 Zero-omissions inventory script (`tests/doc_claims.py --inventory`)

Extend `tests/doc_claims.py` (reusing existing `CORPUS`, `PKG`, `entity_census()`,
and `surface_sources()`) with `--inventory [--format json|tsv]` and five
deterministic checks run by default `main()` alongside a new `--inventory-check` flag:

1. **Recursive menu DAG walker (`_options_menu_dag`)**: start at `ConfigFlow.async_step_user`
   and `OptionsFlowHandler.async_step_init`, recursively traverse
   `async_show_menu(menu_options=...)`, `_page(...)`, `_registry_step(...)`, and
   delegate mixins (`assistant_flow.py` etc.) via AST/execution to build the
   live `category → submenu → page → section → field` tree with exact titles and
   labels from `strings.json`/`translations/en.json`. Replace the `("init", "advanced")`
   hardcoding in `check_option_labels()`. Flag every reachable page/field missing
   from `docs/configuration.md` and refuse pre-consolidation breadcrumb wording
   (`"first menu"`, `"Advanced settings →"`, or orphaned page headings).
2. **Expanded 18-class surface & symbol inventory**: extract and diff against docs:
   - Existing 11 classes (`entity`, `service`, `setup_step`, `setup_field`,
     `option_page`, `option`, `blueprint`, `event`, `card_view`, `card_option`,
     `repair`), tightening `option` and `setup_field` extraction to cover
     `const.py` / `entry_config.py` / consolidated registry groups (`SURFACE_EXEMPT`
     must stay explicitly justified, default max 1).
   - **7 new classes**:
     1. `option_category`: top-level & nested options-flow categories/menus.
     2. `entity_attr`: published keys from `extra_state_attributes` + `_unrecorded_attributes`
        across all 6 entity/platform files, plus `climate.py` `HVACMode` & `PRESET_*`.
     3. `service_contract`: `services.py` admin requirement & `SupportsResponse` keys.
     4. `diagnostics_field`: `diagnostics.py` top-level keys, `_VIEWS` entries, and `TO_REDACT`.
     5. `store_domain`: all `store.DOMAINS` keys + all `QuarantiningStore(` call sites.
     6. `card_surface`: `www/heatpump-optimizer-card.js` nested `series.*` keys, tabs,
        visual editor schema keys, and `localStorage` keys.
     7. `install_gate`: every feature row & `"planned"` absence check in
        `dev/audit/config/supported_installs.json` against `enumerate.py d12-installs`.
3. **Spelled-out word normalizer + store count shape**: preprocess English count
   words (`one`..`thirty`, `dozen`) alongside `\d+` before `_PROSE_COUNT_SHAPES`
   and enforce `len(store.DOMAINS)` on `.storage/` file counts.
4. **Table `steps` & formula pin check**: parse `NumberSelectorConfig(step=...)`
   from `config_flow.py` / `services.yaml` and assert every documented `steps` cell
   in `docs/configuration.md` tables matches; add `MECHANISM_DEFAULTS` pins for
   late Round 11 constants (assistant brief caps, scenario savings fields, solar
   source fallback order, wood `room_source` bounds).
5. **Visual/caption & roadmap check**: verify every `docs/img/` asset is referenced
   by a doc or `pages.json`/`mermaid_figures.json` with matching alt-text/caption
   and no post-consolidation screen drift, and flag `ROADMAP.md` headings if a
   shipped Round 11 surface shares the same capability.

### 3.3 Disjoint partitioning across 4 `pro` audit agents + 1 fixer seam

Slices partition strictly by **file and section heading** (line ranges below are
`origin/main` anchors; section headings remain authoritative if upstream merges
shift line numbers) so every D6 unit has **exactly one** owner and zero overlap:

| Seat (`model`) | Owned doc & matrix slices (~D6 units) | Cross-cutting inventory & code proof scope |
|---|---|---|
| **Slice A (`pro`)** Setup, Consolidated Options UX & Install Matrix | `README.md` (`#`–`## Known limitations`, `## Installation`, `## Quick start`, `## Changing settings after setup`, `## Troubleshooting`, `## Data and privacy`, `## Project status`–`## License`, lines `1–559, 951–978, 1010–1090, 1116–1244`); `docs/setup.md`; `docs/configuration.md` (`## Initial setup`, `## Changing settings later`, `## Where else to look`); `DISCLAIMER.md`; `dev/audit/config/supported_installs.json` (~1,550 u) | `ConfigFlow`, consolidated `OptionsFlowHandler` category/submenu DAG, `quick_setup.py`, `modbus_prefill.py`, assistant setup steps, `strings.json`/`en.json`, `const.py`, `entry_config.py`, `repairs.py`, `store.DOMAINS` (`21` suffix check), `enumerate.py d12-installs`. |
| **Slice B (`pro`)** Physics, Optimizer, Solvers, Learners & Heat Curve | `README.md` (`## How it works`, `## Heat-curve control`, lines `895–950, 1091–1115`); `docs/how-it-works.md`; `docs/heat-curve.md`; `docs/ecl110.md`; `docs/configuration.md` (`## The hydronic layout catalog`, lines `1563–1622`) (~960 u) | `optimizer.py`, `dhw_lp.py`, `thermal_model.py`, `topology.py`, `heat_curve.py`, `hybrid_source.py`, `external_heat.py`, `room_record.py`, `slab_keep.py`, `pv.py`, `tariff.py`, `ledger.py`, `accuracy.py`, `drift.py`, `defrost.py`, `flow_lift.py`, `freq_control.py`, two-zone learner & zero-power solver behaviour. |
| **Slice C (`pro`)** Entities, Services, Diagnostics, Automations & Card | `README.md` (`## Entities`, `## Services`, `## Dashboard card`, lines `560–894, 979–1009`); `docs/configuration.md` (`## Services`, lines `1623–1848`); `docs/dashboard-card.md`; `docs/automations.md`; all 5 `blueprints/automation/*.yaml` (~1,120 u) | `sensor.py`, `binary_sensor.py`, `climate.py`, `button.py`, `switch.py`, `entity.py` (`extra_state_attributes`, `HVACMode`, `PRESET_*`), `services.yaml`, `services.py` (admin/response), `diagnostics.py` (`_VIEWS`, `TO_REDACT`), `notifier.py`, `www/heatpump-optimizer-card.js` (tabs incl. Savings scenario & AI Setup, `series.*`, `DEFAULTS`, editor, `localStorage`). |
| **Slice D (`pro`)** Architecture, Contributor Docs, Product Page, Diagrams & Screenshots | `docs/architecture.md`; `docs/CONTRIBUTING.md`; `ROADMAP.md`; `docs/index.html`; all `docs/img/{setup,card,model,readme}/*` alt-text/captions, `pages.json`, `mermaid_figures.json`, inline Mermaid diagrams (~460 u + visual/build checks) | `custom_components/heatpump_optimizer/` module inventory/line ratios/HA imports, `tools/site/build_docs.mjs`, `dev/audit/harnesses/d6_page_anchors.py`, `tests/structure.py`, `tests/run.sh`, `.github/workflows/*.yml`, `CLAUDE.md` fork/closure rules vs `CONTRIBUTING.md`. |
| **Fixer / Verifier (`pro`)** (serial after A–D) | Consolidates `audit-slice-{A,B,C,D}.tsv`; edits roster `files` + `docs/index.html`, `DISCLAIMER.md`, `ROADMAP.md`, `blueprints/`, `tests/closures.json` as needed | Arbitrates `check_one_home`, lands text + `supported_installs.json` + `tests/doc_claims.py` extensions + null controls, runs `./tests/derive_closures.sh --single tests/doc_claims.py`, executes full §6 gate, files any `CARRY_*`. |

### 3.4 Exact output schema for audit slices

Each audit slice returns a tab-separated ledger `audit-slice-<X>.tsv` (one row
per D6 unit verified under `tools/audit/text_ledger.py check --plant`, plus
`OMISSION` rows for code symbols absent from docs):

```tsv
slice	unit_id	file_line	claim_text	category	code_ref	proof_cmd	proof_result	status	proposed_fix
```

Allowed enums:
- `category`: `behaviour | default | formula_unit | entity | service | ui_path | screenshot | architecture | omission`
- `status`: `PASS | DRIFT | OMISSION | STALE_MENU | CARRY_PROD | CARRY_MEDIA`

A slice is incomplete unless `text_ledger.py check --plant` accepts its unit ledger
with zero skipped units and every non-`PASS` row supplies a concrete `code_ref`,
reproducible `proof_cmd`, and exact replacement or carry note in `proposed_fix`.

---

## 4. Alternatives (and why they lost)

1. **One monolithic `pro` audit agent across the whole corpus**: puts 4,215 D6
   units plus full code/JS cross-reading on one context (near `scopes.json`'s
   4,500-unit ceiling) and blends orthogonal specialties (MPC/solver algebra vs HA
   config flow DAG vs Lovelace JS card), degrading omission sensitivity.
2. **Whole-file partitioning (e.g. one agent for all of `docs/configuration.md`)**:
   forces one seat to audit setup UI, consolidated options menus, hydronic plant
   physics layouts, and service contracts across 1,433 units while duplicating
   domain lookups already needed for `README.md` (`check_one_home` coordination).
3. **Writing a standalone new test file under `tests/` or `tools/audit/` only**:
   a `tools/audit/` script is INERT and never gates CI (`prose_counts_census.py`),
   while a new `tests/*.py` file violates `tests/run.sh:497-505` unwired test checks
   and sits outside `R11-DOCS-TRUTH-AUDIT`'s `files` list; extending
   `tests/doc_claims.py` stays inside scope and enforces CI automatically.
4. **Auditing before upstream consolidation and screenshot groups merge**: creates
   throwaway review against superseded menu paths, pre-card-screenshot PNGs, and
   unlanded Round 11 options.

---

## 5. Sibling sites, D12 matrix & null controls

### Sibling discovery commands (run once at audit kickoff on settled `main`)

- Consolidated menu steps & option fields:
  `PYTHONPATH=tests/hastub:custom_components python3 tests/doc_claims.py --inventory --format json`
- Store suffixes & `QuarantiningStore` call sites:
  `rg -n "QuarantiningStore\(" custom_components/heatpump_optimizer/`
- Entity attribute / mode / preset sites:
  `rg -n "extra_state_attributes|_unrecorded_attributes|PRESET_|HVACMode" custom_components/heatpump_optimizer/`
- Card options, nested series & `localStorage`:
  `rg -n "DEFAULTS\s*=|series\.\w+|localStorage\." custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- D12 setup matrix truth:
  `PYTHONPATH=tests/hastub:custom_components python3 tools/audit/enumerate.py d12-installs --markdown`

### D12 setup matrix coverage

Slices A, B, and C jointly verify `dev/audit/config/supported_installs.json` and
its rendered summaries (`docs/setup.md`, `README.md`, `docs/index.html`,
`docs/how-it-works.md`, `docs/dashboard-card.md`) across every install combination
(`DHW` x `TwoZone` x `Flow/Valve/Buffer` x `Wood/RoomSource` x `Solar` x
`Tariff/Peak` x `Hybrid` x `AI Setup Assistant`), ensuring zero `"planned"` stubs
remain for shipped Round 11 features and no gated capability reads `"yes"` without
its required sensor/entity gate (`design/r11-docs-supported-installs`).

### Null controls (planted defects that MUST turn `tests/doc_claims.py` red)

1. **Pre-consolidation breadcrumb plant**: insert `"Advanced settings → Hot water"`
   into `docs/configuration.md` -> menu-DAG breadcrumb check refuses.
2. **Spelled-out wrong count plant**: keep `"thirteen files"` in `README.md:400`
   against 21 keys in `store.DOMAINS` -> spelled-count check refuses.
3. **Undocumented diagnostics/attribute plant**: add a synthetic key to
   `diagnostics.py`'s `_VIEWS` dict or `climate.py` `extra_state_attributes` in a
   scratch copy -> `--inventory-check` refuses.
4. **Undocumented card series / editor plant**: add `series.fake_metric` in a
   scratch copy of `www/heatpump-optimizer-card.js` -> card surface check refuses.
5. **Drifted table `steps` cell + skipped D6 unit plant**: mutate `0.5 steps` to
   `0.7 steps` in `docs/configuration.md` (`tests/doc_claims.py` fails) and omit
   one unit row from an audit ledger (`text_ledger.py check --plant` fails).

---

## 6. Evidence & verification plan

1. **Pre-flight at settled base**: Fixer builds `--inventory` and runs baseline
   `text_ledger.py units --dim D6`, emitting slice workpacks.
2. **Disjoint read-through (parallel)**: Slices A–D produce `audit-slice-{A,B,C,D}.tsv`
   and verify 100% unit completeness via `text_ledger.py check --plant`.
3. **Failing-first extension**: Consolidator plants all 5 §5 null controls into a
   scratch `tests/doc_claims.py` extension run, proving each fails before fixes.
4. **Apply fixes**: Update `README.md`, `docs/*.md`, `docs/index.html`,
   `DISCLAIMER.md`, `ROADMAP.md`, `blueprints/automation/*.yaml`,
   `dev/audit/config/supported_installs.json`, and `tests/doc_claims.py`; re-record
   `tests/closures.json` with `./tests/derive_closures.sh --single tests/doc_claims.py`.
5. **Final verification commands (all must exit `0`)**:
   - `PYTHONPATH=tests/hastub:custom_components python3 tests/doc_claims.py`
   - `PYTHONPATH=tests/hastub:custom_components python3 tests/doc_claims.py --inventory-check`
   - `PYTHONPATH=tests/hastub:custom_components python3 tests/entities.py`
   - `node tests/md_tables.mjs`
   - `git ls-files > "$TMPDIR/tree.txt" && node tools/site/build_docs.mjs --root . --tree "$TMPDIR/tree.txt" --out "$TMPDIR/site-out"`
   - `python3 dev/audit/harnesses/d6_page_anchors.py`
   - `node tests/card.mjs`
   - `python3 tests/closure.py check`

---

## 7. Hot files, serial position, closure/INERT & carries

- **Serial order**: runs last in Wave R11 DOCS after `R11-OPTIONS-FLOW-CONSOLIDATION`,
  `R11-DOCS-SCREENSHOTS`, `R11-DOCS-SCREENSHOTS-CARD`,
  `R11-OUTSIDE-WOOD-MASONRY-HEATER-P2`, `R11-OWNER-SCENARIO-SAVINGS`,
  `R11-D12-TWOZONE-LEARNER-P2`, and `R11-ZERO-POWER-BUILDS-T3` (plus transitive
  `R11-AI-SETUP-ASSISTANT-P2/-P3` and `R11-OUTSIDE-SOLAR-FORECAST-SENSOR`).
- **Hot files**: `README.md`, `docs/configuration.md`, `docs/setup.md`,
  `docs/dashboard-card.md`, `tests/doc_claims.py`,
  `dev/audit/config/supported_installs.json`, `tests/closures.json`.
- **Closure & structure impact**: zero production module edits (`dS +0.0000`,
  `tests/structure_budgets.json` unchanged, zero golden/claim file edits);
  `./tests/derive_closures.sh --single tests/doc_claims.py` keeps
  `tests/closures.json` exact if new checks open `diagnostics.py`, `store.py`,
  `climate.py`, `DISCLAIMER.md`, `ROADMAP.md`, or `blueprints/automation/*.yaml`.
- **Routed carry rules**:
  - `CARRY_O`: if `tests/entities.py:733` still hardcodes `("init", "advanced")`
    after `R11-OPTIONS-FLOW-CONSOLIDATION` merges, flag/route as explicit
    class-`O` owner-approved patch rather than expanding `R11-DOCS-TRUTH-AUDIT` silently.
  - `CARRY_MEDIA`: if Slice D proves any binary PNG in `docs/img/{setup,card,readme,model}/`
    renders stale UI/labels not refreshed by `R11-DOCS-SCREENSHOTS*`, capture exact
    diff + script command (`tests/card_browser.mjs` / `render_mermaid.mjs`) as a media carry.
  - `CARRY_PROD`: any genuine bug in `custom_components/` exposed by truthing is
    filed as a code carry and documented accurately as current behaviour until resolved.
