Fix review: merge 065f30a21f1ee004de97222ba20d73f585148d5f
bus-nonce: 5379d81c

Target: origin/handoff/r12-batch-v-docs-r3 (065f30a21f1ee004de97222ba20d73f585148d5f)
Base: f56d21dc9285bdf6217f16d701554e55a1bcba36 (prior handoff/r12-batch-v-docs-r2; blocked by origin/probe/rev-batch-v-docs-r2-eb57359a)
Merge base vs origin/main (5420958c86d800d4ef5b41aba8d931f875e7c0d2): b94d5b453d8fe8f802266602f403484c6741490f
Commits over f56d21dc92: 065f30a21f1ee004de97222ba20d73f585148d5f (3 files changed, 6 insertions(+), 6 deletions(-))
Round: 3

## Blocking findings

None. Both blocking findings from origin/probe/rev-batch-v-docs-r2-eb57359a are resolved:

1. `tests/entities.py:1258-1269` (`architecture.md's opening share of homeassistant importers is the tree's`): `docs/architecture.md:10` restores lowercase `fewer than half of the modules import the` (opening sentences measure 33 and 9 words). Both-ends check: `f56d21dc92` fails (`found=False`), `065f30a21f` passes (`found=True`; 147 package modules, 46 importing `homeassistant` at module level).
2. `tests/features_model.py:6620-6624` (`docs/heat-curve.md states NOT_HELD_RETRY_S as the retry interval, once per kind (W3)`): `docs/heat-curve.md:204` and `:269` restore `sent again only every 6 hours` (sentences measure 38 and 34 words). Both-ends check: `f56d21dc92` count `0` (fail), `065f30a21f` count `2` (`NOT_HELD_RETRY_S=21600`, `21600 // 3600 == 6`, pass).

## Resolved notes from r2

1. `docs/dashboard-card.md:615`: changed `50% to 99% scenario coverage` to `at least 50% and below 100% scenario coverage` (15 words), matching `row.scenario_coverage >= 0.5 && row.scenario_coverage < 1.0` in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:23282`.

## Notes

Note: prose-split-residual: carried unchanged from r2 (`docs/setup.md:111`, `docs/CONTRIBUTING.md:60`, entity/module lists at `README.md:615,624` and `docs/architecture.md:374`, image alt text at `docs/dashboard-card.md:157,183` and `docs/how-it-works.md:228`). Carry: handoff/r12-batch-v-docs-r3
Note: ledger-tally: carried unchanged from r2 (`LEDGER.md` reports `54` `, N steps` removals for `#4521`; diff removes `, N steps` on `55` lines). Carry: handoff/r12-batch-v-docs-r3
Note: check-coverage: 24 targeted `tests/doc_claims.py` subchecks ran (289 assertions, all passed); the remaining 32 subchecks (including `check_comment_length` and `check_supported_installs`) plus `tests/harness_headers.py`, `tests/class_ratchet.py`, and `tests/card_drift.mjs` were not re-run in r3 (diff touches only 6 lines across 3 markdown files). Carry: handoff/r12-batch-v-docs-r3

## Checks run at 065f30a21f1ee004de97222ba20d73f585148d5f

- `git merge-tree --write-tree --messages origin/main 065f30a21f1ee004de97222ba20d73f585148d5f`: rc=0 (tree `e63dfeaeb9bab689871a33f6cb316d726fc3c4ca`, auto-merged `tests/entities.py` and `tests/features_inputs.py`, 0 conflicts)
- `git diff b7c3b21b6ff176e73a2200c287aaaa81132fc006..065f30a21f1ee004de97222ba20d73f585148d5f -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md`: empty
- `node tests/md_tables.mjs`: rc=0 (`doc_files_checked=8`, `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0`)
- `node tools/policy/policy_lint.mjs --budgets`: rc=0
- `node tools/policy/brief_lint.mjs`: rc=0 (`TOTAL: 0 error(s) across 42 file(s)`)
- `node tools/policy/rules_sync.mjs --check`: rc=0 (`RULES-SYNC ok: every generated rule is the generated form of its source`)
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref 065f30a21f1ee004de97222ba20d73f585148d5f`: rc=0 (0 refused)
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-batch-v-docs-r3 --commits 065f30a21f1ee004de97222ba20d73f585148d5f --over f56d21dc9285bdf6217f16d701554e55a1bcba36 --strict`: rc=0
- `python3 -I tools/audit/seat/tmp_paths.py --check --ref 065f30a21f1ee004de97222ba20d73f585148d5f`: rc=0 (0 refused, 0 stale allow entries)
- `python3 tools/audit/classes/n_orphan_doc.py`: `RESULT orphan_doc=0`, rc=0
- `tests/entities.py` `docs/architecture.md` slice (`1207-1336`): 5/5 `ok` (`opening_share`, `module_map` 147/147, `ha_boundary` 46, `touchers` 0, `ha_free_remainder` 101); both-ends `opening_share`: `f56d21dc92` `False`, `065f30a21f` `True`
- `tests/features_model.py:6620-6624` (`NOT_HELD_RETRY_S` = 21600 s): both-ends count `f56d21dc92` `0` (fail), `065f30a21f` `2` (pass)
- `tests/doc_claims.py` targeted subchecks (24/24, 289 checks, rc=0): `check_prose_tree_counts`, `check_entity_prose`, `check_service_fields`, `check_option_labels`, `check_options_page_census`, `check_product_page`, `check_docs_subpages`, `check_unit_typography`, `check_private_mentions`, `check_docs_strings_residue`, `check_stateless`, `check_combi_dhw_split`, `check_mechanism_defaults`, `check_one_home`, `check_ha_free_imports`, `check_flow_text_claims`, `check_card_figures`, `check_named_elements`, `check_doc_wiring`, `check_figures`, `check_late_delta_claims`, `check_power_feedback_claims`, `check_readme_marketplace`, `check_surface_coverage`
- `tools/audit/text_ledger.py` sentence check on edited sentences: `docs/architecture.md` (33, 9 words), `docs/heat-curve.md` (38, 34 words), `docs/dashboard-card.md` (15 words); all <=40 words

RESULT verdict=merge sha=065f30a21f1ee004de97222ba20d73f585148d5f
RESULT blockers=0
RESULT notes=3
