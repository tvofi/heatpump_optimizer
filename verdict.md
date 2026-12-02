Fix review: blocked 8340cf737d4123079b9feb51614d9814058d8d2b mutation-survivor: optimizer.py build fraction sign and settled-series mutants survive tests/features_inputs.py

bus-nonce: rev4014-1796235233

Round 1 (first review; full scope).

## Block

Two mutants of the one line that records the solve's fraction (`optimizer.py:2079`, `build` in `_combi_flux_exchange`) survive all of `tests/features_inputs.py` (`ALL 12 FEATURE CHECKS (inputs) PASSED`). Both move the figure this PR publishes, measured on the finder's harness day (`PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r10_combi_tank.py exchange`, run at the head in a detached worktree):

- M6, call-site sign (`combi_dhw_fraction(draw_rates, -space_net, h.dt)`, so the charging steps count as space heat drawn from the store): `exchange_fraction` 0.1240362561992311 -> 0.44808313239727143, `exchange_published_dhw_heating_cost` 8.208 -> 29.652, `exchange_dhw_kwh_recounted` 2.914 -> 10.526. Every check stays green.
- M7, first round's series instead of the settled one (the fraction is assigned only when it is still `None`, so the first exchange round's flux is kept): `exchange_fraction` 0.1240362561992311 -> 0.21435977351944968, published cost 8.208 -> 14.185, recounted kWh 2.914 -> 5.036. Every check stays green. The body's review note cs1 says the recount reads the settled series, and no check pins that.

The killing checks pin `combi_dhw_fraction`'s own sign convention on a hand series. The solve-level check ("combi recount (forecast, solve)") only bounds the solve's fraction into (0, 1), and its cost to under twice that fraction's share. So the convention at the call site (`net_under`'s space-side net flux into the store, negative where drawn) and the series it is read on are both unpinned. The fixer's mutants "`build` not recording the fraction" and "result built with `None`" are killed, but a wrong fraction gets through. Owed: a check that ties the solve's recorded fraction to `heat_energy.combi_dhw_fraction` over the exchange's settled flux, recomputed independently of `build`, for example the harness's `exchange_fraction_shipped_flux` path, which reads 0.1240362561992311 under both mutants. Or pin the harness day's value. Then show M6 and M7 killed.

Also owed in the same re-cut, on the same attribute: when `_combi_flux_exchange` raises after a `build` has run, `_co_optimize`'s `except Exception` (`# pragma: no cover - defensive`) returns the pre-exchange hot-water plan, while `self._combi_dhw_fraction` keeps the partial exchange's value. The result then carries a fraction measured on a flux the published plan does not have. Resetting the attribute in that `except`, or in the exchange's caller, closes it.

## Findings

none

## Evidence

- RESULT head-reviewed: 8340cf737d4123079b9feb51614d9814058d8d2b (ev/HEAD.txt). Merge base with origin/main is 5b5d86ff383a. `git merge-tree --write-tree origin/main <head>` rc=0, so it merges cleanly (ev/merge-tree.txt).
- RESULT roles-current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT mutants (ev/my_mutants.txt, each applied alone to the head worktree and judged by `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`): 8 of 10 KILLED.
  - M1, the forecast recount removed: killed.
  - M2, the forecast fraction complemented: killed.
  - M3, settlement reads no fraction: killed.
  - M4, `combi_dhw_fraction` complemented: killed.
  - M5, `dt_h` dropped from the outflow term: killed.
  - M6, sign of the call-site flux: SURVIVED.
  - M7, first-round series: SURVIVED.
  - M8, economics not handed the fraction: killed.
  - M9, recount leaking into the T6 reason partition: killed.
  - M10, per-step outflow clamp removed: killed.
- RESULT harness at head, clean (ev/harness_exchange_head_clean.txt; ev/harness_survivors.txt): `exchange_fraction` 0.1240362561992311, published dhw cost 8.208, recounted 2.914 kWh, `predicted_savings` -22.6584539668547. Separate-tank rows: fraction None, cost 6.215, savings 25.887829501774718. Null row: fraction None, cost 7.304. These match the body's figures.
- RESULT harness at base 6aee1e5b92 with the head's harness (ev/harness_exchange_base.txt): exchange rounds 3, worst shortfall -1.030, dhw 23.492 kWh, published cost 66.175, tap 7.830, space drawn 55.297. `predicted_savings` -22.6584539668547 (exchange), 28.481298803128247 (null), 25.887829501774718 (both separate rows). This is the body's null control: savings and costs are identical across both trees; only the combi exchange row's hot-water figures move.
- RESULT features_inputs at head: `ALL 12 FEATURE CHECKS (inputs) PASSED`, about 22 s (ev/features_inputs_head.txt).
- RESULT features freeze: `FEATURES FREEZE: HOLDS (0 refusal(s))` (ev/freeze_check.txt).
- RESULT structure at head: `class_excess_loc` 17049, `module_excess_loc` 21807, `max_class_loc` 7637, all ok against the head's budgets. The merge base recorded 17053 and 21808, so the drops are 4 and 1 (ev/structure_head.txt).
- RESULT claims: `PYTHONPATH=tests/hastub python3 tests/env_drift.py 6aee1e5b9277ca4291223fa50a1e3fd9221d8072 --all` rc=0 prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked` and `NO STALE FIXTURE`. Five fixtures are CLAIMED (coord_all_features, coord_dhw, coord_grid_fee, coord_minimal, coord_two_zone), each with 6 `split_method` leaves moved; every claim moved (ev/env_drift_all.txt).
- RESULT version files: VERSION, manifest.json and RELEASE_NOTES.md are untouched in the three-dot diff.
- RESULT sibling seams (the body's `git grep` rule, enumerated at the head): the recount is read only at `_accumulate_energy` (energy, cost, ledger `dhw`/`space`) and `_baseline_dhw_economics`. The duty share stays at `_settle_interval_diag`, `_interval_space_power`, `_fold_flow_lift`, `_interval_measured_heat_kw`, `_propagated_slab`, `_cop_reference_curve`, `_record_accuracy`'s attribution reads and the T6 partition, as the body dispositions them. No seam is left open.
- RESULT CI on this head: see ev/classify-log.txt; the last classify line is quoted in ev/classify-last.txt.
- Note: figure: the body's `## Figures` structure line (17074 -> 17070, 21809 -> 21808) is the pre-merge reading. At this head the measured values are 17049 and 21807 against budgets 17053 -> 17049 and 21808 -> 21807. The deltas are the same.
