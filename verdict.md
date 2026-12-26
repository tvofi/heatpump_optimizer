Fix review: blocked 429de99a5f28ba87d1f805d551c745d4590685d7 code: nzone_active solves crash with IndexError in slot_drivers.scored

Reviewed `handoff/r12-d2-combi-v1133` at `429de99a5f28ba87d1f805d551c745d4590685d7` (body `ba305a289e5be255bb73c3c232de6c08594eb346:BODY.md`) over `origin/main` `aa618b5ad1461b66b60f3ced11609eff1dbfab0d` and base `270a5ff064f180664d48b41365ca7895a426ceb7`.

## Blocking finding

- **Merge regression in `e69ce81aeed` (`nzone_active` + `slot_drivers.scored`)**: `origin/main` (`aa618b5ad146`) added `slot_drivers.scored` and `run_why` with no `nzone_active` branch in `optimizer.py`; `270a5ff064f` added `nzone_active` with no `slot_drivers.scored`. After the merge in `e69ce81aeed`, `objective(..., scored=terms)` in `custom_components/heatpump_optimizer/optimizer.py` (lines 5565-5566) returns early when `self.model.params.nzone_active` is `True` without appending a `PlanScore` to `terms`. Calling `slot_drivers.scored(objective, ...)` at `custom_components/heatpump_optimizer/slot_drivers.py:122` (`return terms[0]`) raises `IndexError: list index out of range` on both solve paths:
  - `_optimize_with_dhw`: `optimizer.py:5939` -> `_played_plan` (`optimizer.py:2311`)
  - `_optimize_space_only`: `optimizer.py:5748`
  Reproduced directly with `ThermalParameters(dhw_enabled=True, two_zone_enabled=True, zone_groups=legacy_zone_groups(...))` and `dhw_enabled=False`: both raise `IndexError: list index out of range`. `slot_drivers.zone_scores` (`slot_drivers.py:125-145`) also assumes `{"house", "upper", "lower"}` and `two_zone: bool` rather than K zone groups. `tests/features_plan.py:12018-12024` calls `opt.optimize` with `zone_groups`, so this also breaks `tests/features_plan.py` (not run locally after merge; `BODY.md` lists `features_inputs.py` only).
- Required repair: handle `nzone_active` across `objective(..., scored=...)`, `slot_drivers.scored`/`zone_scores` (or return a group-safe `PlanScore`/empty `run_why` without crashing while preserving `achieved_objective`), and verify both `_nz_*` checks in `tests/features_plan.py` and an `nzone_active` + `dhw_enabled=True` solve.

## Notes (non-blocking)

- **Null-control row 34 vs `origin/main`**: `BODY.md` reports row 34 (`summer_negative`, `two_zone=False, dhw=True, combi=False, valve=smart_read, wood=False, buf_vol=200.0`) as `bitwise_equal=True` (`5.296953` vs `5.296953`) against `origin/main` unconditional acceptance. Running directly against `origin/main` (`aa618b5ad146`, `horizon_h=24.0, step_min=15`) yields:
  - row 2: `head(ref=0.000000, obj=39544.345170)` vs `main(ref=0.000000, obj=39544.345170)` `bitwise_equal=True`
  - row 34: `head(ref=0.000000, obj=5.296953)` vs `main(ref=0.000000, obj=5.439086)` `bitwise_equal=False` (both zero refused kWh; head strictly lower objective)
  - row 50: `head(ref=0.000000, obj=6.111924)` vs `main(ref=0.000000, obj=6.111924)` `bitwise_equal=True`
  Update the `BODY.md` wording so it distinguishes `e69ce81aeed` with `_better_objective` from `aa618b5ad146`.
