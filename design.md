# R11-DOCS-TRUTH-AUDIT — Round 11 Docs Truth & Zero-Omissions Audit (revise 3)

- **Baselines verified**: target base `origin/main` `39bab0c3f` (post-`PR #4304`; also verified against `664f09055`, which changes only `tools/audit/seat/*`, `tests/closures.json`, and `dev/programme/delivery/4300.md`), verdict `design-verdict/r11-docs-truth-audit` `b292f51c03`, roster `origin/handoff/audit-r11-roster` `5f699382ef`, predecessor `design/r11-options-flow-consolidation` rev 2 `9a1dd03326` (approved `9d9c4b8f8c`; rev 1 `199df2d1f7`), and `PR #4298` (`origin/fix/r11-owner-scenario-savings` `2cd1d7868d` / `origin/handoff/r11-owner-scenario-savings` `aceeff81a`).

## 1. Scope, Predecessors & Ownership Guardrails

- **Group**: `R11-DOCS-TRUTH-AUDIT` (`size: L`, Wave R11 closure).
- **Predecessors (`after`)**: `R11-OPTIONS-FLOW-CONSOLIDATION`, `R11-DOCS-SCREENSHOTS`, `R11-DOCS-SCREENSHOTS-CARD`, `R11-OUTSIDE-WOOD-MASONRY-HEATER-P2`, `R11-OWNER-SCENARIO-SAVINGS`, `R11-D12-TWOZONE-LEARNER-P2`, `R11-ZERO-POWER-BUILDS-T3`.
- **Owned files (37 paths)**:
  - Docs & root (13): `README.md`, `docs/setup.md`, `docs/configuration.md`, `docs/dashboard-card.md`, `docs/how-it-works.md`, `docs/heat-curve.md`, `docs/ecl110.md`, `docs/automations.md`, `docs/architecture.md`, `docs/CONTRIBUTING.md`, `docs/index.html`, `DISCLAIMER.md`, `ROADMAP.md`.
  - Blueprints & audit config (6): `blueprints/automation/charge_ev_from_grid_headroom.yaml`, `blueprints/automation/economy_mode_on_price_peak.yaml`, `blueprints/automation/notifications.yaml`, `blueprints/automation/notify_on_manual_plan.yaml`, `blueprints/automation/notify_wood_cheaper_window.yaml`, `dev/audit/config/supported_installs.json`.
  - Tests, D6 register & closure (6): `tests/doc_claims.py`, `tests/entities.py`, `tests/closures.json` (regenerated solely via `tests/derive_closures.sh --single tests/doc_claims.py`), `dev/audit/rounds/round4/D6/claims.py`, `dev/audit/rounds/round4/D6/claims.json`, `dev/audit/rounds/round4/D6/claims.md`. All three `D6` claim files are already in `tests/harness_headers.py`'s `459`-file closure in `tests/closures.json` (`dev/audit/rounds/round4/D6/claims.json` is also in `tests/entities.py`'s `653`-file closure), requiring zero `tests/closure.py` edits. *(At `5f699382ef`, `dev/programme/rosters/wave-r11-groups.json` still lists 34 paths; `decision: orchestrator` ensures `dev/audit/rounds/round4/D6/claims.{py,json,md}` are in `R11-DOCS-TRUTH-AUDIT.files` before fixer dispatch, matching `R11-OPTIONS-FLOW-CONSOLIDATION`.)*
  - Screenshot carry (12, §7): `docs/img/card/advisor-dark.png`, `docs/img/card/advisor-light.png`, `docs/img/card/setup-dark.png`, `docs/img/card/setup-light.png`, `docs/img/setup/01-first-screen.png`, `docs/img/setup/02-optional-sensors.png`, `docs/img/setup/03-menu.png`, `docs/img/setup/04-quick-setup.png`, `docs/img/setup/05-prefill-offer.png`, `docs/img/setup/06-prefill-result.png`, `docs/img/setup/07-wizard-temperatures.png`, `docs/img/setup/08-setup-overview.png`.
- **Hard prohibitions**: Zero edits to `@tvofi`-owned `tests/closure.py` (`.github/CODEOWNERS:183`), zero production edits under `custom_components/`, zero `VERSION`/`manifest.json`/`RELEASE_NOTES.md` edits, and zero edits to `docs/img/card/pages.json` (preserve `width`/`height` and DOM `structure` hash; escalate to orchestrator only if layout shifts require `pages.json` admission).

