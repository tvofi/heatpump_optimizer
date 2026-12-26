Fix review: merge baae033c6d56d5258d2f9061843d42552a95cee9

Delta review of `handoff-wip/r12-batch-h-v1131` from prior tip `2dfa950385717b205e8ffc45c00babe68fe5f3a7` through merge commit `02d536f4f3d57a4b8c43a3fc0782369ae364da20` (merging `origin/main` `aa618b5ad1461b66b60f3ced11609eff1dbfab0d`) and tip `baae033c6d56d5258d2f9061843d42552a95cee9`.

## Verdict note
- Thirty unpinned mutation sites added by this branch diff are owed to GitHub Actions CI `mutation-autofix` (289 unpinned sites versus 262 at `aa618b5ad1461b66b60f3ced11609eff1dbfab0d`; `completeness_problems` is empty).

## Delta checks
- Merge `02d536f4f3d57a4b8c43a3fc0782369ae364da20`:
  - `tests/closures.json`: valid JSON, zero entries dropped or changed versus `origin/main` (`aa618b5ad146`). The three entries absent relative to prior tip `2dfa95038571` are `.claude/workflows/web-decomp-stage.js` (two closure lists) and `tools/audit/seat/codeql-triage-poll.sh` (inert reads), all removed by `origin/main`.
  - `tests/case_closures.json`: valid JSON, zero entries dropped or changed versus `origin/main` (`aa618b5ad146`).
  - `tests/structure_budgets.json`: valid JSON, zero budget raises versus `origin/main` (`aa618b5ad146`). Five budgets are lower than `origin/main` (`class_excess_loc` 15372 vs 15400, `coordinator_multiassigned_attrs` 87 vs 89, `max_class_loc` 6594 vs 6626, `module_excess_loc` 19655 vs 19720, `seam_cut_total` 399 vs 400).
- Tip `baae033c6d56d5258d2f9061843d42552a95cee9`:
  - Deleting `tests/mutation_ledger/survivor_triage/dhw_learning.py/StandbyCooling.load.GUARD_OFF.8cdfedb0.json` is sound. The old equivalent-mutant claim covered `if rate is None:`, whereas `HEAD` has `if rate is None or self.superseded(stored):` (`custom_components/heatpump_optimizer/dhw_learning.py:274`). Dropping the guard skips the `superseded` check and restores a superseded cooling rate for non-`None` stored rates.
  - Moving the 28-line regression block (`_oy_fmark`, `_oy_unavail`, and their imports) in `tests/features_model.py` to lines 12978-13005 introduces no name shadowing before line 12978, no rebinding between lines 12627 and 12977 of any external name used (aside from lambda parameter `i`), no downstream uses after line 13005, and restores `features_freeze.py --check` to zero refusals.
- Protected files (three-dot diff from `aa618b5ad146` to `HEAD`):
  - `VERSION` (11.3.1), `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/claimed_drift.txt` are unchanged.
  - `tests/golden/card_claimed_drift.txt` carries 53 added rows from prior branch commits (untouched by `02d536f4f3d5` conflict resolution or `baae033c6d56`).

## Fast-local verification at `baae033c6d56d5258d2f9061843d42552a95cee9`
- `python3 tests/structure.py`: exit 0 -- `STRUCTURE RATCHET PASSED` (zero budget raises)
- `python3 dev/audit/harnesses/features_freeze.py --check`: exit 0 -- `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `python3 tests/mutation_table.py --base origin/main --max 0`: exit 1 -- `completeness_problems` empty; `MUTATION TABLE REFUSED -- 289 unpinned site(s) against 262 at the ratchet base aa618b5ad1461b66b60f3ced11609eff1dbfab0d, 30 of them added by this diff.` (owed to CI `mutation-autofix`)
- `node tools/policy/policy_lint.mjs`: exit 0 -- `TOTAL: 0 error(s) across 58 policy file(s)`
- `python3 -I tools/audit/seat/ref_privacy.py --check`: exit 0 -- `ref_privacy --check at HEAD: 38 file(s) with a push site, 14 guarded, 342200 line(s) added since aa618b5ad146 judged, 0 refused`
- `python3 -I tools/audit/seat/tmp_paths.py --check`: exit 0 -- `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since aa618b5ad146`
- `git merge-tree --write-tree origin/main HEAD`: exit 0 (`102e7d418add2787e5c7a16ebbbf0d2303e3552b`)
- `python3 -m py_compile tests/features_model.py custom_components/heatpump_optimizer/dhw_learning.py custom_components/heatpump_optimizer/slab_seed.py custom_components/heatpump_optimizer/duty_switch.py`: exit 0
- Killing assertions verified by source inspection for unpinned sites:
  - `custom_components/heatpump_optimizer/slab_seed.py:60` (`CMP_BOUND`): `tests/features_model.py:13074` (`"radiators derived on both of two floors"`, where `two_zone_enabled=True` and `presets.derive` computes `radiator_power_fraction=1.0`, expects limit `12.0`).
  - `custom_components/heatpump_optimizer/duty_switch.py:861` (`GUARD_OFF`): `tests/features_actuation.py:8247-8262` (probe becomes `"unavailable"`, expecting `(False, False)` within the closed step and `(True, True)` on the next planned step).
  - `custom_components/heatpump_optimizer/dhw_learning.py:274` (`GUARD_OFF`): `tests/features_model.py:13219-13221` (older store with zero samples gives way to new setting `(0.9, 0)`).

## Deferred to GitHub Actions CI
- Full `prepr.sh`, `tests/entities.py`, `tests/run.sh`, `tests/stress.py`, closure checks/autofix, coverage, replay, and mutation pinning (`mutation-autofix` for the 30 added unpinned sites).
