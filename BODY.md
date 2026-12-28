Batch O (`handoff/r12-batch-o`): joins 3 reviewed, disjoint `Fix review: merge` handoffs onto `origin/main` (`555db4e38bb400f5d30012912511ef78b0aa6c05`).

Two candidate members were dropped due to non-trivial content conflicts with `origin/main`:
- `r12-move-m4-options-schema-r4` (`3e37cff372fd8bd134f2e99aa8108630a27bcac4`): conflicts in `custom_components/heatpump_optimizer/config_flow.py` (`_Suggested("", "")` vs `""` after `EntryConfig` default change on `origin/main`).
- `r12-nzone-card-docs-r3` (`466dd22a9dd29dd01e8927aaf499333ead17cf56`): conflicts in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`processZones(plant)` helper landed on `origin/main`).

## Summary

1. **`R12-OWNER-STATELESS-DOCS-P2-MOVES`** — `r12-owner-stateless-docs-p2-r2` (`096c10eca2a00418d3b329d666b5d3fe15cc6897`): archives `dev/archive/archscore-history.md`, completed carry files (`carry-1645.json`, `carry-1921.json`, `carry-4239.json`), and completed 2026-09-05 design docs, updating `tests/closures.json`, `tests/doc_claims.py`, `tests/entities.py`, `tests/layout.json`, `dev/README.md`, `dev/archive/README.md`, `tools/audit/archscore/ABOUT.md`, and `tools/ci/selftest_closures.json`. (The 6 dead `.github/CODEOWNERS` lines were already removed on `origin/main`.)
2. **`R12-SIMPLIFY-P09-SHORTFALL`** — `r12-simplify-p09-shortfall-r1` (`58502f437723a18869ab88a5837e366a18cf3150`): unifies the hot-water shortfall dead band in `dhw_planner.hot_water_gaps`, books the published walk in `result.dhw_breach_cost`, keeps `dhw_alone` ranking under part-load derate via `_ranked_dhw_breach_cost`, adds tests in `tests/features_plan.py` and 3 pins in `tests/guard_pins.py`, and updates the 6 mutation ledger entries under `tests/mutation_ledger/killed_by/dhw_planner.py/`.
3. **`R12-ROSTER-LAND`** — `r12-roster-land` (`2d4be18dafca63e2b48c1e913a2c9f184b731677`): lands `dev/programme/rosters/wave-r12-groups.json` (15849 lines, `INERT`) via clean `--no-ff` merge of `handoff/audit-r12-roster` (`0ed1362ecbf97abc307d8b3ce2124b53d64deee7`).

No `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json` file is modified.

## Head

`5b434ad8ff1b9ac94a98dd3773a003857f6fd2ee`

Three clean `--no-ff` merges onto `origin/main` (`555db4e38bb400f5d30012912511ef78b0aa6c05`):
- `096c10eca2a00418d3b329d666b5d3fe15cc6897` (`r12-owner-stateless-docs-p2-r2`)
- `58502f437723a18869ab88a5837e366a18cf3150` (`r12-simplify-p09-shortfall-r1`)
- `2d4be18dafca63e2b48c1e913a2c9f184b731677` (`r12-roster-land`)

## Mutation proof

Each code member carries its own reviewed mutation proof on its handoff branch:
- `r12-owner-stateless-docs-p2-r2`: records move only; no production, test, or instrument code behaviour changes.
- `r12-simplify-p09-shortfall-r1`: `tests/mutation_table.py --scope changed --base 0e3e1740ef --max 0` passed (`empty pool`, 254 unpinned sites matching base) and 6 ledger entries updated under `tests/mutation_ledger/killed_by/dhw_planner.py/`.
- `r12-roster-land`: records only (`dev/programme/rosters/wave-r12-groups.json`, `INERT`).

## Null control

Each member carries its reviewed null control on its handoff branch:
- `r12-owner-stateless-docs-p2-r2`: records move only; no runtime behaviour change.
- `r12-simplify-p09-shortfall-r1`: on unedited `0e3e1740ef6e`, the new test hunks failed with `TypeError: hot_water_gaps() got an unexpected keyword argument 'dead_band'`, `_dhw_shortfall_k` returned `0.05` instead of `0.0`, `publish_causes` returned a non-empty breach dict, and `_better_objective` failed to keep `lo`.
- `r12-roster-land`: `carry_audit.py --roster-ref` returns `BAD-DEST` at `origin/main` and `0 bad destination(s)` with `dev/programme/rosters/wave-r12-groups.json` present.

## Figures

none

## Red checks

- Pre-existing `code-scanning alert 89 (py/redos)` and `code-scanning alert 90 (py/redos)` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES`): pre-existing on `origin/main`, untouched by Batch O.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
