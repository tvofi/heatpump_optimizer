Route scenario-savings unit scaling, scenario currency mismatch, hybrid cost coercion, and hybrid/wood heat-price comparison through their owning helpers, remove duplicate/dead code (`hybrid_source._finite`, `hybrid_source._pump_heat_costs`), add behavioural pins for `scenario_savings`, `scenario_offer`, and `room_source`, and register P2 owner checks for `D7-k3-2` and `D7-k3-7` in `tests/entities.py`.

Closes #4700
Closes #4701
Closes #4702
Closes #4705
Closes #4708

### Alternatives considered
- Keep partial unit table in `scenario_offer._scale_stat_value` and add missing branches: rejected, keeps two unit tables drifting from `const.py` / `inputs.normalize_*`.
- Keep `scenario_offer._pump_heat_costs` / `hybrid_source._pump_heat_costs` as a delegating wrapper: rejected, `archscore --diff origin/main` flagged `dead_members 0 -> 1`; removed wrapper and updated callers/tests to call `heat_price.heat_prices` directly.
- Put `currency_mismatch` in `currency.py`: rejected, `#4701` assigns ownership to `scenario_savings` and `scenario_offer` already imports `scenario_savings`; avoids touching shared `currency.py` across sibling R12 money groups.
- Keep `hybrid_source._finite` refusing text: rejected, contradicts `setup_summary` (`finite_float`) and raises `OverflowError` on large integers (`10**400`).

### D12 combination matrix
- Unit scaling (`#4702`): power (`W`, `kW`, `MW`, `mW`, `None`, `""`, `kVA`), energy (`Wh`, `kWh`, `MWh`, `None`, `""`, `kJ`), temperature (`°C`, `C`, `degC`, `°F`, `F`, `degF`, `K`, `None`, `""`), plus non-model `dst` (`bar`->`bar`, `psi`->`bar`) and `_extract_series` overflow (`1e308 MW`) — all tested in `R12-SCEN-UNIT-1`.
- Currency mismatch (`#4701`): 5 units (`SEK/kWh`, `EUR/kWh`, `öre/kWh`, `NOK/kWh`, `€/kWh`) x 5 factors (`1.0`, `1.0+1e-13`, `1.0+1e-9`, `0.09`, `11.5`) across all 3 seams (`validate_entity_selection`, `_entity_price_check`, `_hourly_entity_status`), plus invalid factors (`0.0`, `-1.0`, `nan`, `inf`) — all tested in `R12-SCEN-CUR-1`.
- Hybrid heat-price comparison (`#4708`): near-tie and far-from-tie steps, non-finite/non-positive COPs (`inf`, `nan`, `0.0`), missing/nan prices in `wood_fuel.cheaper_steps` — tested in `R12-HYB-CMP-1`.
- Hybrid cost coercion (`#4705`): 11 probes (`0.25`, `0`, `3`, `"0.25"`, `" 1.5 "`, `nan`, `inf`, `True`, `None`, `"abc"`, `10**400`) across `setup_summary` and `cost_per_kwh`, plus string config values in `_available_step` — tested in `R12-HYB-COST-1`.

## Head

