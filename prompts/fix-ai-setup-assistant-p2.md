## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r11-ai-setup-assistant-p2 model=pro
- Role/Topic: `fixer` / `r11-ai-setup-assistant-p2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r11-ai-setup-assistant-p2`, `refs/heads/handoff-body/r11-ai-setup-assistant-p2`

---

# Cloud Fixer Brief: `R11-AI-SETUP-ASSISTANT-P2` (Part 2: Shared Core + Design C Copy/Paste Assistant, Review Flow, Actions, Card Setup Tab, Disclaimers & Docs)

You are the **Fixer** (`dev/governance/roles/fixer.md`) for **`R11-AI-SETUP-ASSISTANT-P2`**, executing **Part 2** of the approved AI Setup Assistant design (`origin/design/r11-ai-setup-assistant` at `c2f7dd7b69eaf092becf8ea31334ce0e237398c5`, `Design review: approve` at `origin/design-verdict/r11-ai-setup-assistant` `4ff78a55a01b9a6b6fad7888215a70794d6eb9ec`).

## Mandatory First Reads
Before writing any code, fetch and read in full:
1. `CLAUDE.md` and `dev/governance/roles/fixer.md`
2. `git show origin/design/r11-ai-setup-assistant:design.md` (`c2f7dd7b69eaf092becf8ea31334ce0e237398c5`)
3. `git show origin/design-verdict/r11-ai-setup-assistant:verdict.md` (`4ff78a55a01b9a6b6fad7888215a70794d6eb9ec`)
4. `git show origin/study/ai-setup-assistant:STUDY.md` (`7e2ab38f31`, sections 3, 5, 8)
5. `git show 6c144025f8a133b7da92805306946a22d2fdd83a` (`PR #4271`, Part 1: `_SAVES` page save table in `config_flow.py`) and `git show cf026a6036ad478fb278d07a6069dfb5e679d285` (`PR #4256`, `R11-OUTSIDE-SETTINGS-FIND` index module).

## Workspace & Base
- Create an isolated detached worktree from current `origin/main` in your own unique scratch directory (e.g. `/tmp/wt-r11-ai-setup-assistant-p2-$$`).
- Install merge drivers in your worktree (`python3 tests/env_drift.py --install-merge-driver` and `python3 tests/ledger_merge.py --install-merge-driver` if present).
- Verify git identity is `hpo-fixer <70032254+tvofi@users.noreply.github.com>` (never push a PR directly; push handoff refs via `bus.sh`).

## Scope of Part 2 (Core + Design C; Design A `ai_task` is Part 3 `R11-AI-SETUP-ASSISTANT-P3`)
Part 1 (`#4271`) landed `_SAVES` (`_registry_save`, `_thermal_save`, `_preset_save`) in `custom_components/heatpump_optimizer/config_flow.py` and deferred the pure core module because `tests/structure.py` enforces `dead_top_level_symbols == 0`. Part 2 delivers the deferred pure core **and** Design C (copy/paste export-import) end-to-end so every symbol has a live production caller:

1. **Registry suggestible mark (`config_flow.py`)**:
   - `_F` gains `suggest: bool = False`.
   - Mark the exact rows listed in `design.md` section 3 (`hot_water_tank`, `hot_water_pumps`, `building`, `thermal_model`, `thermal_model_zones`, `tuning`, `building_preset`, `solar_pv`, `learning`, `learning_features`) and keep comfort/hot-water temperatures (R2), plant-shape, nameplate, money (`compressor_replacement_cost` unmarked!), protective, entity/text/location, `_ByHass`, and `_Computed` rows unmarked.
   - Add the registry assertion failing on any marked row whose widget is `_ByHass`, whose default is `_Computed`, or whose key is in `TWO_ZONE_FIELDS` without the zone gate.

