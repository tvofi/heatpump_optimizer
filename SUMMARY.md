STATUS: FINAL
# R12 pre-intake D3 slice 1 of 3 (seat s1) at 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

## Universe and coverage
- Slice: scopes.json D3 `seats` = {s1,s2,s3}; k=1 owns index 0 = s1: coordinator, optimizer, thermal_model, sysid, defrost, flow_lift, process_worker, batchmath, price_model, tariff, grid_fee, dhw_planner.
- Enumerator: `PYTHONPATH=tests/hastub python3 tools/audit/enumerate.py d3-sites` (10569 lines at the baseline) filtered to s1 files and to states other than `killed`/`triaged`; the same join is `prescreen.py list` (sites.json). States: 89 `unrecorded`, 105 `debt:D3-s1`. process_worker.py and batchmath.py have no unpinned site.
- **universe=194 examined=166** (tier-A pre-screen complete for each examined site). not_reached=28: listed below; all are `debt:D3-s1` (recorded nightly survivors / accepted gaps), reason: wall clock, ~560 s per surviving mutant on 4 shared cores.
- Verdicts: {('unrecorded', 'killed'): 12, ('unrecorded', 'survived'): 77, ('debt:D3-s1', 'survived'): 67, ('debt:D3-s1', 'killed'): 10}. Killers: {'guard_pins.py': 9, 'manual_plan.py': 1, 'env_drift.py': 2, 'features_model.py': 1, 'typing_ruler.py': 5, 'features_dhw.py': 2, 'validate.py': 1, 'structure.py': 1}.
- Survivors without an equivalence probe (prescreened after the last probe batch): 40: dhw_planner.py:2140 GUARD_OFF, grid_fee.py:391 CMP_BOUND, optimizer.py:555 CMP_BOUND, optimizer.py:579 CMP_BOUND, optimizer.py:634 CMP_BOUND, price_model.py:538 CMP_BOUND, sysid.py:348 CLAMP_DROP, sysid.py:1026 GUARD_OFF, sysid.py:1091 GUARD_OFF, sysid.py:1256 CLAMP_DROP, tariff.py:608 GUARD_OFF, dhw_planner.py:1959 CMP_BOUND, dhw_planner.py:2189 CMP_BOUND, optimizer.py:269 CLAMP_DROP, optimizer.py:555 CMP_BOUND, optimizer.py:632 CLAMP_DROP, optimizer.py:634 CMP_BOUND, price_model.py:538 GUARD_OFF, sysid.py:1063 CMP_BOUND, sysid.py:1103 GUARD_OFF, tariff.py:786 CMP_BOUND, dhw_planner.py:1259 GUARD_OFF, dhw_planner.py:1775 CLAMP_DROP, dhw_planner.py:1961 CLAMP_DROP, dhw_planner.py:2189 CMP_BOUND, optimizer.py:521 CONST, optimizer.py:555 CMP_BOUND, optimizer.py:632 CLAMP_DROP, optimizer.py:1727 CMP_BOUND, price_model.py:560 CLAMP_DROP, grid_fee.py:209 GUARD_OFF, optimizer.py:534 GUARD_OFF, optimizer.py:579 CMP_BOUND, optimizer.py:633 CLAMP_DROP, price_model.py:283 CLAMP_DROP, sysid.py:79 CONST, sysid.py:1091 CMP_BOUND, sysid.py:1256 CLAMP_DROP, tariff.py:526 CMP_BOUND, tariff.py:860 CLAMP_DROP
- Survivors triaged for equivalence by in-memory probe (probes/batch*_verdicts.jsonl): 104 rows, {'equivalent': 77, 'distinguishable': 25, 'undetermined': 2}.

## Method (prescreen.py, header has the commands)
- Each mutant is tests/mutation_table.py's inventory site (single-line replacement). It is written into a private worktree whose HEAD is an empty local commit on the baseline, so `env_drift.py --all <baseline>` compares the mutated tree against the baseline and does not refuse itself as SELF-COMPARISON.
- Drivers: tier A = every script in the file's measured closure recorded at 60 s or less, plus `tests/env_drift.py --all 20d2f3a9` over 57 scenarios (the golden differential; ~150-300 s per capture with the baseline cache warm). They run cheapest first and stop at the first kill.
- Kill rule: mutation_table.killed (red, and more failing checks than the unmutated baseline; all baselines green, base_A.json).
- Reach skip: mutation_table.traced_baseline/reach_skip skips a driver whose clean traced baseline never executed the line. env_drift, structure, typing_ruler and deployment_shape carry reach problems, so they are never skipped.
- Not run (coverage gap for every survivor): tier B (cycle_lane, arch_score_head, finite_boundary, harness_headers, doc_claims, optimality, boost_drift_replay) and tier C (features.py, features_plan.py, entities.py: 3937+1625+1437 s recorded). stress/edge/backtest are excluded by the brief. Probe agents grepped the slow scripts for checks driving each distinguishable mutant's branch (slow_script_coverage field).
- Environment caveat: HPO_TYPING_PYTHON is set on this box, so the bare typing_ruler.py runs the mypy census. Kills by typing_ruler.py are census kills, which in CI belong to the `typing` job, not the gate lane.

