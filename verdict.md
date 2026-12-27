Fix review: merge 9082a648a824056fe85ec1137d9201488145f425

Round 1 adversarial review of `refs/heads/handoff/r12-text-card-and-comments-tests` (`R12-TEXT-comments-tests` wave-26 early-disjoint comment-only slice) at `9082a648a824056fe85ec1137d9201488145f425`, body `304fd019e015145b5fb3db9295dca6ac5c7b7ec3:BODY.md`, against `origin/main` `df1b732a1bc45d6b2878ac481414872bb517ddec` (merge base `df1b732a1bc45d6b2878ac481414872bb517ddec`).

## Scope and AST/syntax verification

- Diff stat (`git diff origin/main...9082a648a824056fe85ec1137d9201488145f425 --stat`): 18 files changed (`156 insertions(+), 203 deletions(-)`), matching the 18 comment/docstring files listed in `BODY.md`.
- Protected files untouched vs `origin/main`: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, and `dev/governance/roles/` all have empty diffs.
- AST identity (docstrings stripped) over all 15 `.py` files vs `origin/main`: PASS (15/15 identical).
- Non-comment line identity over the 2 `.sh` files (`tests/derive_closures.sh`, `tests/run.sh`) and 1 `.mjs` file (`tests/card_browser.mjs`) vs `origin/main`: PASS (3/3 identical).
- Syntax checks: `python -m py_compile` on all 15 `.py` files (PASS), `node --check tests/card_browser.mjs` (PASS), `bash -n tests/run.sh tests/derive_closures.sh` (PASS).

## Verifier-rejected statements, word limits, and factual spot-checks

- Verifier-rejected statements untouched:
  - `tests/mutation_table.py`: `'is a refusal, not a verdict'` preserved (PASS).
  - `tests/run.sh`: `"in closures.json's recordings"` preserved (PASS).
- Word-count checks: `tests/layout.py` contains 0 added/modified sentences over 40 words. Across all 18 files, 1 sentence in `tools/audit/classes/n_stale_step_actuation.py` exceeds 40 words (52 words, shortened from 55 words on `origin/main`; see Note below).
- Code-fact spot-checks against the tree at `9082a648a824`: `hacs.json` declares `2025.6.0` and `manifest.json` carries no HA floor; `custom_components/heatpump_optimizer/__init__.py` uses `entry.async_on_unload(...)`; `custom_components/heatpump_optimizer/coordinator.py` calls `heat_curve.publish(...)`; `tests/card_browser.mjs` `REQUIRED` holds 5 selectors; `tests/mutation_ledger/killed_by` holds 10,718 files (4,373 naming `tests/features.py`); `mutation_table.inventory()` holds 11,746 sites; `closure.select(["custom_components/heatpump_optimizer/optimizer.py"])` selects 38 of 44 scripts; `.github/workflows/tests.yml` triggers `nightly_ha` via `closure-scope` and uses `--scripts-from` (no workflow defines `delivery-status` or passes `--cases`); `tools/audit/classes/p2_fact_twice.py` declares `ZONE_ONLY` at line 154 unused at line 189; `92d38ecb` holds 95 `.py` modules in `custom_components/heatpump_optimizer`.

## Fast-local checks

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (25/25 metrics `<= budget`, `class_excess_loc=15400`, `module_excess_loc=19720`, `recorded_at fa4cebecc866`, rc 0).
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` and `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes` (rc 0).
- `node tools/policy/brief_lint.mjs`: PASS (rc 0).
- `python3 tests/layout.py --guard --base origin/main`: `layout: GUARD: 0 refusal(s) against df1b732a1bc4` (rc 0).
- `python3 tools/audit/seat/ref_privacy.py --check`: `38 file(s) with a push site, 14 guarded, 155 line(s) added since df1b732a1bc4 judged, 0 refused` (rc 0).
- `python3 tools/audit/seat/ref_privacy.py guard --strict --ref refs/heads/handoff/r12-text-card-and-comments-tests --commits 9082a648a824056fe85ec1137d9201488145f425 --over origin/main`: PASS (rc 0).
- `python3 tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD` (rc 0).
- `git merge-tree --write-tree origin/main 9082a648a824056fe85ec1137d9201488145f425`: `07b1d206e472f10c6f52dc2d1f536729b06d2461` (clean, rc 0).

## Notes (non-blocking)

- Note: comment-drift: `tests/closure.py:9` states `"a change to the card's JavaScript reaches nine"`, whereas `closure.select(["custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"])` returns 10 scripts at `9082a648a824` (`tests/arch_score_head.py`, `tests/class_ratchet.py`, `tests/deployment_shape.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/features.py`, `tests/harness_headers.py`, `tests/plan_view.py`, `tests/card.mjs`, `tests/card_drift.mjs`).
- Note: comment-word-count: `tools/audit/classes/n_stale_step_actuation.py:3-8` shortened its pre-existing `Seam:` sentence from 55 to 52 words (still >40 words; `BODY.md` scopes its >40-word sentence split to `tests/layout.py`).
- Note: carry: `prepr.sh --body-check BODY.md` (`304fd019e015145b5fb3db9295dca6ac5c7b7ec3`) passed `pr-body`, `preflight`, `figures`, `figure blocks`, and `ref_privacy`, while `carry_audit.py` returned `BAD-DEST` for 5 items against `origin/handoff/audit-r11-roster` `15aa12f44c` (`R12-TEXT-card` and `R12-TEXT-comments-tests` are Round 12 groups absent from the Round 11 roster; non-blocking under C5).
- Note: codeowners: 7 of the 18 edited files (`tests/card_browser.mjs`, `tests/closure.py`, `tests/derive_closures.sh`, `tests/lane_skip.py`, `tests/layout.py`, `tests/mutation_table.py`, `tests/run.sh`) match `.github/CODEOWNERS` and require owner approving review.
