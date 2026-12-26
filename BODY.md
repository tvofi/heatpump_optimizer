Batch D2 (`R12-D2-COMBI`, target `v11.3.3`): merges `origin/main` (`aa618b5ad1461b66b60f3ced11609eff1dbfab0d`) into the winning D2 combi-store candidate `probe/d2-form5` (`270a5ff064f180664d48b41365ca7895a426ceb7`), cures non-combi negative-price refused heat in `_repair_throttled_buffer_caps` by comparing plans on heat that actually arrives (zero special cases, zero per-row thresholds), and pays the merged structure ratchets down below `origin/main` with zero budget raises.

Closes #4938
Closes #4939
Closes #4941

Issue verification checks (each fails on pre-D2 base `ab7f45c2ad693af71ac60614e56cfc76a5e91581` and passes at HEAD):
- `#4938`: `tests/features_dhw.py` — check *"nor a 5 kW pump for more than 5 kW over 300 l with one cheap night or 500 l with two cheap periods a day, where v11.2.0 asked for 7.27 and 8.41 kW (#4938)"*
- `#4939`: `tests/features_plan.py` (`_bp_hold`, `_cbs_descent`) and 57 C disinfection receipt `ciproxy/disinfection-57c-form5-r3` (`31deafa86a7e9125a908e635ac27bcca6adc7f6b`, 8/8 `PASS`)
- `#4941`: `tests/features_model.py` — check *"#4941: a charge beside the rooms' take ends the step within 1.5 K of the same quarter walked in 6 s steps (read at the start: up to 9.8 K)"*

Merge & cure commits:
- `e69ce81aeed`: `git merge --no-ff aa618b5ad1461b66b60f3ced11609eff1dbfab0d` into `270a5ff064f180664d48b41365ca7895a426ceb7` (11 content conflicts resolved preserving `origin/main`'s `run_why`, `solve_record.tariff_fields`, `early_cutoff.cut_end`, `pump_arbiter.interval_from`, `since=` freeze bounds, `planned_tank`/`tank_shared`, and D2's `zone_solver`, `two_floors`, `raised_floor` 3-tuple, `_thermometer`, `dhw_plan_info`, `WalkTrail`, `_within_limits`). `tests/features.py` shrunk to `105459` lines (`tests/features_frozen_budgets.json` lowered to `105459`).
- `5879178714a`: `_refused_heat`, `_refused_kwh`, `_better_arrived` — cap repair ranks solved plans by lower refused thermal kWh at the tank clamp before falling through to `_better_objective`; failed solves never displace solved plans. `_hot_water_better` and `SHORTFALL_K = 0.05` are kept as on `main`.
- `7d6dc550be8`: `combi_dhw_net_series` reuses `combi_dhw_net_kw` (`dead_top_level_symbols` `1 -> 0`), `PlanLimits.asked(...)` replaces untyped attribute load (`name_kept_members` `35 -> 34`), `_played_plan` extracted out of `_optimize_with_dhw` (`functions_cc_over_15` `25 -> 24`), spent comment prose tightened; `tests/structure_budgets.json` ratcheted downward (`class_excess_loc 15342 -> 15312`, `methods_over_200 6 -> 5`, `module_excess_loc 19716 -> 19711`).
- `429de99a5f2`: dropped 50 stale `tests/mutation_ledger/` pins (`48 killed_by`, `2 survivor_triage`: `DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.8edafa6e`, `dhw_cap_per_cop_kw.GUARD_OFF.97b05f34`) whose source lines moved across D2 and the `origin/main` merge.
- `4f1d612c640`: forwarded `scored` through `objective_batch` and `_cost_terms_batch` for `nzone_active` (fixing the `IndexError` in `slot_drivers.scored` across both solve paths), generalized `slot_drivers.zone_scores` for two-dimensional per-group floor arrays without filtering a group named `house`, added `slot_drivers.score_groups`, added regression checks in `tests/features_plan.py`, and lowered `tests/structure_budgets.json` (`class_excess_loc 15312 -> 15311`, `module_excess_loc 19711 -> 19710`).

## Head

4f1d612c640a2c7253949017b23bd84732645981

## Mutation proof

Before the cure commit (`e69ce81aeed`), `_cbs_ref` failed: `[(1, 5.0, 5.0), (1, 5.0, 5.0), (1, 4.0, 4.0), (1, 5.0, 5.0)]` instead of `[(1, 6.0, 6.0), (1, 5.0, 5.0), (1, 4.0, 4.0), (1, 5.0, 5.0)]` (cap repair kept a plan scoring `5.0` with `2.0 kW` refused draw over a clean plan scoring `6.0` with `0.0 kW` refused).