2. **Pure Core (`custom_components/heatpump_optimizer/assistant.py`)**:
   - Imports neither `homeassistant` nor `config_flow` nor coordinator/service/actuator paths; everything passed in.
   - **Catalog**: filters the `R11-OUTSIDE-SETTINGS-FIND` index entries + registry rows to marked number/boolean/closed-select widgets whose page gate holds (`dhw_enabled_from_config`, `two_zone_from_config`, stored `pv_enabled`, stored `dhw_combi_tank_enabled`, wood `when`), writing **no new plant predicate** (class P2).
   - **Shape guard**: bound predicate `config -> (dhw_on, two_zones, buffer_is_store, combi_tank_active, wood_on)` using `ThermalParameters.from_config` and `wood_furnace_on`. Refuses individual items or joint accepted set that flips the 5-tuple with class `changes-plant-shape` (at parse, staging, and review render).
   - **Brief path table**: one literal allow-list table (`config` via `_in_force` stored keys only — never `_page_schema` or `_Computed` defaults; `shape`; `roles` booleans only, never entity IDs; `plan`; `inputs` `len(stale_inputs)` only; `learning` scalars; `last_diagnosis` plain numeric fields of `DiagnosisReport` in `payload.py`: `predicted`, `actual`, `residual`, `unexplained`). Assert 8 kB brief cap and 12 kB brief+prompt cap. Setup brief uses questionnaire schema only (no HA state; `topology_layout`, valve, PV not proposable).
   - **Answer parser & validator**: `hpo-suggest/1`, max 12 items (`key`, `value`, `reason`), refuses unknown/non-catalog/wrong-type/out-of-range/off-step-grid values (never clamps or rounds; finite-boundary P1 safe), strips markdown/URLs and caps `reason` at 200 chars.

3. **Flow Glue & Review (`custom_components/heatpump_optimizer/assistant_flow.py` + `config_flow.py`)**:
   - Two mixin classes inherited by `ConfigFlow` / `HeatPumpOptimizerOptionsFlow` (check `tests/structure.py` budgets in `config_flow.py` — pay for any added lines in `config_flow.py` so `class_excess_loc` / `module_excess_loc` and all `structure_budgets.json` metrics do not rise, or re-record down if improved with reason in commit message; check `tools/audit/archscore/score.py --diff` does not worsen!).
   - **Options flow**: advanced menu page (submit 1: disclaimer, prompt+brief in code block, paste field for C; submit 2: review).
   - **Review step**: groups kept values by owning page in `_OPTION_PAGES` order, constructs each page submit **as stored** (`_page_rows` stored values, `_DYNAMIC` questionnaire expanded as `_page_schema`, no defaults) overlaid with kept values, runs `_SAVES[page]` sequentially against updated stored config, prepares **all** pages before writing anything (any error re-renders review on that field and writes nothing), then writes once via `_save_or_menu`. Equal-to-stored values omitted; empty review writes nothing. Address verdict carry `valve-flow-curve-row` cleanly.
   - **Staging slot**: one per entry in `hass.data`, single-use, 5-minute expiry, dropped on unload/expiry/first read, popped by `async_step_init` -> opens review showing staged-from-dashboard title/first line and timestamp (pin all 4 staging facts from `design.md` section 3).
   - **First-time setup**: `finish_setup` entry for C pre-filling `quick_setup` as suggested values with `derive` computing numbers as today.

4. **Read-Only Admin Actions (`services.py`, `services.yaml`, `icons.json`, `strings.json`, 6 `translations/*.json`)**:
   - `export_tuning_brief` and `suggest_settings` (Design C `answer` text + `stage` flag), both `async_register_admin_service` with `SupportsResponse.ONLY`, writing no option/entity/store. Note: `services.py` is loaded in HA event loop — **never use blocking `importlib.import_module` inside async paths** if avoidable, or ensure top-level pure imports so `nightly_ha.py` passes cleanly!

5. **Lovelace Card Setup Tab (`custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`)**:
   - Admin-only setup tab section: disclaimer, "show what is sent" preview (`export_tuning_brief`), paste box, validated proposal table (`suggest_settings`), Apply button (`suggest_settings` with `stage: true` + `haLink` to entry settings instructing user to press Configure within 5 minutes). All strings in card `STRINGS` table across all 6 languages (`en`, `fi`, `sv`, `de`, `da`, `nb`).

