# R11-DOCS-TRUTH-AUDIT — Round 11 Docs Truth & Zero-Omissions Audit (revise 2)

## 1. Scope, Predecessors & Ownership Guardrails

- **Group**: `R11-DOCS-TRUTH-AUDIT` (size `L`, Wave R11 closure).
- **Predecessors (`after`)**: `R11-OPTIONS-FLOW-CONSOLIDATION`, `R11-DOCS-SCREENSHOTS`, `R11-DOCS-SCREENSHOTS-CARD`, `R11-OUTSIDE-WOOD-MASONRY-HEATER-P2`, `R11-OWNER-SCENARIO-SAVINGS`, `R11-D12-TWOZONE-LEARNER-P2`, `R11-ZERO-POWER-BUILDS-T3`.
- **Authorized write scope (34 paths in `wave-r11-groups.json`)**:
  - Docs & root: `README.md`, `docs/setup.md`, `docs/configuration.md`, `docs/dashboard-card.md`, `docs/how-it-works.md`, `docs/heat-curve.md`, `docs/ecl110.md`, `docs/automations.md`, `docs/architecture.md`, `docs/CONTRIBUTING.md`, `docs/index.html`, `DISCLAIMER.md`, `ROADMAP.md`.
  - Blueprints & config: all 5 `blueprints/automation/*.yaml`, `dev/audit/config/supported_installs.json`.
  - Tests & closure: `tests/doc_claims.py`, `tests/entities.py`, `tests/closures.json` (regenerated solely via `./tests/derive_closures.sh --single tests/doc_claims.py`).
  - Predecessor screenshot-refresh carry (§7): `docs/img/card/{advisor,setup}-{dark,light}.png` and `docs/img/setup/{01-first-screen,02-optional-sensors,03-menu,04-quick-setup,05-prefill-offer,06-prefill-result,07-wizard-temperatures,08-setup-overview}.png`.
- **Hard prohibitions**: Zero edits to `@tvofi`-owned `tests/closure.py` (`.github/CODEOWNERS:183`), zero production-code edits under `custom_components/`, zero `VERSION`/`manifest.json`/`RELEASE_NOTES.md` edits, and zero edits to `docs/img/card/pages.json` (preserve capture bounds; escalate to orchestrator only if layout height shifts require `pages.json` admission).

## 2. Root Cause & Verified Baseline Findings

Docs truth drift has two causes: (a) stale or unverified prose/HTML/blueprint/image claims, and (b) code mechanisms outside `tests/doc_claims.py`'s 11 `_HOMES` classes (`:4492-4504`: `586` surfaces at `1e9800666`, `SURFACE_EXEMPT = 1`, `MECHANISM_DEFAULTS = 61` at `:5713`) never enforced by machine parity. Verified defects to fix and guard:

1. **`.storage/` file count & suffix omission (`README.md:400`, `tests/entities.py:1655-1699`)**:
   - `store.py:431` defines `21` per-entry `DOMAINS` (`f"{DOMAIN}_{entry_id}_{domain}"`), plus integration-wide `"scenario_offer"` at `store.py:771` (`PR #4298` `R11-OWNER-SCENARIO-SAVINGS`, instantiated via `_OFFER_STORE_KEY = f"{c.DOMAIN}_scenario_offer"` at `scenario_offer.py:33, 61` -> `22` total).
   - `PR #4298` adds `heatpump_optimizer_scenario_offer` at `README.md:413-418`, but `README.md:400` still reads `"in thirteen files"` and omits 8 per-entry suffixes (`debug`, `duty_switch`, `fault_log`, `notifier`, `off_restore`, `pump_duty`, `room_history`, `slab_state`), while `tests/entities.py:1655-1699` (`_removal_coord`, `_store_holders`, `_store_suffixes`, `_store_count_word`) hardcodes `6` holders (`13` suffixes) and `_store_count_word == "thirteen"`.