## Findings: 8 (findings.jsonl, most severe first)
- D3-k1-5 [high] custom_components/heatpump_optimizer/thermal_model.py:_holiday_dhw_windows (test: tests/features.py ThermalParameters.from_config section): Add a features.py check that from_config with no CONF_HOLIDAY_DHW_WINDOWS (absent and empty string) yields dhw_holiday_windows None and windows_in_force on a holiday equals the everyday windows.
- D3-k1-6 [high] custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.dhw_hold_hours: Pin dhw_hold_hours with to_temp exactly equal to the store ambient (expect 168.0, no raise).
- D3-k1-7 [high] custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator COP learner (cop_evidence caller): Add a guard_pins case feeding a zero-heat (and a NaN-heat) interval, expecting COP_REFUSED_OBSERVED and cop_scale unchanged.
- D3-k1-1 [medium] custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig.holiday_setback (test: tests/guard_pins.py holiday pin): Pin get_temp_bounds/holiday_setback at day_start and day_end (07:00 day setback, 22:00 night setback) on a holiday date.
- D3-k1-8 [medium] custom_components/heatpump_optimizer/coordinator.py:_within_window (ECL110 state ingress): Extend the features.py ECL110 window check with payloads exactly at -20 and +20 (accepted) and just outside (refused).
- D3-k1-2 [low] custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost: Add a guard_pins case with spare capacity at every step asserting the contention block is dropped (A_ub row count).
- D3-k1-3 [low] custom_components/heatpump_optimizer/dhw_planner.py:_apply_dhw_min_run: Extend the #1230 work-count check with a cold-tank fixture where the joint raise fits, asserting a single pass.
- D3-k1-4 [low] custom_components/heatpump_optimizer/grid_fee.py:min_component: Add the tie case to the grid_fee_sign check in tests/features.py.

## Survivors judged distinguishable but not findings
- optimizer.py:3087 CLAMP_DROP (get_temp_bounds `min(floor, setback)` -> `floor`): plan +11.5% kWh on a holiday (probe optimizer_3087_CLAMP_DROP.py), but tests/entities.py ~18780/18808 (tier C, not run) reads get_temp_bounds on a holiday and would plausibly kill it. It is a pre-screen gap, not yet a suite gap; the quiet-window full gate decides.
- dhw_planner.py:1774 (exact float tie, 1 ulp), grid_fee.py:481 (CATALOG_VERSION read only by a DEBUG log line), tariff.py:802/871 (np.clip drop: numpy overflow RuntimeWarnings only, plan bit-identical), tariff.py:1262 (batch/scalar NaN parity at the function interface, no production ingress), price_model.py:614 (differs only on a NaN input that both ingress paths drop), coordinator.py:5430 `<= 0.1` -> `< 0.1` (exact COP 0.1 tie), coordinator.py:4609 (displace exactly 0.01 sets the circulation pump on), coordinator.py:7012 (a diagnostic attribute with 48 points instead of 49), defrost.py:184 (1.1e-16 derate noise), coordinator.py:10679 (exact 1e-6 mean price: one override filed at relative price 3e5, comfort_weight 5.0 -> 5.75), dhw_planner.py:549/551/696 (inputs no UI/service/coordinator path produces: interval 0 days, empty horizon, zero-capacity store): low, recorded in the verdict files. Two batch6 rows are undetermined (dhw_planner.py:1732, :1453 CMP_BOUND float ties).

## Non-findings
- 77 survivors are equivalent, each with the reasoning and file:line in probes/batch*_verdicts.jsonl (verdict=equivalent). Several were confirmed by executed equivalence checks (probes/batch4_equiv_checks.py, tariff_smooth_topk_equiv_check.py).
- Killed mutants (prescreened.jsonl verdict=killed) carry the killing script and its failing checks.
- One `debt:D3-s1` row, coordinator.py:4420 BOOLOP (`and` -> `or`), is killed here only by the typing census (assignment error +1). Its recorded-survivor status reflects the gate lane, which has no census.
- Resource-use comparison (brief step 5): measured tier-A baselines (base_A.json) against closures.json `recorded.seconds`. The ratios are 0.2-1.2 except typing_ruler.py (0.6 s recorded, 22 s measured: the census runs where HPO_TYPING_PYTHON is set) and env_drift.py (1.0 s recorded is the documented stub invocation, #934). Both are explained, so neither is a finding.

## Not reached (debt:D3-s1)
- sysid.py:2062 CLAMP_DROP
- tariff.py:840 CMP_BOUND
- tariff.py:994 CMP_BOUND
- tariff.py:1016 CMP_BOUND
- tariff.py:1016 CMP_BOUND
- tariff.py:1174 CMP_BOUND
- thermal_model.py:269 CMP_BOUND
- thermal_model.py:403 GUARD_OFF
- thermal_model.py:702 GUARD_OFF
- thermal_model.py:844 CMP_BOUND
- thermal_model.py:1820 CMP_BOUND
- thermal_model.py:2390 CMP_BOUND
- thermal_model.py:2390 CMP_BOUND
- thermal_model.py:2394 CMP_BOUND
- thermal_model.py:2439 CLAMP_DROP
- thermal_model.py:2445 CLAMP_DROP
- thermal_model.py:2460 CLAMP_DROP
- thermal_model.py:2727 CLAMP_DROP
- thermal_model.py:2727 CLAMP_DROP
- thermal_model.py:2730 GUARD_OFF
- thermal_model.py:2732 CLAMP_DROP
- thermal_model.py:2782 CLAMP_DROP
- thermal_model.py:2815 CMP_BOUND
- thermal_model.py:2822 CLAMP_DROP
- thermal_model.py:2874 CMP_BOUND
- thermal_model.py:2879 CLAMP_DROP
- thermal_model.py:2880 CLAMP_DROP
- thermal_model.py:3413 CMP_BOUND

DX0 matters: 0.
