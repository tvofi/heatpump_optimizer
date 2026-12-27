Implements `R12-OWNER-COMBI-LAYERED` (two ordinary tanks for one combi store, `valve_store.buffer_charged` lower-zone heat path, `dhw_setpoint` / `dhw_tank_setpoint` split, `store_as_two_tanks` entry migration, `CombiStoreRepairFlow` and persistent `combi_store_layered` notice, `EntryConfig.combi_store`, `issues.sync_combi_store_issue`, `thermal_model.dhw_probe_isolated`, translations in `strings.json` and all 6 languages `da`/`de`/`en`/`fi`/`nb`/`sv`, docs, tests, stale mutation-ledger pin removals, and tightened structure budgets).

`R12-OWNER-COMBI-LAYERED-P0` (`9a4a86d05fd8d24143f2c5deebc6247d544ab89b`) is already an ancestor of `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`) via `e27af03c61` / `#4937` and needs no separate pull request.

Net diff vs `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`): 159 files changed, 1711 insertions(+), 2602 deletions(-).

Prior heads on this topic:
- `c86794fcd91d83cc76ff5f66b7d6b6427775bede` (r1, probe review blocked in `c6e223fca97d932de7c43ab98fa652be339e9db3`).
- `12331b7992d4ed6a182f8f968810c605e2ff4c9a` (r2, probe review `merge` in `8af05e719dcc5a93e39c0543c12fd0853126cfbc`).
- `e178eb82c9` (merge of `origin/main` `5058e9d1086f91df5e33afec140ce3120f1197e2` resolving `tests/features_model.py` after main moved the look-back block to `tests/features_actuation.py`).
- `1ebc27f29ef0be36b6ca521f25b3f0948e01c21a` (extracted `thermal_model.dhw_probe_isolated` to restore `coord_footprint` from `2499` to `2498`, keeping `class_excess_loc` at `15337` and `module_excess_loc` at `19547`; imported `_SA_T0` locally in `tests/features_model.py`).

Design: `dad7d929e6fbe8794882e03f4d0ed72e1da1b932` (`origin/design/r12-owner-combi-layered:design.md`).
Verdict: `ce4fcc18810ec15776569a6dcc3eed2df3a87c34` (`origin/design-verdict/r12-owner-combi-layered:verdict.md`).

### Binding rulings (quoted)

1. **Option 1B (default for existing `unasked` combi stores):** existing active combi stores migrate with `combi_store = "unasked"` and plan as `layered` (share `0`) until the owner answers the repair notice (`layered`, `uniform` `0.7`, or `tank_in_tank` `0`).
2. **Option 2A (clean general model, residuals accepted):** clean two-tank model with no per-setup special-case off switches; the 4 residual cells noted in `ce4fcc18` are accepted.
3. **Decision 3:** `tank_in_tank` stays at share `0` until real tank-in-tank sensor readings exist.
4. **Pre-merge gate (`ce4fcc18`):** all 194 active installs settled at 30 min and 2 h with the 25 Dec single number per row and null-noise spreads on both plants and both intervals.

## Head

1ebc27f29ef0be36b6ca521f25b3f0948e01c21a

## Mutation proof

Prior isolated mutation proofs at r1 (`c86794fcd9`) and r2 (`12331b7992`) verified `SURVIVED NULL` and killed:
- r1 (`c6e223fc`): `issues_drop_unasked_check`, `clamp_eff_drop_floor`, `combi_store_values_drop_coil_guard`, `store_as_two_tanks_uniform`, `buffer_charged_ignore_ceil`, `merge_options_keep_combi`.
- r2 (`8af05e71`): `b1_drop_preclip`, `b2_omit_space_in_batch`, `b2_nzone_force_scalar_below`, `b3_raw_config_check`, `b4_drop_below_guard`, `b4_drop_probe_guard`, `n1_drop_separate_fallback`.
- Ready head (`1ebc27f29ef0`): `thermal_model.dhw_probe_isolated` preserves the exact 7-mode matrix (`separate`/`layered`/`unasked` learn `[48.0]`; `uniform`/`uniform_zero`/`tank_in_tank`/`direct_below` skip `[]`), verified directly against `HeatPumpOptimizerCoordinator._update_current_state`.
- A bounded `tests/mutation_table.py --pin-killed --budget-minutes 8` run on `1ebc27f29ef0` pinned 0 of 93 sites before hitting the wall-clock budget (3 survived, 90 not started).

## Null control