Reverting `_better_arrived` to `_better_objective` at `7d6dc550be84eec6fe2f36aca590bad8a2506009` breaks `_cbs_ref` in `tests/features_plan.py` (`_cbs_ref` also re-verified passing at `4f1d612c640a2c7253949017b23bd84732645981`):
- `UNIT_REF_PASS: [(1, 6.0, 6.0), (1, 5.0, 5.0), (1, 5.0, 5.0), (1, 4.0, 4.0), (1, 5.0, 5.0), (1, 6.0, 6.0)]`
- `MUTANT_FAIL_AS_EXPECTED: [(1, 5.0, 5.0), (1, 4.0, 4.0), (1, 5.0, 5.0), (1, 4.0, 4.0), (1, 5.0, 5.0), (1, 6.0, 6.0)]` (cases 0 and 1 flip to the refusing plans scoring `5.0` and `4.0`).

## Null control

Non-combi `summer_negative` covering-array rows (`tests/generality_matrix.py`, `horizon_h=24.0, step_min=15`) before and after the cure commit against `origin/main`'s unconditional cap-repair acceptance rule:
- Before cure (`e69ce81aeed`): row 2 refused `44.7124 kWh` (`obj=39541.809386`, `again=39544.345170`), row 34 refused `1.2084 kWh` (`obj=5.208656`, `again=5.296953`), row 50 refused `26.1256 kWh` (`obj=4.074896`, `again=6.111924`); `_better_objective` kept the refusing plan on all three.
- After cure vs `origin/main` (`aa618b5ad146`, `e69ce81aeed` review measurement; non-combi `nzone_active=False` path unchanged at `4f1d612c640`):
  - `ROW 2: head(ref=0.000000, obj=39544.345170) vs origin/main aa618b5ad146(ref=0.000000, obj=39544.345170) bitwise_equal=True`
  - `ROW 34: head(ref=0.000000, obj=5.296953) vs origin/main aa618b5ad146(ref=0.000000, obj=5.439086) bitwise_equal=False` (both zero refused kWh; head strictly lower objective)
  - `ROW 50: head(ref=0.000000, obj=6.111924) vs origin/main aa618b5ad146(ref=0.000000, obj=6.111924) bitwise_equal=True`
- Note: `_better_arrived` ranks strictly lower refused kWh (tolerance `1e-9`) unconditionally ahead of `_better_objective`, so a small refusal above `1e-9` kWh loses to zero refusal even at a higher objective; not triggered on rows 2, 34, or 50.
- Judge receipt `ciproxy/d2-judge-270a5ff0` (`b221c2f191f1b1cce6097b05a46abc9921676b91`): `NULL, candidate against 87b3510e, houses without a combi store with another plan: 0 of 178 []`; `houses without a combi store whose plan is v11.2.0's to the bit: 94 of 178`.

## Figures

Receipts cited (run on `270a5ff064f180664d48b41365ca7895a426ceb7` pre-merge):
- `ciproxy/d2-judge-270a5ff0` (`b221c2f191f1b1cce6097b05a46abc9921676b91`): `PASS`, 268 houses at 6 s walk — 90 combi houses: `missed 5030.54->2738.32`, `ready 93.14->73.49`, `ready_k 255.28->198.49`, `over 1256.44->1225.77`, `under 0.00->0.00`, `net -9380.08->-8918.48`, `bill 4127.21->4626.81`, `left 13507.28->13545.30`, `refused 268.41->53.44`, `cpu 788.64->1216.95`; 178 non-combi houses: `missed 58.04->58.42`, `cpu 2481.71->1324.13`, `94 of 178` bitwise identical to `v11.2.0`; worse-than-`v11.2.0` count: `candidate` `43` (87b3510e `32`, `batchD` `61`).
- `ciproxy/d2-suite-form5` (`ac2b3ca0da3888af94f81999064cbc8e84f3cbb2`): `PASS` (`form.sh suite ends rc 0`, `suite.txt` and `fails.txt` empty).
- `ciproxy/disinfection-57c-form5-r3` (`31deafa86a7e9125a908e635ac27bcca6adc7f6b`): `PASS` (8/8 runs rc 0, 0 tracebacks, Python 3.14.7 / NumPy 2.5.5).

