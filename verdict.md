Fix review: blocked f56d21dc9285bdf6217f16d701554e55a1bcba36 test-regression: prose-split commit f56d21dc92 breaks pinned doc checks in tests/entities.py:1258 and tests/features_model.py:6620
bus-nonce: eb57359a

Target: origin/handoff/r12-batch-v-docs-r2 (f56d21dc9285bdf6217f16d701554e55a1bcba36)
Base: b7c3b21b6ff176e73a2200c287aaaa81132fc006
Ledger: origin/probe/text-verify-docs-r2-60879a48:LEDGER.md (b7884cb581344bb08849ef50592ac1af11026c60)
Merge base vs origin/main (8eb4a0f4f7608feb81ee015a876dcdebb7dad08f): b94d5b453d8fe8f802266602f403484c6741490f
Commits: 55d3dce9e807d7f02e2fb914f96f9fd35bfa3cba (factual/reverted fixes), f56d21dc9285bdf6217f16d701554e55a1bcba36 (>40-word prose splits, #4379)
Round: 2

## Blocking findings

1. `tests/entities.py:1258-1269` (`architecture.md's opening share of homeassistant importers is the tree's`): `f56d21dc92` split the opening sentence at `docs/architecture.md:10`, changing `fewer than half of the modules import the` to `Fewer than half of the modules import the`. The test uses a case-sensitive regex (`r"fewer than half of the modules import the\s+`homeassistant` package at module level"`). Both-ends check: `b7c3b21b6f` matches (`True`), `55d3dce9e8` matches (`True`), `f56d21dc92` fails (`False`; `opening sentence found=False; the package holds 147 modules, 46 of them importing homeassistant at module level`).
2. `tests/features_model.py:6620-6624` (`docs/heat-curve.md states NOT_HELD_RETRY_S as the retry interval, once per kind (W3)`): `f56d21dc92` rewrote both occurrences of `"sent again only every 6 hours"` in `docs/heat-curve.md` (lines 204 and 269) to `"resent only every 6 hours"`. The test requires `_w3_doc.count("sent again only every 6 hours") == 2` (`NOT_HELD_RETRY_S // 3600 == 6`). Both-ends check: `b7c3b21b6f` count `2`, `55d3dce9e8` count `2`, `f56d21dc92` count `0`.

## Notes

Note: doc-accuracy: `docs/dashboard-card.md:615` changed `"at least 50% but not all of its settled hours"` to `"50% to 99% scenario coverage"`, while `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:23282` gates the partial badge on `row.scenario_coverage >= 0.5 && row.scenario_coverage < 1.0`. Carry: handoff/r12-batch-v-docs-r2
Note: prose-split-residual: `text_ledger.py` sentence splitting still reports one 42-word sentence at `docs/setup.md:111` (`[8] Where wood is configured...`) and two 51-52-word sentences at `docs/CONTRIBUTING.md:60` (plus entity/module lists at `README.md:615,624` and `docs/architecture.md:374`, and image alt text at `docs/dashboard-card.md:157,183` and `docs/how-it-works.md:228`). Carry: handoff/r12-batch-v-docs-r2
Note: ledger-tally: `LEDGER.md` reports `54` box-field `, N steps` removals for `#4521`; `git diff -U0 55d3dce9e8^ 55d3dce9e8 -- docs/configuration.md` removes `, N steps` on `55` lines (net 55; 21 `, N steps` lines remain). Carry: handoff/r12-batch-v-docs-r2
Note: check-coverage: in `tests/doc_claims.py`, 52 of 55 subchecks passed (`check_surface_coverage` printed all 3 `ok` lines before a 20 s per-check timeout; `check_comment_length` timed out at 20 s; `check_supported_installs` was not run to completion, though no `docs/setup.md` table rows changed). `tests/harness_headers.py` (30 s timeout), `tests/class_ratchet.py` (30 s timeout), and `tests/card_drift.mjs` (missing `/tmp/plandata-100fc8d45729.json`) did not complete here. Carry: handoff/r12-batch-v-docs-r2

## Checks run at f56d21dc9285bdf6217f16d701554e55a1bcba36

- `git merge-tree --write-tree --messages origin/main f56d21dc9285bdf6217f16d701554e55a1bcba36`: rc=0 (tree `78317e9d2f51b0865fcb3703f80dbc8678ccc32d`, auto-merged `tests/features_inputs.py`, 0 conflicts)
- `git diff b7c3b21b6f..f56d21dc92 -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md`: empty
- `node tools/policy/policy_lint.mjs --budgets`: rc=0
- `node tools/policy/brief_lint.mjs`: rc=0
- `node tools/policy/rules_sync.mjs --check`: rc=0 (`RULES-SYNC ok: every generated rule is the generated form of its source`)
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref f56d21dc9285bdf6217f16d701554e55a1bcba36`: rc=0 (0 refused)
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-batch-v-docs-r2 --commits f56d21dc9285bdf6217f16d701554e55a1bcba36 --over b7c3b21b6ff176e73a2200c287aaaa81132fc006 --strict`: rc=0
- `python3 -I tools/audit/seat/tmp_paths.py --check --ref f56d21dc9285bdf6217f16d701554e55a1bcba36`: rc=0 (0 refused, 0 stale allow entries)
- `python3 tools/audit/classes/n_orphan_doc.py`: `RESULT orphan_doc=0`
- `node tests/md_tables.mjs`: rc=0 (`doc_files_checked=8`, `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0`)
- `tests/doc_claims.py` subchecks (20 s per-check cap): 52/55 passed (including `check_product_page`, `check_docs_subpages`, `check_prose_tree_counts`, `check_entity_prose`, `check_service_fields`, `check_option_labels`, `check_options_page_census`, `check_power_feedback_claims`, `check_late_delta_claims`, `check_docs_strings_residue`, `check_stateless`, `check_combi_dhw_split`, `check_mechanism_defaults`, `check_one_home`, `check_readme_marketplace`); 3 skipped/incomplete (`check_surface_coverage` printed 3/3 `ok` before timeout, `check_comment_length`, `check_supported_installs`)
- `tests/entities.py` `docs/architecture.md` slice (`1207-1336`): FAIL `architecture.md's opening share of homeassistant importers is the tree's` (module map 147/147, HA boundary 46, function-level touchers, HA-free remainder 101 all `ok`)
- `tests/entities.py` targeted regex checks (`README.md`, `docs/automations.md`, `docs/configuration.md`, `docs/architecture.md` counts/blueprints/wood_cheaper notes): ok
- `tests/features_model.py:6620-6624` regex check (`NOT_HELD_RETRY_S`): FAIL (`count=0`, requires `2`)
- `tests/features_actuation.py:7478-7489`, `tests/manual_plan.py:2036-2049`, `tests/features.py:75509-75520` targeted checks: ok
- `git diff --stat b94d5b453d 55d3dce9e8 -- README.md docs/architecture.md docs/configuration.md docs/index.html`: confirms `55d3dce9e8` restored `b94d5b453d` while preserving the two `batch-r-r4` combi-tank ceiling notes and `lockstep.py`/`zone_solver.py`, plus `Rain sensitivity` 2 mm/h (`thermal_model.py:3164-3166`), `zone_learning.py`, and MQTT offset vs legacy JSON topic (`heat_curve.py:298-319`). Verified `pump_arbiter.py:807-813`, `supply_hold.py:261-302`, `services.py:800-849`, `const.py:1070`, `coordinator.py:4006`, `payload.py:933-940` against head text.

RESULT verdict=blocked sha=f56d21dc9285bdf6217f16d701554e55a1bcba36 class=test-regression
RESULT blockers=2
RESULT notes=4
