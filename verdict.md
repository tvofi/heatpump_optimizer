Design review: approve 9a1dd033265a4daae294763e93e1144b6b85051f

- **Group**: `R11-OPTIONS-FLOW-CONSOLIDATION` (`size: L`, revision round 2)
- **Reviewed at**:
  - Design ref `refs/heads/design/r11-options-flow-consolidation`: `9a1dd033265a4daae294763e93e1144b6b85051f` (over Round 1 `199df2d1f759d0ab312178d93c76f945e403b0f3` / Round 1 verdict `9bc58304517bec51f73aa2b8213770496d0e02bb`)
  - Base `origin/main`: `664f09055c030a56d4cea1d1dba7bde55e1c4a27`
  - Roster `origin/handoff/audit-r11-roster`: `5f699382ef69646afe4625bffc79f2e489f4c8b2`
  - Predecessor `PR #4298`: `origin/fix/r11-owner-scenario-savings` (`2cd1d7868d14daa2092847b1e0ebcaaf4226c976`) / `origin/design/r11-owner-scenario-savings` (`5823e8b747`)
  - Seat tokens: not reported by harness

## Verified Round 2 review points

1. **`R11-OWNER-SCENARIO-SAVINGS` (`PR #4298`) integration and menu hierarchy (Round 1 Point 1 / Focus 1)**:
   - Total `_OPTION_PAGES = 29` (`27` on `origin/main` + `scenario_savings` from `#4298` + `P2`/`P3` `<ai_assistant>`), with `27` editable pages and `2` read-only (`_OPTION_FIELDS = 258` across `22` steps on `origin/main`).
   - Top-level `init` menu has `7 <= 7` entries (`menu_overview_setup`, `find_setting`, `menu_comfort_hot_water`, `menu_savings_energy`, `menu_heating_building`, `menu_sensors`, `menu_learning_system`), organizing `9` submenus (`_OPTION_MENUS`) with Level-2/Level-3 parent `Back` navigation (`async_step_back` reading `cur_step["step_id"]`).
   - `scenario_savings` sits under `menu_savings_energy` with all 8 `CONF_SCENARIO_*` fields mapped. `strings.json` and all 6 `translations/*.json` files preserve `#4298` `scenario_savings` titles (e.g., `de`: `"Szenario-Einsparung"`). Because `#4298` `scenario_offer.run_options_scenario_step` calls `flow._page("scenario_savings", ...)`, passing `step_id` from `_page` to `_save_or_menu` integrates without editing `scenario_offer.py`.
   - `tests/config_flow_steps.py` (`options_menus` + `:10165`, `:10242`), doc page counts (`29`, `27 editable + 2 read-only`, and `docs/configuration.md` `after_save` count), and §7 `after` / revalidation against `#4298` are covered.

2. **`dev/audit/rounds/round4/D6/claims.{py,json,md}` and `tests/harness_headers.py` (Focus 2)**:
   - `dev/audit/rounds/round4/D6/claims.py:561-606` (`C26`–`C29`, `_opt_step` walk replacing `STRINGS["options"]["step"]["advanced"]`) and regenerated `claims.json` / `claims.md` (keeping `dirty_registers` clean for `tests/harness_headers.py` `run_always`) are accurately included in §5, §6, and §7 hot files.

3. **Complete §5 assertion/doc inventory, structure budgets, and leaf-page exclusions (Round 1 Points 2–3 / Focus 3)**:
   - §5 covers `tests/doc_claims.py:750, 763, 1364-1365, 1444, 2406-2412, 2481, 5056-5072, 5201`, `tests/card.mjs:4077, 4165-4181, 4778-4783, 15105-15140`, `tests/config_flow_steps.py:5086, 5635, 7225, 7283, 7432, 7550, 7862, 7988, 8039, 8326, 8343, 9786, 9817, 9855, 9989-10004`, `tests/entities.py:733-761, 1292-1301, 8133-8163, 11368-11385, 16628-16642, 20188-20208, 20590`, `tests/features.py:15599-15601, 15657-15661`, `tests/golden.py:1277-1281`, `tests/nightly_ha.py:1038-1042, 1249-1251, 1906-1931`, `docs/setup.md`, `docs/configuration.md`, `docs/architecture.md:123`, `docs/dashboard-card.md:797, 810, 951-952`, `docs/heat-curve.md:107-108`, `docs/how-it-works.md:789-790, 1267-1268`, `docs/index.html:566`, and `README.md:514-519, 548, 724, 953-960`.
   - Hosting `Menu` (`_M`), `BACK_STEP`, `BACK_LABEL`, and menu/back helpers in `custom_components/heatpump_optimizer/settings_index.py` (261 LOC, 2 `.const` imports) keeps `config_flow.py` and `HeatPumpOptimizerOptionsFlow` `<= 0` net LOC with zero `tests/structure_budgets.json` raises (`tests/structure.py` on `origin/main` `664f09055`: `STRUCTURE RATCHET PASSED`, `module_excess_loc=21576`, `class_excess_loc=16599`, `dead_methods=0`). `async_step_menu_*` and `async_step_back` match `HA_CONVENTION_METHOD_PREFIXES = ("async_step_",)` (`dead_methods=0`).
   - `"back"` and `_OPTION_MENUS` are excluded from leaf-page checks (`menu_title_mismatches` skips `"back"` when `options.step.back` has no `title`).

## Decisions needed

None. Round 1 `decision: orchestrator` is resolved on `origin/handoff/audit-r11-roster` (`5f699382ef69646afe4625bffc79f2e489f4c8b2`), which includes `R11-OWNER-SCENARIO-SAVINGS` in `after` and all 32 expanded `files`.

## Notes for the fixer

- Update `options.step.init.description` in `custom_components/heatpump_optimizer/strings.json` (`:631`) and all 6 `custom_components/heatpump_optimizer/translations/*.json` files (still mentioning `Advanced settings` or translated equivalents) alongside removing `options.step.advanced` across all 7 files. Carry: R11-OPTIONS-FLOW-CONSOLIDATION (item 1)
- Account for line shifts on `origin/main` (`664f09055`) from merged `#4304`: `docs/setup.md:182-183, 313-315, 326-327` and `docs/configuration.md:203, 306-350, 422-424, 516, 1399-1400`. Preserve the exact `"the 29 options pages"` phrase in `docs/configuration.md:9` and `docs/setup.md:313` for the `tests/doc_claims.py:1508` null control; keep `### <Page title>` level-3 headings for all 29 leaves and page labels in column 1 of summary table(s) under `## Changing settings later` (or update `tests/entities.py:754`) so `tests/doc_claims.py:4685, 4714, 2434` and `tests/entities.py:754` pass; revalidate `tests/config_flow_steps.py:2954, 2967` shifts after `#4295`/`#4301`; and avoid adding new test-script imports (e.g., have `tests/doc_claims.py` walk `en.json` directly rather than importing `settings_index`) so `tests/closures.json` stays untouched. Carry: R11-OPTIONS-FLOW-CONSOLIDATION (item 2)
- Removing `options.step.advanced` drops `option:advanced` from `tools/audit/seat/plan_audit.py:283-284` `behaviour_inventory`; declare `--allow option:advanced` in closeout / PR notes so `plan_audit.py compare` accepts the owner-directed replacement of `advanced` with the 9 `menu_*` submenus. Carry: R11-OPTIONS-FLOW-CONSOLIDATION (item 3)