Worse-than-`v11.2.0` rows in `b221c2f191f1b1cce6097b05a46abc9921676b91:cand/table-judged.txt` (`candidate`, `count 43`; combi rows listed individually for follow-up issue filing):
- `rooms` `D minimal + pump outlet 55 C, combi, away`: `missed 210.24->0.75`, `over 0.00->0.55`, `bill 11.21->30.86`
- `rooms` `D minimal + pump outlet 55 C, combi, learned tight, pump better`: `missed 194.59->0.82`, `over 0.00->1.36`, `bill 9.85->21.56`
- `water` `I 177`: `missed 5.90->7.74`, `over 85.62->85.62`, `bill 9.74->9.64`
- `water` `I 183`: `missed 5.57->5.83`, `over 85.62->85.62`, `bill 14.34->14.36`
- `water` `I 297`: `missed 6.90->7.28`, `over 44.34->44.34`, `bill 10.87->10.91`
- `water` `I 503`: `missed 6.73->7.02`, `over 44.34->44.34`, `bill 15.77->15.80`
- `rooms` `S 833`: `missed 183.33->176.62`, `over 3.06->4.61`, `bill 30.11->31.07`
- `rooms` `S 839`: `missed 193.53->189.19`, `over 2.62->4.06`, `bill 41.74->42.72`
- `rooms` `S 845`: `missed 190.90->191.34`, `over 29.31->29.87`, `bill 28.17->28.21`
- `rooms` `S 847`: `missed 205.56->204.90`, `over 7.46->8.17`, `bill 23.45->23.37`
- `rooms` `S 853`: `missed 182.58->182.76`, `over 37.65->38.35`, `bill 24.99->25.04`
- `rooms` `S 855`: `missed 199.86->198.00`, `over 13.53->14.35`, `bill 18.82->19.13`
- `rooms` `S 857`: `missed 178.96->177.21`, `over 131.69->133.06`, `bill 9.69->9.78`
- `water` `T c0`: `missed 0.00->0.06`, `over 1.36->1.45`, `bill 27.63->27.33`
- `water` `T c1`: `missed 0.00->0.08`, `over 1.32->0.64`, `bill 27.41->27.69`
- `water` `T c2`: `missed 0.00->0.14`, `over 0.81->0.45`, `bill 27.47->26.84`
- `water` `T c3`: `missed 0.00->0.17`, `over 0.11->0.01`, `bill 27.46->25.88`
- `water` `T c4`: `missed 0.00->0.19`, `over 0.00->0.00`, `bill 27.46->25.66`
- `water` `T c7`: `missed 0.00->0.16`, `over 0.88->0.87`, `bill 86.59->78.63`
- `water` `T c8`: `missed 0.00->0.23`, `over 0.17->0.16`, `bill 86.59->78.13`
- `water` `T c9`: `missed 0.00->0.23`, `over 0.00->0.00`, `bill 86.59->78.52`
- `water` `T h19`: `missed 0.00->1.75`, `over 0.59->0.08`, `bill 22.22->19.38`
- `water` `T h20`: `missed 0.53->0.64`, `over 2.47->1.50`, `bill 15.47->16.01`
- `water` `T h22`: `missed 0.00->1.33`, `over 2.46->0.21`, `bill 19.39->15.35`
- `water` `T h25`: `missed 0.00->1.60`, `over 1.16->0.72`, `bill 53.20->51.43`
- `water` `T h28`: `missed 0.60->0.79`, `over 0.00->0.00`, `bill 44.58->40.97`
- `rooms` `T h30`: `missed 62.45->0.04`, `over 5.49->6.35`, `bill 273.23->277.91`
- `money` `T h4`: `missed 0.05->0.00`, `over 3.51->3.49`, `bill 18.33->16.23`
- `water` `T h5`: `missed 0.00->0.15`, `over 0.01->0.05`, `bill 29.61->29.13`
- Non-combi rows in the same `count 43` list (14 rows: 6 `D two tank*`, 2 `R real*`, 6 `X *`): `money` `D two tank + tanks 3000/3000/1500 L, two days` (`bill 36.64->43.33`), `money` `D two tank + valve smart_write, grid fee` (`bill 10.96->8.25`), `water` `D two tank + valve smart_write, own solar` (`missed 0.72->0.77`, `bill 40.85->40.78`), `money` `D two tank + wood coil, learned tight, pump better` (`bill 4.63->3.40`), `water` `D two tank + wood coil, own solar` (`missed 0.00->0.07`, `bill 67.26->64.83`), `money` `D two tank, start price` (`bill 7.93->4.33`), `money` `R real shoulder` (`bill 5.19->1.19`), `rooms` `R real winter_mild` (`missed 0.39->0.47`, `over 2.45->2.51`, `under 0.10->1.50`, `bill 17.90->12.72`), `money` `X 4` (`bill 15.88->14.05`), `money` `X 964` (`bill 15.03->11.06`), `money` `X row 21` (`bill 34.07->33.46`), `money` `X row 36` (`bill 25.67->21.90`), `money` `X row 6` (`bill 42.04->35.38`), `money` `X row 60` (`bill 16.24->14.63`).