2. **Privacy-pattern omission (`const.py:14`)**: `PRIVATE_ENTITY_ID` covers `person|device_tracker|calendar`, while `README.md:1137` and `docs/dashboard-card.md:911` omit `device_tracker.*`.
3. **Blueprint options-path drift**: `blueprints/automation/notify_wood_cheaper_window.yaml:9-10` still mentions `"on the wood page"` instead of the consolidated Heating system and heat storage page.
4. **Numeric selector step semantics (`config_flow.py:694-722`)**: `_number` sets `NumberSelectorConfig["step"] = step if slider else "any"` while AST 3rd arg holds nominal step — docs for slider vs numeric box steps must match runtime.

## 3. Architecture of Fixes & Audit Slices

### 3.1 `INERT` / Closure Policy (Zero `tests/closure.py` Edits)
`tests/closure.py` marks `"docs/"` (`:310`) and `"ROADMAP.md"` (`:401`) as `INERT`. `INERT_EXCEPT` (`:619-1171`) admits `docs/*.md`, `docs/index.html` (`:814`), `DISCLAIMER.md` (`:886`), all 5 `blueprints/automation/*.yaml` (`:887-891`), `dev/audit/config/supported_installs.json` (`:630`), and 34 of 61 `docs/img/` files (`:804-868`); 27 `docs/img/` files (e.g. `docs/img/readme/banner.png`, `docs/img/setup/{02-optional-sensors,05-prefill-offer,06-prefill-result,07-wizard-temperatures}.png`, `chart-anatomy.svg`, `chart-dashed-lines.svg`, `hydronic-*.svg`, `*.mjs`) are absent from `INERT_EXCEPT`.
- **Keep `ROADMAP.md` and unlisted `docs/img/` assets strictly out of `tests/doc_claims.py`'s runtime file opens** (`open()`/`read_text()`/`CORPUS`). `tests/doc_claims.py` continues opening only `CORPUS` plus existing `INERT_EXCEPT` inputs (`docs/index.html`, `docs/img/card/pages.json`, `docs/img/readme/mermaid_figures.json`, blueprints, `DISCLAIMER.md`, `supported_installs.json`).
- Update `tests/closures.json` solely via `./tests/derive_closures.sh --single tests/doc_claims.py` and verify via `python3 tests/closure.py selftest` (never edit `tests/closure.py`; `tests/entities.py`'s existing 653-file closure already covers `README.md`, `store.py`, and all `custom_components/heatpump_optimizer/*.py` modules).
- Audit `ROADMAP.md` (`16` D6 units) and all 61 `docs/img/**` assets (`181` D6 units) inside **Slice D** via `tools/audit/text_ledger.py` + visual/browser inspection.

### 3.2 Targeted `.storage/` Parity & Non-`_HOMES` Mechanism Guards
1. **`.storage/` count & dual-pattern parity (`README.md:400` + `tests/entities.py:1655-1699`)**:
   - Update `README.md:400` to state exact numeric `len(store.DOMAINS)` on the `.storage/` line (e.g. `in 22 files under \`.storage/\`:` post-`PR #4298`), list all 21 per-entry `heatpump_optimizer_<entry id>_<domain>` bullets (adding accurate purposes for the 8 missing domains), and keep integration-wide `heatpump_optimizer_scenario_offer` (`README.md:413-418`, `scenario_offer.py:33, 61`).
   - Update `tests/entities.py:1655-1699` (NOT just `:733-761`) to derive expected suffixes from `store.DOMAINS`, verify `README.md` states numeric `in {len(store.DOMAINS)} files` (failing if `"thirteen"` remains), and enforce BOTH filename patterns: per-entry `<entry id>_<domain>` for `store.DOMAINS - {"scenario_offer"}` and integration-wide `heatpump_optimizer_scenario_offer`.
2. **Targeted `.storage/` count matching in `tests/doc_claims.py` (no global number-word rewrite)**:
   - **Forbidden**: global `\b(one|...|thirty|dozen)\b` word-to-digit preprocessing before `_PROSE_COUNT_SHAPES` (`tests/doc_claims.py:1245-1279`) / `prose_count_scan` (`:1370-1411`). Global rewriting falsely flags `docs/configuration.md:1635` (`"Eight services need an administrator:"`, admin-gated subset rather than total) and breaks `tools/audit/prose_counts_census.py:73` (`SEAM = re.compile(r"\b(\d{1,4})\s+([a-z][a-z-]*s)\b")`) span alignment.
   - **Fix**: leave `prose_count_scan` raw on `CORPUS` lines, add `"store_domains": len(store.DOMAINS)` to `tree_count_facts()` (`:1335-1367`), enforce numeric digits (`22 files under .storage/`) in `README.md:400`, and add one targeted `_PROSE_COUNT_SHAPES` pattern:
     `("the .storage file count", re.compile(r"\b(?P<n>\d+)\s+files\s+under\s+`?\.storage/`?"), (("n", "store_domains"),))`.
3. **Non-`_HOMES` inventories verified across slices & `tests/doc_claims.py`**:
   - `store.py` (`DOMAINS`), `const.py:14` (`PRIVATE_ENTITY_ID`), `services.py` (16 services, 8 `admin=True`), `config_flow.py:694-722` (`_number`), `blueprints/automation/*.yaml`, `dev/audit/config/supported_installs.json` (verify `PR #4304` cleared `"planned"`).
   - `diagnostics.py`: `AWAY_ENTITY_KEYS` (`:105`, 3), `TO_REDACT` (`:116`, 8), `_VIEWS` (`:405-424`, **`tuple` of 9 `(name, fn)` pairs**), `async_get_config_entry_diagnostics` (`:427-469`, 13 top-level keys).
   - `card_surface` (`§3.2 #2.6`): exact path `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` — anchor strictly on `DEFAULTS` (`:4869`, 7 keys), `SERIES_DEFS` (`:4911-5120`, 12 keys already matching `docs/dashboard-card.md:1134-1145, 1160`; never regex `series\.\w+`), `localStorage` keys (`storageKey` `:11963`, `storageKeyLegacy` `:11971`, `FEEDBACK_DISMISS_KEY` `:13240`), `tab(...)` views (`:14242-14246`: `plan`, `setup`, `savings`, `advisor`, `health`), `EDITOR_CURRENCIES` (`:19397`, 9 codes), and `HeatpumpOptimizerCardEditor._schema()` (`:19420`).

### 3.3 Bounded Slice Plan (`scopes.json` `max_units = 4500`; total = `4,396` D6 units)
Split large files (`README.md` `645` units, `docs/configuration.md` `1,433` units) cleanly by line ranges (re-index boundaries on merged HEAD with zero line gaps):
- **Slice A**: `README.md` (`1-559`, `951-978`, `1010-1090`, `1116-1244`), `docs/configuration.md` (`1-1562`, `1849-1856`), `dev/audit/config/supported_installs.json`.
- **Slice B**: `README.md` (`895-950`, `1091-1115`), `docs/configuration.md` (`1563-1622`), `docs/setup.md` (`182`), `docs/dashboard-card.md` (`519`), `docs/automations.md` (`49`), 5 `blueprints/automation/*.yaml` (`203`), `DISCLAIMER.md` (`53`).
- **Slice C**: `README.md` (`560-894`, `979-1009`), `docs/configuration.md` (`1623-1848`), `docs/how-it-works.md` (`632`), `docs/heat-curve.md` (`139`), `docs/ecl110.md` (`4`).
- **Slice D (`537` D6 units)**: `docs/architecture.md` (`88`), `docs/CONTRIBUTING.md` (`50`), `ROADMAP.md` (`16`), `docs/index.html` (`202`), all 61 `docs/img/**` assets (`181`, incl. §7 PNGs).

### 3.4 Exact Ledger & Omission Formats (Scratch Only, Never Committed)
- `audit-slice-<X>-claims.tsv` uses exact `tools/audit/text_ledger.py:39` header:
  `unit	line	kind	command	result	verdict	truth`
  (`kind`: `claim | no-claim`; `verdict`: `true | false | stale | unverifiable` for claims, `-` for `no-claim`).
- Union `audit-slice-{a,b,c}-claims.tsv` on section-split `README.md` and `docs/configuration.md` before `python3 tools/audit/text_ledger.py check --dim D6 --plant <file>...`; run `--plant` directly on whole-file slices.
- Companion `audit-slice-<X>-omissions.tsv` (`class	id	code_ref	proof_cmd	status	proposed_fix`) checks all `tests/doc_claims.py --surfaces` entries + §3.2 #3 non-`_HOMES` inventories (`D7`: `documented | exempt_reason | must_document`).

## 4. Alignment with `design/r11-options-flow-consolidation` (`199df2d1f7`)

- Predecessor `199df2d1f7:204-205, 227-228` **already updates** `tests/doc_claims.py:2406-2412` (`check_option_labels`) and `tests/entities.py:733-761` (`_page_labels`) from `("init", "advanced")` to the consolidated options-flow tree (`7` `init` entries + Level-2/3 submenus, expanding `option_page` with `P2` AI assistant). Preserve both tests; audit prose, blueprints, and PNGs to match the consolidated hierarchy.

## 5. Negative Controls (Scratch Copies Only)

Before trusting audit harnesses, test 3 isolated scratch perturbations (zero repo edits) and verify `exit != 0`:
1. Plant a false count claim in scratch `README.md` -> `tests/doc_claims.py` / `text_ledger.py check` fails.
2. Delete a documented option/entity row in scratch `docs/configuration.md` -> `_HOMES` surface parity in `tests/doc_claims.py` fails.
3. Append a synthetic 10th `(name, fn)` pair to `_VIEWS` (`tuple` of 9 `(name, fn)` pairs at `diagnostics.py:405-424`) in a scratch copy -> diagnostics coverage check fails.

## 6. Pre-Flight & Final Verification Gate

1. **Pre-flight on merged HEAD (before slicing)**:
   - Run `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py --surfaces` and `python3 tools/audit/text_ledger.py units --dim D6` to capture exact post-predecessor `_HOMES` and D6 counts. (Do **not** invoke `--inventory-check` in Step 1 — it does not exist on `1e9800666`; gate any newly added `--inventory-check` flag behind §5/§6 scratch null controls.)
   - Run direct source inventory checks across the §3.2 #3 mechanisms (`store.DOMAINS`, `diagnostics._VIEWS` tuple, `const.PRIVATE_ENTITY_ID`, `services.py`, `config_flow._number`, `heatpump-optimizer-card.js`, blueprints, `supported_installs.json`).
2. **Final gate after edits & closure regeneration**:
   - `node tests/md_tables.mjs`
   - Built HTML + anchor harness (`ecl110.html` is a `"moved"` redirect stub checked by `check_docs_subpages` `MOVED_PAGES` and fails `d6_page_anchors.py:57` if passed via `"$TMPDIR/site-out"/*.html`, so expand built non-moved outputs from `docs-manifest.json`):
     ```bash
     node tools/docs/build_docs.mjs --out "$TMPDIR/site-out"
     mapfile -t BUILT_PAGES < <(jq -r --arg d "$TMPDIR/site-out" '.built[].out | "\($d)/\(.)"' "$TMPDIR/site-out/docs-manifest.json")
     python3 dev/audit/harnesses/d6_page_anchors.py docs/index.html "${BUILT_PAGES[@]}"
     ```
   - `python3 tools/audit/prose_counts_census.py`
   - `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py`
   - Targeted `tests/entities.py` verification covering `:1655-1699` (store parity) and `:733-761` (`_page_labels`)
   - `./tests/derive_closures.sh --single tests/doc_claims.py` && `python3 tests/closure.py selftest` (never bare `closure.py check` without `--in-dir`)
   - `GATE_SCOPE=auto ./tests/prepr.sh` && `python3 -I tools/audit/seat/ref_privacy.py body-lines <file>`

## 7. Screenshot-Refresh Carry (`199df2d1f7:228`)

- Per orchestrator ruling, `199df2d1f7`'s screenshot-refresh carry lands directly in `R11-DOCS-TRUTH-AUDIT` (no separate `CARRY_MEDIA` group):
  - `docs/img/card/{advisor,setup}-{dark,light}.png` (audit & recapture against live card UI via `tests/card_browser.mjs`, preserving `docs/img/card/pages.json` capture bounds).
  - `docs/img/setup/{01-first-screen,02-optional-sensors,03-menu,04-quick-setup,05-prefill-offer,06-prefill-result,07-wizard-temperatures,08-setup-overview}.png` (audit & recapture stale setup/options wizard frames against post-consolidation HA UI in Slice D).