6. **Disclaimers & Docs (`README.md`, `docs/setup.md`, `docs/configuration.md`, `strings.json`, 6 `translations/*.json`)**:
   - Three disclaimer statements (suggestions may be wrong; user reviews every change; what leaves device and to whom for C copy/paste) + explicit R2 note that comfort and hot-water temperatures are never proposed.
   - Cited minimum model capability guidance for C (and context-size / JSON note, labeled as cited estimates per carry).

## Failing-First Tests, Gates & Predictions (Mandatory Before Handoff!)
1. **Failing-first test script `tests/assistant.py`** covering:
   - Hand-edit equality across owning pages & D12 cells (including derived thermal key with `building_preset_enabled=True` disarming preset, `building` wood flag, mapped entity slots preserved, multi-page atomic prepare-before-write refusal).
   - Shape guard + unmark controls (with registry-copy controls killing unmark and guard separately).
   - Privacy planted-value test (full-precision `hass.config` coordinates with no stored solar point, entry name, entity IDs in slots and `input_problems`, friendly name in `problem_messages` — absent by substring and by numeric rounding down to 2 decimals) + null control 7 (removing a path-table row drops that leaf).
   - Complete D12 matrix rows (`design.md` section 5), null controls 1–6, never-suggestible row dump assertion, size caps (8 kB / 12 kB), reason sanitizing, zero log/diagnostics leakage, and the 4 cross-admin 5-min staging slot facts.
2. **Existing test suites & sibling walkers**:
   - Update & pass: `tests/config_flow_steps.py`, `tests/entities.py` (translations, service count, `services.yaml`, `EG-B3`, module classification!), `tests/doc_claims.py` (`README.md` bullet + 40-word comment ratchet `tests/comment_ratchet.py --base origin/main`), `tests/nightly_ha.py` (resubmit tuple / options walk — run `tests/nightly_ha.py` if HA venv available or verify zero blocking imports & step walk!), `node tests/card.mjs`, `node tests/card_drift.mjs`, `node tests/card_browser.mjs` (if playwright available).
   - Record new `tests/assistant.py` closure with `./tests/derive_closures.sh --single tests/assistant.py` (or `--single` syntax supported by `tests/derive_closures.sh` — check `head -40 tests/derive_closures.sh` first!) and run `python3 tools/pr/ci_predict.py --base origin/main` (using `--apply-inert` if needed). Check `tests/ci_budgets.json` if script-run count moves (reason in commit message).
   - Claim expected `tests/golden/config_flow.json` drift in `tests/golden/claimed_drift.txt` (`GOLDEN_MODE=drift python3 tests/golden.py`) and card drift in `tests/golden/card_claimed_drift.txt`, verifying `python3 tests/env_drift.py --claims-only origin/main`.
3. **Architecture, Structure & Mutation Proof**:
   - `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (zero unapproved budget raises!).
   - `python3 tools/audit/archscore/score.py --diff origin/main...HEAD` -> verify `dS >= 0` (must NOT worsen architecture score!). Check `python3 tests/arch_instrument.py` if present so no unlisted cross-module entrypoints fail `tests / arch-instrument`.
   - Check out `dev/audit/rounds/round4/D6/` if dirtied by any gate script (`git status --porcelain`).
   - Run vacuous-probe / `mutant_run.py --probe` LINE_REVERT proofs on changed production files and `python3 tests/mutation_table.py --pin-killed --base origin/main` (only if scoped fast, or list added sites accurately under `## Unpinned sites` for `mutation-autofix`).
   - Validate PR body with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` and `node tools/policy/brief_lint.mjs`. Every `## Friction` / `## Forward-carry` bullet MUST end with a valid `Carry: dismissed: <reason>` or `Carry: R11-AI-SETUP-ASSISTANT-P3`.

## Handoff Delivery
Push your frozen branch head and PR body ref via `tools/audit/seat/bus.sh` (or direct git push of `HEAD:refs/heads/handoff/r11-ai-setup-assistant-p2` and `BODY.md` commit to `refs/heads/handoff-body/r11-ai-setup-assistant-p2`, verified against `tools/audit/seat/ref_privacy.py`), and report both SHAs in `status/fix-ai-setup-assistant-p2.json`!