Prior `ciproxy/combi-layered-gate-194` (`f5d00bd6fc0f9a8ce94cba10b894df7fa06ce0b1`, at `c86794fcd9`): `PARTIAL` (8 field 2 h rows done, 0 flags outside accepted Option 2A residuals; 0/194 paired `lay50` installs completed inside runtime guardrail).
Prior r1 checks (at `c86794fcd9`): 132/478 non-combi `other.json` rows byte-identical; 50/57 golden scenarios byte-identical, 7/57 changed (`config_flow` plus 6 `coord_*` `split_method` strings); `node tests/card_drift.mjs` identical in all 50 states. `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` remain byte-identical to `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`).

## Figures

- `python3 -I tools/audit/archscore/gate.py --base 5058e9d1086f91df5e33afec140ce3120f1197e2 --head 1ebc27f29ef0be36b6ca521f25b3f0948e01c21a --body <empty>`: `Architecture score: dS +0.0000 NULL` (`PASS: dS +0.0000 NULL, no gate metric rose`; prior merged head `e178eb82c9` failed on `coord_footprint 2498->2499` `-0.0006`).
- `python3 tests/structure.py`: checked 25/25 budget keys against `tests/structure_budgets.json`, `over=[]`, `better=[('class_excess_loc', 15340, 15337), ('module_excess_loc', 19549, 19547)]` (prior `d6d23e4d86` measured `class_excess_loc=15345`, `module_excess_loc=19551`; hit 300 s timeout after printing `RESULT thread_factor=1.0 ratio`).
- `python3 tests/mutation_table.py --scope changed --base 5058e9d1086f91df5e33afec140ce3120f1197e2 --max 0`: `347 unpinned site(s) against 254 at the ratchet base 5058e9d1086f91df5e33afec140ce3120f1197e2, 93 of them added by this diff` (90 printed lines; 3 `CLAMP_DROP*2` lines count 2 sites each).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `90 unpinned site(s) the diff adds -- a warning`; `no closures, fast, governance or instrument red predicted against 5058e9d1086f`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`.
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: `38 file(s) with a push site, 14 guarded, 1373 line(s) added since 5058e9d1086f judged, 0 refused`.
- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py` (on `e178eb82c9`): `ALL 104 FEATURE CHECKS (DHW SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/assistant.py` (on `d6d23e4d86` before module move): `ALL 187 assistant checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/debug_collect.py` (on `d6d23e4d86` before module move): `ALL 237 DEBUG COLLECT CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` (on `d6d23e4d86` before module move): `ALL 1294 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py` (on `d6d23e4d86` before module move): `ALL 729 FEATURE CHECKS (MODEL SEAM) PASSED`.
- Direct 7-mode check of `thermal_model.dhw_probe_isolated` and `HeatPumpOptimizerCoordinator._update_current_state` (on `1ebc27f29ef0`): `OK dhw_probe_isolated 7/7`.
- `git merge-tree --write-tree 41d8c4ab792db99df3c49793d2ae7bac2c748337 12331b7992d4ed6a182f8f968810c605e2ff4c9a`: 16 content-conflicting files (53 hunks in 6 production files: `dhw_planner.py` 12, `optimizer.py` 19, `pump_arbiter.py` 1, `thermal_model.py` 18, `valve_store.py` 1, `zone_physics.py` 2; 47 hunks in 10 test files: `features.py` 14, `features_actuation.py` 1, `features_dhw.py` 1, `features_inputs.py` 5, `features_model.py` 9, `features_plan.py` 10, `features_surface.py` 3, `guard_pins.py` 1, `optimality.py` 1, `plants.py` 2) plus 2 `tests/mutation_ledger/` rename/modify-delete conflicts (`_combi_flux_exchange.GUARD_OFF.aab41faf.json` / `_shipped_and_received.GUARD_OFF.712ab5ee.json`). Not pre-merged because `#4952` (`fix-r12-pr4952-solver-r3`) is still in flight.

## Red checks

- `unpinned-cap`: 93 added unpinned mutation sites (90 printed lines, 3 `CLAMP_DROP*2`) exceed the 60-site per-PR cap; pin via `mutation_table.py --pin-killed` (or split the PR) before merge.
- `conflict-with-4952`: semantic conflicts in 16 files plus 2 `tests/mutation_ledger/` entries against `refs/heads/handoff/r12-d2-combi-v1133-r2` (`41d8c4ab79`); resolve via merge after `#4952` lands.
- `pending-external-gates`: `ciproxy-combi-layered-heavy` (full 478-install non-combi null control, EOF runs of `tests/entities.py`, `tests/doc_claims.py`, `tests/features.py`, `tests/features_plan.py`, and 194-install settled pre-merge gate at 30 min and 2 h) has not posted results yet.
- `structure-tail`: `tests/structure.py` hit 300 s after printing all 25 `RESULT` lines (all `<=` budgets).
- `golden-claims`: 7 changed golden scenarios remain to be claimed at PR landing.
- `tests / mutation` at 1ebc27f29ef0: red by construction on the 93 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Unpinned sites