## 2. Owning Seam & Verified Baseline Findings (`39bab0c3f` / `664f09055`)

**Owning seam**: `tests/doc_claims.py` (user-doc truth & surface parity), `tests/entities.py` (`_page_labels` and `.storage` census), `dev/audit/rounds/round4/D6/claims.py` (D6 generator + `claims.json`/`claims.md`), plus the 19 user-doc/blueprint/config files and 12 carried PNGs. Production modules under `custom_components/` stay read-only. `tests/doc_claims.py --surfaces` prints `588` rows across 11 `_HOMES` classes (`:4492-4504`), `1` `SURFACE_EXEMPT` (`:4506-4509`), and `61` `MECHANISM_DEFAULTS` (`:5713-5775`). Verified defects to fix and guard:

1. **Store file count, omitted suffixes & `D6` register (`README.md:400-417`, `tests/entities.py:1655-1699`, `dev/audit/rounds/round4/D6/claims.py:586-591, 1036-1049`)**:
   - `custom_components/heatpump_optimizer/store.py:431` defines `21` per-entry `DOMAINS` (`f"{DOMAIN}_{entry_id}_{domain}"`): 13 listed in `README.md:403-415` plus `8` omitted (`debug` `custom_components/heatpump_optimizer/debugger.py:135`, `duty_switch` `custom_components/heatpump_optimizer/duty_switch.py:545`, `fault_log` `custom_components/heatpump_optimizer/fault_log.py:300`, `notifier` `custom_components/heatpump_optimizer/notifier.py:279`, `off_restore` `custom_components/heatpump_optimizer/off_restore.py:206`, `pump_duty` `custom_components/heatpump_optimizer/arbiter_record.py:163`, `room_history` `custom_components/heatpump_optimizer/room_record.py:58`, `slab_state` `custom_components/heatpump_optimizer/slab_keep.py:64`).
   - `PR #4298` (`2cd1d7868d`) adds `"scenario_offer"` at `2cd1d7868d:custom_components/heatpump_optimizer/store.py:771` (`_OFFER_STORE_KEY = f"{c.DOMAIN}_scenario_offer"` at `2cd1d7868d:custom_components/heatpump_optimizer/scenario_offer.py:33, 61` — integration-wide, not per-entry) and adds `heatpump_optimizer_scenario_offer` prose at `2cd1d7868d:README.md:416-418`, plus updates `2cd1d7868d:dev/audit/rounds/round4/D6/claims.py:54-55` (`config_defaults_compared=102`, `config_ranges_compared=109`) and `claims.json`/`claims.md`, yielding `22` total `.storage` files (`21` per-entry + `1` integration-wide).
   - Even after `PR #4298`, `README.md:400-401` reads `"in thirteen files"` (wrapped before `"under .storage/"`), `tests/entities.py:1655-1699` scans only 6 holders (`13` suffixes) and `_store_count_word == "thirteen"`, and `dev/audit/rounds/round4/D6/claims.py:1036-1049` scans only 5 legacy modules (`_STORE_SRC`), asserts `_readme_stores == _store_suffixes` (`C82`), and indexes `_NUM_WORD[_readme_count]` (`C83`, `:586-591` maps only `"one"`..`"twenty"` -> `KeyError: '22'` once `README.md:400` writes `22`), failing `tests/run.sh:832` (`tests/harness_headers.py:137-150` `dirty_registers`) and `tools/pr/prepr.sh:386-428` (`claims_reg_line`).
2. **Privacy-pattern omission (`custom_components/heatpump_optimizer/const.py:14`)**: `PRIVATE_ENTITY_ID` covers `person|device_tracker|calendar`, while `README.md:1137` and `docs/dashboard-card.md:911` omit `device_tracker.*`.
3. **Blueprint options-path drift**: `blueprints/automation/notify_wood_cheaper_window.yaml:9-10` still states `"on the wood page"` instead of the consolidated submenu path from `9a1dd03326`.
4. **Numeric selector step semantics (`custom_components/heatpump_optimizer/config_flow.py:694-722`)**: `_number` sets `NumberSelectorConfig["step"] = step if slider else "any"` while AST 3rd arg holds nominal step; docs for slider vs numeric box steps must match runtime.