810a3751003bf8a11afab539fc248fc9bc0b579a (measured against `origin/main` `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, 2026-12-21T19:02Z)

## Mutation proof

Failing tests written and run before production edits:
- `tests/features_model.py`: `FAIL R12-HYB-CMP-1 (#4708) [disagree=[1, 2, 6]]` and `FAIL R12-HYB-COST-1 (#4705) [bad=[('0.25', 0.25, None), (' 1.5 ', 1.5, None), (10**400, None, 'RAISE:OverflowError')] has_finite=True]`.
- `tests/features_surface.py`: `FAIL R12-SCEN-UNIT-1 (#4702)` (12/22 unit probes mismatched) and `FAIL R12-SCEN-CUR-1 (#4701) [mm=None]`.

Mutant probes on identical code/test tree `7b57418e1c6fba70a5f03d76ca18c1e434b9477d` (`810a3751003bf8a11afab539fc248fc9bc0b579a` only deleted 25 stale `tests/mutation_ledger/killed_by/` JSONs; `mutant_run.py --probe --diff origin/main...HEAD`):
- `PROOF custom_components/heatpump_optimizer/hybrid_source.py:453 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/scenario_offer.py:344 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/scenario_offer.py:182 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- Hand mutant for `#4705` (replacing `finite_float` with the old `_finite` body inside `hybrid_source.cost_per_kwh`): `FAIL R12-HYB-COST-1 (#4705)` (`1 of 325 FEATURE CHECKS (MODEL SEAM) FAILED`).
- Hand-checked `wood_fuel.py:202 CONST_SWAP` (`cooling=True`): killed by `tests/wood_advisor.py` (reported as `rule A` only because `tests/wood_advisor.py` is outside this diff).
- `wood_fuel.py:203 CMP_BOUND` (`<` -> `<=`): `SURVIVED` against `tests/wood_advisor.py` (no exact tie case there); dispositioned below under `## Unpinned sites`.

## Null control

- Baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` harness readings (harnesses from `refs/heads/r12pre/find/D7-k3`):
  - `M5_currency_owners.py`: `rule_copies=3 seams`, `inline_copies=3 seams`, `shared_helper_callers=0 seams`, `disagreements=0 probes`.
  - `M8-B_parse_agreement.py`: `disagreements_unit=12 cells` (10/22 agree), `disagreements_hybrid_cost=2 cells` (8/10 agree), `hybrid_source._finite` raises `OverflowError` on `10**400`.
  - `M8-C_physics_money_agreement.py`: `seams_heat_price=6 sites`, `source_label_disagreements=3 probes` (`source_label_disagreements_null=0 probes`), `disagreements=58 probes`.
- P2 rules in `tests/entities.py` (`scenario_currency_mismatch`, `scenario_stat_unit_scale`): verified 0 stray hits on head and `True` on both planted violations (`ent_cur != feed_currency and abs(factor - 1.0) < 1e-12`, `v * 0.001 if u == 'Wh' else v`).
- Non-configured installs: scenario-savings and hybrid-source paths remain gated by `scenario_savings_enabled` / `offered(config)` with zero changes to `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json`.

## Figures

- `Architecture score: dS +0.0000 NULL` — `python3 tools/audit/archscore/score.py --diff origin/main`
- `STRUCTURE RATCHET PASSED` (all 21 rows ok; `module_excess_loc 21584 <= 21584`, `dead_top_level_symbols 0 <= 0`, `seam_cut_total 416 <= 416`) — `python3 tests/structure.py`
- `closure: no test file defines a symbol production also defines` — `python3 tests/closure.py no-copies`
- `M5_currency_owners`: `rule_copies=3 seams`, `inline_copies=0 seams`, `shared_helper_callers=3 seams`, `disagreements=0 probes` (was `inline_copies=3`, `shared_helper_callers=0`) — `PYTHONPATH=tests/hastub python3 $EXPORT/harness/M5_currency_owners.py --repo .` (sha1 `b3bddb9d8724490b8e7402bad836b2702798684b`, `refs/heads/r12pre/find/D7-k3` `1d6300f827f3592581a98579f4d6cdba77e596db`)
- `M8-C`: `seams_heat_price=4 sites`, `source_label_disagreements=0 probes`, `source_label_disagreements_null=0 probes`, `disagreements=55 probes` (was `seams_heat_price=6`, `source_label_disagreements=3`, `disagreements=58`) — `PYTHONPATH=tests/hastub python3 $EXPORT/harness/M8-C_physics_money_agreement.py --repo .` (sha1 `ea09d11362c00127700bc1f808d7c7ef1303de58`, `refs/heads/r12pre/find/D7-k3` `1d6300f827f3592581a98579f4d6cdba77e596db`)
- `M8-B` ported companion (because `hybrid_source._finite` was deleted as specified by `#4705`; baseline harness sha1 `38dd86d4f64ce6d38a68cc2bc4dbcae40261ad60`): `unit_disagreements_after=0 cells` (was 12), `hybrid_cost_disagreements_after=0 cells` (was 2), `hybrid_has_finite_after=False` — `PYTHONPATH=tests/hastub python3 tests/features_surface.py` and `PYTHONPATH=tests/hastub python3 tests/features_model.py`
- Targeted test results: `ALL 325 FEATURE CHECKS (MODEL SEAM) PASSED` (`PYTHONPATH=tests/hastub python3 tests/features_model.py`), `ALL 847 FEATURE CHECKS (surface) PASSED` (`PYTHONPATH=tests/hastub python3 tests/features_surface.py`), `ALL 167 FEATURE CHECKS (inputs) PASSED` (`PYTHONPATH=tests/hastub python3 tests/features_inputs.py`), `ALL 28 wood-advisor checks PASSED` (`PYTHONPATH=tests/hastub python3 tests/wood_advisor.py`).
- Static predictor: `CI PREDICT: no closures, fast, governance or instrument red predicted against 8178ae9f363a` — `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`
- Unpinned sites inventory before patch (`--list-unpinned` at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`): `scenario_savings=78/174`, `scenario_offer=32/122`, `room_source=32/196`, `process_plant=0/46` (`ledger_unpinned_sites=142`) — `PYTHONPATH=tests/hastub python3 $EXPORT/harness/M5_pin.py --repo . --modules scenario_savings,scenario_offer,room_source,process_plant --list-unpinned` (sha1 `1477288e5229db2adb9b3bbb0f19b239ea84f75b`, `refs/heads/r12pre/find/D7-k3` `1d6300f827f3592581a98579f4d6cdba77e596db`).

## Unpinned sites

19 diff-added sites reported by `tools/pr/ci_predict.py --base origin/main`; `mutation-autofix` pins `custom_components/` sites post-open:
- `custom_components/heatpump_optimizer/heat_price.py:127 CMP_BOUND`: pinned by `mutation-autofix` (value check `tests/features_plan.py` `#4167` short price list)
- `custom_components/heatpump_optimizer/heat_price.py:128 CMP_BOUND`: pinned by `mutation-autofix` (value check `tests/features_plan.py` `#4167` short COP list)
- `custom_components/heatpump_optimizer/heat_price.py:129 CMP_BOUND`: pinned by `mutation-autofix` (value check `tests/features_plan.py` `#4167` `cop <= 0.0`)
- `custom_components/heatpump_optimizer/heat_price.py:129 GUARD_OFF`: pinned by `mutation-autofix` (value check `tests/features_model.py` `R12-HYB-CMP-1`)
- `custom_components/heatpump_optimizer/heat_price.py:133 RETURN_DEL`: pinned by `mutation-autofix` (value check `tests/features_model.py` `R12-HYB-CMP-1`)
- `custom_components/heatpump_optimizer/hybrid_source.py:222 BOOLOP`: pinned by `mutation-autofix` (value check `tests/features_model.py` `cost_per_kwh` reading guard)
- `custom_components/heatpump_optimizer/scenario_offer.py:182 GUARD_OFF`: pinned by `mutation-autofix` (`PROOF` by `tests/features_surface.py` above)
- `custom_components/heatpump_optimizer/scenario_offer.py:342 GUARD_OFF`: pinned by `mutation-autofix` (value check `tests/features_surface.py` `R12-SCEN-UNIT-1` `bar->bar`)
- `custom_components/heatpump_optimizer/scenario_offer.py:344 RETURN_DEL`: pinned by `mutation-autofix` (`PROOF` by `tests/features_surface.py` above)
- `custom_components/heatpump_optimizer/scenario_offer.py:484 GUARD_OFF`: pinned by `mutation-autofix` (value check `tests/features_surface.py` `R12-SCEN-UNIT-1` `_extract_series` drops `kJ`/`None`/`1e308 MW`)
- `custom_components/heatpump_optimizer/scenario_savings.py:145 CMP_BOUND`: pinned by `mutation-autofix` (value check `tests/features_surface.py` `R12-SCEN-CUR-1` `1.0+1e-13` vs `1.0+1e-9`)
- `custom_components/heatpump_optimizer/scenario_savings.py:145 RETURN_DEL`: pinned by `mutation-autofix` (value check `tests/features_surface.py` `R12-SCEN-CUR-1`)
- `custom_components/heatpump_optimizer/scenario_savings.py:151 CMP_BOUND`: pinned by `mutation-autofix` (value check `tests/features_surface.py` `R12-SCEN-CUR-1` `factor=0.0`)
- `custom_components/heatpump_optimizer/scenario_savings.py:151 GUARD_OFF`: pinned by `mutation-autofix` (value check `tests/features_surface.py` `R12-SCEN-CUR-1` `0.0/-1.0/nan/inf`)
- `custom_components/heatpump_optimizer/scenario_savings.py:153 RETURN_DEL`: pinned by `mutation-autofix` (value check `tests/features_surface.py` `R12-SCEN-CUR-1`)
- `custom_components/heatpump_optimizer/scenario_savings.py:171 GUARD_OFF`: pinned by `mutation-autofix` (value check `tests/features_surface.py` `R12-SCEN-CUR-1` `_entity_price_check`)
- `custom_components/heatpump_optimizer/wood_fuel.py:201 CLAMP_DROP`: pinned by `mutation-autofix` (value check `tests/wood_advisor.py` unequal list lengths)
- `custom_components/heatpump_optimizer/wood_fuel.py:203 CMP_BOUND`: survived `tests/wood_advisor.py` (no exact tie); tracked for follow-up exact-tie pin in `wood_advisor.py`
- `custom_components/heatpump_optimizer/wood_fuel.py:203 RETURN_DEL`: pinned by `mutation-autofix` (value check `tests/features_model.py` `R12-HYB-CMP-1`)

## Red checks

- `tests / mutation` at 810a3751003b: red by construction on the 19 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