- **`_better_arrived` tie-break note**: `_better_arrived` ranks strictly lower refused kWh (tolerance `1e-9`) unconditionally ahead of `_better_objective`, so a tiny refusal (`1e-3 kWh`) would lose to `0.0` refusal even at a much higher objective (`1000.0` vs `5.0`). Not triggered on rows 2, 34, or 50.
- **Known CI-owned reds (not blocking here)**:
  - `published_plan.py` `UNDER-SCOPED` in 5 closures (`tests/backtest.py`, `tests/edge.py`, `tests/optimality.py`, `tests/stress.py`, `tests/validate.py`), owed to CI `closures-autofix`.
  - 498 unpinned mutation sites, owed to CI `mutation-autofix`.

## Verified clean

- `e69ce81aeed` conflict resolutions spot-checked across `comfort_floor.py`, `coordinator.py`, `dhw_charges.py`, `early_cutoff.py`, `slot_drivers.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_frozen_budgets.json` (`105459` < `origin/main` `105525`), `tests/features_model.py`, `tests/features_plan.py`: both sides preserved; only `optimizer.py` has the `nzone_active` + `slot_drivers.scored` regression above.
- `5879178714a` (`_refused_heat`, `_refused_kwh`, `_better_arrived`): no special cases, failed solves never displace solved plans, `_hot_water_better` and `SHORTFALL_K = 0.05` intact.
- `_cbs_ref` unit check + mutant: live `[(1, 6.0, 6.0), (1, 5.0, 5.0), (1, 5.0, 5.0), (1, 4.0, 4.0), (1, 5.0, 5.0), (1, 6.0, 6.0)]` PASS; mutant (`_better_arrived` -> `_better_objective`) `[(1, 5.0, 5.0), (1, 4.0, 4.0), (1, 5.0, 5.0), (1, 4.0, 4.0), (1, 5.0, 5.0), (1, 6.0, 6.0)]` KILLED.
- `7d6dc550be8` (`combi_dhw_net_series`, `PlanLimits.asked(...)`, `_played_plan`, comment tightening): behavior-preserving; `tests/structure_budgets.json` lowered below `origin/main` with zero raises (`class_excess_loc 15400->15312`, `in_function_copies 2->0`, `max_class_loc 6626->6620`, `methods_over_150 11->10`, `methods_over_200 6->5`, `module_excess_loc 19720->19711`).
- `429de99a5f2` (50 dropped `tests/mutation_ledger/` pins: 48 `killed_by`, 2 `survivor_triage`): 50/50 belong to modified production files; 0/50 match `old` verbatim in the same AST function (49/50 absent from file; `optimizer.py:_padded.RETURN_DEL.a8227ccf` had generic `old="return out"` after `_padded` moved to `dhw_charges.py`).
- `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (rc 0).
- `tests/closure.py selftest`: `ALL 137 closure shrink pins PASSED` (rc 0).
- `tests/env_drift.py`: `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main`; `NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes` (rc 0; 9 claims unjudged without `--all`).
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (25/25 metrics <= budgets, zero raises vs `origin/main`, `recorded_at aa618b5ad146`, rc 0).
- `tools/audit/archscore/score.py --diff e69ce81aeed 5879178714a`: `Architecture score: dS +0.0000 NULL` (rc 0).
- `tools/audit/seat/ref_privacy.py --check`: rc 0 (0 refused); `tmp_paths.py --check`: rc 0 (0 refused, 0 stale allow entries); `ref_privacy.py guard --ref refs/heads/handoff/r12-d2-combi-v1133 --commits 429de99a5f28ba87d1f805d551c745d4590685d7 --over origin/main`: rc 0.
- `git merge-tree --write-tree origin/main HEAD`: `ba5cea3e1422a33a3349fea08f2c9b575a56a46f` (clean).
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`: untouched vs `origin/main`.
- `node tools/policy/policy_lint.mjs --pr-body BODY.md`: `PR-BODY: 0 error(s)` (rc 0; `red-history` skipped without `--head`).
- `bash tools/pr/prepr.sh --body-check BODY.md`: rc 0 (`pr-body ok`, `carry ok: 2 routed`, `preflight ok`, `figures ok: 8 resolved, 1 not verified, 0 refused`, `figure blocks ok`, `ref_privacy ok`, `ref_privacy (body) ok`).