## 3. Architecture of Fixes & Audit Slices

### 3.1 `INERT` / Closure Policy (Zero `tests/closure.py` Edits)
`tests/closure.py` marks `"docs/"` (`:310`) and `"ROADMAP.md"` (`:401`) as `INERT`. `INERT_EXCEPT` (`:619-1171`) admits `docs/*.md`, `docs/index.html` (`:814`), `DISCLAIMER.md` (`:886`), all 5 `blueprints/automation/*.yaml` (`:887-891`), `dev/audit/config/supported_installs.json` (`:630`), and `34` of `61` `docs/img/` files (`:804-868`); `27` `docs/img/` files (e.g. `docs/img/readme/banner.png`, `docs/img/setup/{02-optional-sensors,05-prefill-offer,06-prefill-result,07-wizard-temperatures}.png`, `chart-anatomy.svg`, `chart-dashed-lines.svg`, `hydronic-*.svg`, `*.mjs`) remain `INERT`.
- Keep `ROADMAP.md` and the 27 unlisted `docs/img/` assets strictly out of `tests/doc_claims.py`'s runtime opens (`open()`/`read_text()`/`CORPUS`). Keep `store` imports within `custom_components/heatpump_optimizer/store.py`, already in the closures of `tests/doc_claims.py` (`332` files), `tests/entities.py` (`653` files), and `tests/harness_headers.py` (`459` files).
- Regenerate `tests/closures.json` solely via `tests/derive_closures.sh --single tests/doc_claims.py` and run `python3 tests/closure.py selftest` (expect `:4817`'s `lane_request() == 3` assertion to pass on 3+-vCPU CI runners even if a 2-vCPU VM reports `117/118`). Audit `ROADMAP.md` (`16` units) and all 61 `docs/img/` files (`180` units) in **Slice D** via `tools/audit/text_ledger.py` and visual/browser inspection.

### 3.2 Targeted `.storage` Parity, `D6` Register, and Non-`_HOMES` Guards
1. **`README.md:400-417` unwrapped `.storage` sentence & suffix list**:
   - **Keep `"learners and ledgers in 22 files under .storage/"` (with `.storage` backticked in Markdown as `in 22 files under .storage/`) UNWRAPPED on a single line at `README.md:400`** (`101` chars total on that line). `prose_count_scan` (`tests/doc_claims.py:1391`) scans per single line (`text.splitlines()`), so wrapping between `files` and `under` leaves `_PROSE_COUNT_SHAPES` unmatched (`unread`) and breaks §5 #1's negative control.
   - Clarify `21` per-entry files (`heatpump_optimizer_<entry id>_<domain>`) plus `1` integration-wide `heatpump_optimizer_scenario_offer` file on `:401-402` (never calling `scenario_offer` per-entry), and list accurate purposes for all `21` per-entry suffixes (adding the `8` omitted domains) plus `heatpump_optimizer_scenario_offer` (`PR #4298`).
2. **`tests/entities.py:1655-1699` dual `.storage` parity**:
   - Import `store` from `heatpump_optimizer`, derive `_per_entry_domains = set(store.DOMAINS) - {"scenario_offer"}` (`21`), compare `_listed_per_entry == _per_entry_domains` via `heatpump_optimizer_<entry id>_(\w+)`, enforce `bool(_re.search(r"\bheatpump_optimizer_scenario_offer\b", _removal_text)) == ("scenario_offer" in store.DOMAINS)`, and assert `f"in {len(store.DOMAINS)} files" in _removal_text` (retiring `_store_count_word`'s word fallback so `"thirteen"` fails).
3. **`dev/audit/rounds/round4/D6/claims.py:586-591, 1036-1049`, `claims.json`, `claims.md`**:
   - Replace `_STORE_SRC` (`:1036-1043`) with `from heatpump_optimizer import store` (`store.DOMAINS`: `21` per-entry + `"scenario_offer"` integration-wide = `22` post-`#4298`).
   - Update `C82` to check both `heatpump_optimizer_<entry id>_([a-z_]+)` against `store.DOMAINS - {"scenario_offer"}` and `re.search(r"\bheatpump_optimizer_scenario_offer\b", README)` against `"scenario_offer" in store.DOMAINS` (rewording `C82`'s claim label to `"the integration keeps its learners and ledgers in ... files under .storage/, named"`).
   - Update `C83` (`:1045, 1048-1049`) to parse digits (`int(_readme_count) if _readme_count.isdigit() else _NUM_WORD[_readme_count]`) against `len(store.DOMAINS)` while keeping `_NUM_WORD` (`:586-591`) for `C28` (updated by `9a1dd03326`). Regenerate `dev/audit/rounds/round4/D6/claims.json` and `dev/audit/rounds/round4/D6/claims.md` after all `after` merges land so `claims_false=0` and `tests/harness_headers.py:137-150` `dirty_registers()` passes.
4. **`tests/doc_claims.py:1245-1279, 1335-1367, 1430-1432` targeted `.storage` shape**:
   - **Alternative rejected**: global `\b(one|...|thirty|dozen)\b` word-to-digit preprocessing before `prose_count_scan` (`:1370-1411`), which falsely flags `docs/configuration.md:1634` (`"Eight services need an administrator:"`, admin-gated subset of 16) and breaks `tools/audit/prose_counts_census.py:73` (`SEAM`) span alignment.
   - **Fix**: leave `prose_count_scan` raw per line, add `"store_domains": len(store.DOMAINS)` in `tree_count_facts()` (`:1335-1367`), add `"store_domains"` to `tree_wide` at `tests/doc_claims.py:1430-1432`, and add one `_PROSE_COUNT_SHAPES` entry: `("the .storage file count", re.compile(r"\b(?P<n>\d+)\s+files\s+under\s+`?\.storage/`?"), (("n", "store_domains"),))`.
5. **Non-`_HOMES` inventories verified against code**: `store.py` (`DOMAINS`), `custom_components/heatpump_optimizer/const.py:14` (`PRIVATE_ENTITY_ID`), `custom_components/heatpump_optimizer/services.py` (`16` services, `8` `admin=True`), `custom_components/heatpump_optimizer/config_flow.py:694-722` (`_number`), `blueprints/automation/*.yaml`, `dev/audit/config/supported_installs.json`; `custom_components/heatpump_optimizer/diagnostics.py` (`AWAY_ENTITY_KEYS` `:105` 3, `TO_REDACT` `:116` 8, `_VIEWS` `:405-424` `tuple` of 9 `(name, fn)` pairs, `async_get_config_entry_diagnostics` `:427-469` 13 top-level keys); `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`DEFAULTS` `:4869-4898` 7 keys, `SERIES_DEFS` `:4911-5137` 12 keys matching `docs/dashboard-card.md:1134-1145, 1160` — never regex `series\.\w+`, `storageKey` `:11963`, `storageKeyLegacy` `:11971`, `FEEDBACK_DISMISS_KEY` `:13240`, `tab(...)` views `:14242-14246`, `EDITOR_CURRENCIES` `:19397` 9 codes, `HeatpumpOptimizerCardEditor._schema()` `:19420`).

### 3.3 Bounded Slice Plan (`dev/audit/config/scopes.json:537` `max_units = 4500`; total at `39bab0c3f` = `4,397` D6 units)
Contiguous line splits on `README.md` (`1,243` lines, `645` units) and `docs/configuration.md` (`1,854` lines, `1,433` units), re-sliced after all `after` merges land:
- **Slice A**: `README.md` (`1-559`, `951-978`, `1010-1090`, `1116-1243`), `docs/configuration.md` (`1-1561`, `1848-1854`), `dev/audit/config/supported_installs.json`.
- **Slice B**: `README.md` (`895-950`, `1091-1115`), `docs/configuration.md` (`1562-1621`), `docs/setup.md` (`184`), `docs/dashboard-card.md` (`519`), `docs/automations.md` (`49`), 5 `blueprints/automation/*.yaml` (`203`), `DISCLAIMER.md` (`53`).
- **Slice C**: `README.md` (`560-894`, `979-1009`), `docs/configuration.md` (`1622-1847`), `docs/how-it-works.md` (`632`), `docs/heat-curve.md` (`139`), `docs/ecl110.md` (`4`).
- **Slice D (`536` D6 units)**: `docs/architecture.md` (`88`), `docs/CONTRIBUTING.md` (`50`), `ROADMAP.md` (`16`), `docs/index.html` (`202`), all `61` `docs/img/` files (`180`, incl. §7 PNGs).

### 3.4 Exact Ledger & Omission Commands (Scratch Only, Never Committed)
- `audit-slice-<X>-claims.tsv` header (`tools/audit/text_ledger.py:39`): `unit	line	kind	command	result	verdict	truth` (`kind`: `claim | no-claim`; `verdict`: `true | false | stale | unverifiable`, `-` for `no-claim`).
- Enumerate with explicit `FILE...` arguments (never bare `--dim D6`):
  ```bash
  mapfile -t IMG_FILES < <(git ls-files docs/img)
  python3 tools/audit/text_ledger.py units --dim D6 README.md docs/setup.md docs/configuration.md docs/dashboard-card.md docs/how-it-works.md docs/heat-curve.md docs/ecl110.md docs/automations.md docs/architecture.md docs/CONTRIBUTING.md docs/index.html DISCLAIMER.md ROADMAP.md blueprints/automation/*.yaml "${IMG_FILES[@]}"
  ```
- Union `audit-slice-{a,b,c}-claims.tsv` for split `README.md`/`docs/configuration.md`, then pass mandatory `<LEDGER.tsv>` before `<file>...`; put `--plant` **before `<LEDGER.tsv>`** (or after `<file>...` — `tools/audit/text_ledger.py:454` defines `args` with `nargs="*"`, so placing `--plant` between `<LEDGER.tsv>` and `<file>...` despite `:6`'s docstring exits `2` with `unrecognized arguments`):
  `python3 tools/audit/text_ledger.py check --dim D6 --plant <LEDGER.tsv> <file>...`
- Companion scratch `audit-slice-<X>-omissions.tsv` (`class	id	code_ref	proof_cmd	status	proposed_fix`) checks all `tests/doc_claims.py --surfaces` entries + §3.2 #5 non-`_HOMES` inventories (`documented | exempt_reason | must_document`).

## 4. Alignment with `design/r11-options-flow-consolidation` (`9a1dd03326`) & `PR #4298` (`2cd1d7868d`)

Predecessor rev 2 `9a1dd03326:208-216` (approved `9d9c4b8f8c`) already updates `tests/doc_claims.py:2406-2412` (`check_option_labels`), `tests/entities.py:733-761` (`_page_labels`), and `dev/audit/rounds/round4/D6/claims.py:561-606` (`C26`–`C29`) for the 3-level options tree (`7` `init` entries + `9` `_OPTION_MENUS`, `29` `_OPTION_PAGES`). Preserve those test updates; audit all prose, `blueprints/automation/notify_wood_cheaper_window.yaml:9-10`, and PNGs to match. Re-slice line ranges and regenerate `D6` claims after `R11-OPTIONS-FLOW-CONSOLIDATION` and `PR #4298` (`2cd1d7868d` — `2cd1d7868d:README.md:416-418`, `2cd1d7868d:custom_components/heatpump_optimizer/store.py:771`, `2cd1d7868d:dev/audit/rounds/round4/D6/claims.py:54-55`) merge onto `main`.

## 5. Negative Controls (Scratch Copies Only, Zero Repo Edits)

Verify `exit != 0` before trusting harnesses:
1. Plant `"in 99 files under .storage/"` (with `.storage` backticked in Markdown) on `:400` of scratch `README.md` -> `tests/doc_claims.py` (`check_prose_tree_counts`) and `tests/entities.py` fail; `tools/audit/text_ledger.py check --dim D6 --plant <LEDGER.tsv> <file>...` verifies unrowed planted-sentence detection.
2. Delete a documented option/entity row in scratch `docs/configuration.md` -> `_HOMES` surface parity (`tests/doc_claims.py:4820`) fails.
3. Append a synthetic 10th `(name, fn)` pair to `_VIEWS` (`custom_components/heatpump_optimizer/diagnostics.py:405-424`) in scratch -> diagnostics coverage check fails.

## 6. Pre-Flight, Final Gate & Mutation Targets

1. **Pre-flight on merged `HEAD`**: run `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py --surfaces`, the explicit `FILE...` `tools/audit/text_ledger.py units --dim D6 ...` invocation from §3.4, and direct source inventory checks across §3.2 #5.
2. **Final gate after edits, `dev/audit/rounds/round4/D6/claims.json` / `dev/audit/rounds/round4/D6/claims.md` regeneration, & closure refresh**:
   - `node tests/md_tables.mjs`
   - Built HTML + anchor check (`ecl110.html` is a `MOVED` redirect stub checked by `tools/site/build_docs.mjs` and fails `dev/audit/harnesses/d6_page_anchors.py:57` if passed via `*.html`, so expand the built manifest's `.built[].out`):
     ```bash
     git ls-files > "$TMPDIR/tree.txt"
     node tools/site/build_docs.mjs --root . --tree "$TMPDIR/tree.txt" --out "$TMPDIR/site-out"
     mapfile -t BUILT_PAGES < <(jq -r --arg d "$TMPDIR/site-out" '.built[].out | "\($d)/\(.)"' "$TMPDIR/site-out/docs-manifest.json")
     python3 dev/audit/harnesses/d6_page_anchors.py docs/index.html "${BUILT_PAGES[@]}"
     ```
   - Advisory census (`tools/audit/prose_counts_census.py:20` is evidence, not an exit-0 gate): run `python3 tools/audit/prose_counts_census.py` and verify `unread` is empty and `"files"` is absent from `REFUSED` (pre-existing `refused=16`, `dead=2` sit outside `R11-DOCS-TRUTH-AUDIT.files` and exit `1`).
   - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` (`claims_false=0`; commit updated `dev/audit/rounds/round4/D6/claims.json` and `dev/audit/rounds/round4/D6/claims.md`)
   - `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py`
   - `PYTHONPATH=tests/hastub python3 tests/entities.py` (`:1655-1699` `.storage` parity and `:733-761` `_page_labels`)
   - `PYTHONPATH=tests/hastub:custom_components:tests python3 tests/harness_headers.py` (`dirty_registers()` clean and `EXPECTED RESULT` parity)
   - `PYTHONPATH=tests/hastub python3 tests/structure.py`
   - `tests/derive_closures.sh --single tests/doc_claims.py && python3 tests/closure.py selftest` (never bare `closure.py check` without `--in-dir`; `lane_request()` `:4817` passes on 3+-vCPU CI runners)
   - `GATE_SCOPE=auto ./tests/run.sh` && `PREPR_SKIP_CLOSURES=1 ./tools/pr/prepr.sh <abs-body.md>` && `python3 -I tools/audit/seat/ref_privacy.py body-lines <file>` && `python3 -I tools/audit/seat/ref_privacy.py guard`
3. **Mutation proof targets (`fixer.md` step 2)**: `_PROSE_COUNT_SHAPES` `.storage` regex + `tree_wide` `"store_domains"` in `tests/doc_claims.py`, dual `.storage` parity + numeric count check in `tests/entities.py:1655-1699`, and `C82`/`C83` `store.DOMAINS` + digit checks in `dev/audit/rounds/round4/D6/claims.py:1036-1049`.

## 7. Hot Files, Serial Position & Screenshot-Refresh Carry (`9a1dd03326:239`)

- **Serial position**: strictly after all 7 `after` predecessors merge, and before `R11-CLOSEOUT-BRANCH-CLEANUP`.
- **Hot files**: all 37 paths in §1 (`README.md`, `docs/*.md`, `docs/index.html`, `DISCLAIMER.md`, `ROADMAP.md`, all 5 `blueprints/automation/*.yaml`, `dev/audit/config/supported_installs.json`, `tests/doc_claims.py`, `tests/entities.py`, `tests/closures.json`, `dev/audit/rounds/round4/D6/claims.py`, `dev/audit/rounds/round4/D6/claims.json`, `dev/audit/rounds/round4/D6/claims.md`, and the 12 carried PNGs).
- **Screenshot carry (`9a1dd03326:239`)**:
  - `docs/img/card/{advisor,setup}-{dark,light}.png`: audit & recapture via `tests/card_browser.mjs` (`HPO_PAGES_OUT=...`), preserving BOTH `width`/`height` AND DOM `structure` hash against `docs/img/card/pages.json` (`tests/doc_claims.py:4288-4306`, `tests/card_browser.mjs:1090, 1110-1149`; `R11-DOCS-SCREENSHOTS-CARD` boundary).
  - `docs/img/setup/{01-first-screen,02-optional-sensors,03-menu,04-quick-setup,05-prefill-offer,06-prefill-result,07-wizard-temperatures,08-setup-overview}.png`: audit & recapture stale frames against post-consolidation HA UI in Slice D.
