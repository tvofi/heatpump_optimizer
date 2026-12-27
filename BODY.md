Comments-only early slice for Wave-26 R12-TEXT-comments-tests across the 18 files in the group that have zero overlap with open pull requests (#4871, #4945, #4947, #4951/Batch H, #4952/D2 v11.3.3). It aligns comments and docstrings with current code at merge base df1b732a1bc45d6b2878ac481414872bb517ddec and splits sentences over 40 words in tests/layout.py. No production code, test assertions, VERSION, manifest.json, RELEASE_NOTES.md, or *_budgets.json files are changed. Refs #4384, #4393, #4394, #4395, #4527.

Edited files (18; comments and docstrings only):
- tests/assistant.py (D5-s8-09)
- tests/card_browser.mjs (D5-s8-08, D5-k2-4, D5-k2-5) [CODEOWNERS]
- tests/closure.py (D5-s8-02, D5-k2-5, D5-k2-6, D5-k2-7, D5-k2-8) [CODEOWNERS]
- tests/derive_closures.sh (D5-s8-07) [CODEOWNERS]
- tests/harness_headers.py (D5-k3-149)
- tests/hastub/homeassistant/config_entries.py (D5-k3-138)
- tests/hastub/homeassistant/exceptions.py (D5-k3-137)
- tests/hastub/homeassistant/helpers/update_coordinator.py (D5-k3-142)
- tests/lane_skip.py (D5-k3-148) [CODEOWNERS]
- tests/layout.py (D5-k3-160) [CODEOWNERS]
- tests/mutation_table.py (D5-s8-05, D5-k3-157) [CODEOWNERS]
- tests/nightly_ha.py (D5-s9-02, D5-k3-154)
- tests/run.sh (D5-s8-06, D5-k3-166) [CODEOWNERS]
- tests/solar_alignment.py (D5-k3-170)
- tools/audit/classes/n_leaf_imports_solver.py (D5-s5-11)
- tools/audit/classes/n_solve_recompute.py (D5-s5-13)
- tools/audit/classes/n_stale_step_actuation.py (D5-s5-14)
- tools/audit/classes/p2_fact_twice.py (D5-s5-03)

Verifier-rejected statements left untouched:
- tests/mutation_table.py (failing_count): "is a refusal, not a verdict" (not confirmed by D5 verifier; historical kill count restored by judge-c was updated to state measurement time).
- tests/run.sh (gate_lock comment): "in closures.json's recordings" (not confirmed by D5 verifier).

Deferred to post-merge tail:
- R12-TEXT-card (1 file): custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js overlaps #4947 and #4951 (Batch H). Carry: R12-TEXT-card
- R12-TEXT-comments-tests overlapping files (10 files): tests/features.py (#4871, #4945, #4947, #4951, #4952), tests/card.mjs (#4947, #4951), tests/config_flow_steps.py (#4951), tests/doc_claims.py (#4945, #4951), tests/entities.py (#4945, #4947, #4951, #4952), tests/plants.py (#4871, #4951, #4952), tests/guard_pins.py (#4871, #4947, #4951, #4952), tests/golden.py (#4871, #4952), tests/finite_boundary.py (#4945, #4951), tests/rolling.py (#4945). Carry: R12-TEXT-comments-tests
- Extra files cited in #4384, #4393, #4394, and #4395 outside the roster group files list remain untouched for the post-merge tail. Carry: R12-TEXT-comments-tests

Note: seven edited files match .github/CODEOWNERS and require owner approving review.

## Head

9082a648a824056fe85ec1137d9201488145f425

## Mutation proof

Each comment edit maps to a verified statement checked against origin/main (df1b732a1bc45d6b2878ac481414872bb517ddec). An AST comparison stripping docstrings across all 15 Python files and non-comment line equality across the 2 shell scripts and 1 JS file confirmed zero executable changes. Syntax checks (py_compile, node --check, bash -n), tests/structure.py (STRUCTURE RATCHET PASSED), node tools/policy/policy_lint.mjs (0 errors across 58 policy files), node tools/policy/brief_lint.mjs (all fixtures passed), tests/layout.py --guard --base origin/main (0 refusals), ref_privacy.py --check (0 refused), and tmp_paths.py --check (0 refused) passed. Reverting the edits restores the stale references (for example async_on_load, 2025.2.0 floor, tools/audit/w5-partition/coverage_tree.sh, and _publish_ecl110) and over-40-word sentences in tests/layout.py.

## Null control

On unmodified origin/main (df1b732a1bc45d6b2878ac481414872bb517ddec), the targeted comments carried the stale statements recorded in #4384, #4393, #4394, #4395, D5-s5-03/11/13/14, D5-s8-02/05/06/07/08/09, and D5-s9-02 (for example hacs.json declares 2025.6.0 while hastub docstrings named 2025.2.0, card_browser.mjs stated four REQUIRED selectors while REQUIRED holds five, and nightly_ha.py named _publish_ecl110 which no production module defines).

## Figures

none

## Red checks

none

## Forward-carry

- custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js overlaps #4947 and #4951 (Batch H). Carry: R12-TEXT-card
- The 10 overlapping test files listed above and extra issue files outside the roster group files list remain for the post-merge tail. Carry: R12-TEXT-comments-tests

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