- `custom_components/heatpump_optimizer/__init__.py:219 CMP_BOUND`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/__init__.py:219 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/battery.py:325 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/config_flow.py:585 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/config_flow.py:587 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/config_flow.py:593 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/config_flow.py:595 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/config_flow.py:597 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/config_flow.py:603 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/config_flow.py:606 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/config_flow.py:3760 BOOLOP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/config_flow.py:3760 CMP_BOUND`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/config_flow.py:3760 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/coordinator.py:2390 BOOLOP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/coordinator.py:2390 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/coordinator.py:4100 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/coordinator.py:5847 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/dhw_charges.py:402 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/dhw_planner.py:131 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/dhw_planner.py:333 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/dhw_planner.py:1575 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/duty_switch.py:156 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/flow_lift.py:168 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/heat_price.py:74 CMP_BOUND`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/heat_price.py:74 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/issues.py:192 BOOLOP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/optimizer.py:480 CMP_BOUND`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/optimizer.py:480 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/optimizer.py:1924 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/optimizer.py:1927 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/optimizer.py:1934 CMP_BOUND`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/optimizer.py:1937 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/optimizer.py:1974 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/optimizer.py:6216 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/optimizer.py:6451 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/plan_slots.py:83 BOOLOP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/plan_slots.py:83 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/process_plant.py:178 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/repairs.py:181 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/repairs.py:183 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/repairs.py:187 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/repairs.py:193 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/repairs.py:219 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:297 CMP_BOUND`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:680 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:922 CLAMP_DROP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:922 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:927 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:930 CLAMP_DROP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:931 CLAMP_DROP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:931 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:941 CLAMP_DROP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:941 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:953 CLAMP_DROP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:953 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:1193 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:1196 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:1199 CLAMP_DROP*2`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:1201 CLAMP_DROP*2`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:1203 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:1211 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:1224 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2176 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2182 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2190 CLAMP_DROP*2`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2190 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2203 BOOLOP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2203 CMP_BOUND`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2203 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2259 CLAMP_DROP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2259 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2286 CLAMP_DROP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2286 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2479 CLAMP_DROP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2479 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2489 CLAMP_DROP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2489 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:2503 CLAMP_DROP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:3480 CLAMP_DROP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:3814 BOOLOP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:3814 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:3992 CLAMP_DROP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:4110 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:4191 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/thermal_model.py:4200 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/topology.py:1415 BOOLOP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/topology.py:1415 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/valve_store.py:210 CLAMP_DROP`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/valve_store.py:212 RETURN_DEL`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)
- `custom_components/heatpump_optimizer/zone_physics.py:320 GUARD_OFF`: unpinned at handoff (93 sites > 60 cap; run `mutation_table.py --pin-killed --base 5058e9d1086f` or split PR before merge)

## Forward-carry

- Assistant-guide history module (`one_tank`) is not present on `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`). Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-OWNER-ASSISTANT-GUIDE`; reported to the orchestrator for that group's brief.
- Emitter-conductance stay reads `one_store` once this group lands. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-OWNER-EMITTER-CONDUCTANCE`; reported to the orchestrator for that group's brief.
- Circulation-planning `tank_between` reads `one_store` / `combi_store`. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-OWNER-CIRCULATION-PLANNING`; reported to the orchestrator for that group's brief.
- Full 194-install settled pre-merge gate at 30 min and 2 h with null-noise spreads, quiet-machine N10 solve times, full 478-install non-combi null control, and EOF completion of `tests/features_plan.py`, `tests/features.py`, `tests/entities.py`, and `tests/doc_claims.py`. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-OWNER-COMBI-LAYERED`; reported to the orchestrator for that group's brief.
- Part 1 (deletion of residual one-node paths) and Part 2 (`custom_components/heatpump_optimizer/process_plant.py` combi vessel rendering with light/dark and desktop/mobile screenshots). Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-OWNER-COMBI-LAYERED`; reported to the orchestrator for that group's brief.

## Friction

- `dev/governance/roles/fixer.md`: `cost`: on this 4-core VM, `tests/structure.py` exceeded 300 s after printing all `RESULT` lines, and `tests/mutation_table.py --pin-killed --budget-minutes 8` drove 3 of 93 sites before hitting the wall-clock limit. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses `R12-OWNER-COMBI-LAYERED`; reported to the orchestrator for that group's brief.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