Local verification at `4f1d612c640a2c7253949017b23bd84732645981` (plus earlier checks at `7d6dc550be84eec6fe2f36aca590bad8a2506009` where unchanged):
- `nzone_active` `scored` regression proof: failing-first `IndexError: list index out of range` on both `dhw_enabled=False` and `dhw_enabled=True` at `429de99a5f2`; passing at `4f1d612c640` for `legacy_zone_groups` (`two_zone_enabled=True` with `dhw_enabled=False/True`, `two_zone_enabled=False` with `dhw_enabled=True` keeping `house`), `_nz_both`, and direct 1D/2D `zone_scores`; isolated mutants dropping `scored=scored` (`IndexError`) and disabling `floors.ndim == 2` (`ValueError`) both killed; `_cbs_ref` passes (`[(1, 6.0, 6.0), (1, 5.0, 5.0), (1, 5.0, 5.0), (1, 4.0, 4.0), (1, 5.0, 5.0), (1, 6.0, 6.0)]`).
- `python3 tests/structure.py`: `class_excess_loc=15311` (was `15312`), `module_excess_loc=19710` (was `19711`), all other 23 metrics unchanged and `<= budget`, zero raises; recorded in `tests/structure_budgets.json`.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 -I tools/audit/seat/ref_privacy.py --check` and `guard --strict --over origin/main`: rc 0 (0 refused).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries`.
- `git merge-tree --write-tree origin/main HEAD`: `29b14efa9c5f88fc1823a9b467231c3b38aec202` (clean).

Earlier local verification at `7d6dc550be84eec6fe2f36aca590bad8a2506009`:
- `python3 tests/structure.py --record`: rc 0 (`class_excess_loc=15312`, `methods_over_200=5`, `module_excess_loc=19711`, `dead_top_level_symbols=0`, `name_kept_members=34`, `functions_cc_over_15=24`, zero raises).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tests/closure.py selftest`: `ALL 137 closure shrink pins PASSED`.
- `python3 tests/features_inputs.py`: `ALL 380 FEATURE CHECKS (inputs) PASSED` (run at `5879178714a` prior to comment/helper-only cleanup).
- `python3 tests/env_drift.py`: `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main`; `NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes` (9 non-default claims deferred to CI `--all`).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries`.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-d2-combi-v1133 --commits 429de99a5f28ba87d1f805d551c745d4590685d7 --over origin/main`: rc 0.
- `git merge-tree --write-tree origin/main HEAD`: `ba5cea3e1422a33a3349fea08f2c9b575a56a46f` (at `429de99a5f2`, clean).
- `python3 tools/audit/archscore/score.py --diff e69ce81aeed23cfa131c8ad2b84c4da755c82e67 5879178714a05a7ccc3c8dc6019d752a41a14715`: `Architecture score: dS +0.0000 NULL`.
- Full multi-script `features_*.py`, `generality_matrix.py`, `entities.py`, `stress.py`, `mutation_table.py`, and full `prepr.sh` are deferred to GitHub Actions CI (`fast 1-4/4`, `closures`/`closures-autofix`, `coverage`, `replay`, `mutation-pins`/`mutation-autofix`).

## Red checks

- `tests / closures` (`UNDER-SCOPED` `custom_components/heatpump_optimizer/published_plan.py` omitted from 5 closures: `tests/backtest.py`, `tests/edge.py`, `tests/optimality.py`, `tests/stress.py`, `tests/validate.py`, 1398 s total in CI): predicted by `ci_predict.py`; left for Linux/`closures-autofix` on PR open per owner policy (2026-12-26). No cheaper Darwin detector exists without replacing Linux `strace` recordings.

## Forward-carry

- `dev/audit/rca/R12-learned-setting-faults.md`: `+1 kr` shortfall price (`1000` vs `125`) for `R12-CLASS-CLOSE-PRODUCT`. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-CLASS-CLOSE-PRODUCT` (carries-open); reported to the orchestrator for that group's follow-up.
- `dev/programme/HANDOVER.md`: stride scaling for every house for `R12-ONE-ENGINE-CPU`. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-ONE-ENGINE-CPU`; reported to the orchestrator for that group's brief.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
