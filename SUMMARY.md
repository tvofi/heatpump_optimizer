STATUS: FINAL
# R12 pre-intake finder: D2 slice 2 of 3

Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (detached worktree, every read and harness).
Slice: `dev/audit/config/scopes.json` D2 has `seats` [s1, s2, s3]; slice k=2 owns index 1 = seat `s2`, step `M2` (COP and derates).
Enumerator: `python3 tools/audit/enumerate.py d2-identities --cells | grep '^M2'` -> **universe=39 examined=39**.
Findings: 6 (findings.jsonl). Harness copies under `harnesses/`; each harness's in-tree path is `dev/audit/rounds/round12/D2/<name>` and runs from the baseline root with `PYTHONPATH=tests/hastub:.`.
Security/privacy (DX0) findings: 0.

Method: four parallel sub-seats (one per identity group) each drove the production symbols across each cell's sweep in its own detached worktree at the baseline; the coordinator re-ran every finding's harness at baseline and under its perturbation (readings quoted in findings.jsonl) and reverted every production edit.

## Findings index
- D2-k2-1 (medium): part-load derate applied after the resistive floor -> delivered COP < 1 (thermal_model partload / heat_price.derated_cops).
- D2-k2-2 (low): COP map validation admits cells above the Carnot COP (cop_law._grid_refusal).
- D2-k2-3 (high): capacity-envelope cap converted at a COP other than the evidence's (no tank lift on valve plants; per-bucket outdoor) -> plan under-heats, labelled comfort_floor (coordinator._capacity_caps).
- D2-k2-4 (medium): both-step heating leg commanded at step-average level in a shortened leg (pump_arbiter vs duty_legs).
- D2-k2-5 (medium): both-step space share collapsed onto hot water still priced (duty_legs.availability).
- D2-k2-6 (low): two-leg part-load factor read at each channel's own draw, not the combined level (thermal_model heat_per_cop_kw callers).

## Coverage gaps (all cells examined; gaps are within-cell sweep limits)
- cop_map installs not swept for capacity-envelope or map+curve priced inputs; map monotonicity checked on monotone maps only.
- cop_reference_temp / cop_flow_reference_temp not varied (dataclass defaults, no config key).
- capacity-envelope: _fold_capacity_envelope driven directly (frost gating emulated); COP-sensor path, two-zone, DHW sharing the cap, fuse guard, quiet windows not covered.
- priced-inputs: coordinator _share/served_leg path not driven (duty_legs.plan_legs with default LegRule); learned leg rule not exercised.
- Carnot band: the tree states no numeric Carnot-fraction band; [1/COP_Carnot, 1] used, water temperature as hot side.

## Leads (not findings, no harness)
- cop_law.carnot_ratio exceeds 1 if cop_reference_temp >= cop_flow_reference_temp - 1 (not settable today).
- compute_cop ignores flow_temp on a direct plant with flow_curve_cop off (documented in marginal_cop).
- optimizer _pump_unreachable/_held_unreachable reference ceiling ignores envelope caps (M3 savings identity).
- classify_space_steps: no capacity reason code for a running step held at a positive cap.
- pump_arbiter._heat_ceiling_c: return unit writes the default 55 C heating ceiling unchanged as a return target (D16).
- duty_legs to_space collapse leaves a <5 min hot-water share unserved (D16/M3).

## Per-cell coverage (non-findings are the `pass` rows, with their executed numbers)

| cell | examined | result | executed number | harness |
|---|---|---|---|---|
| M2 carnot-band \| shoulder | yes | fail (low side, d=0.45 only) -> D2-k2 partload finding | band_hi=0, eta_max=0.906956, band_lo=77, cop_eff_min=0.953885 | m2_copcarnot_sweep.py |
| M2 carnot-band \| summer_cool | yes | pass | band_hi=0, eta_max=0.936739, band_lo=0 | m2_copcarnot_sweep.py |
| M2 carnot-band \| summer_warm | yes | pass | band_hi=0, eta_max=0.953633, band_lo=0 | m2_copcarnot_sweep.py |
| M2 carnot-band \| winter_cold | yes | fail -> partload finding + map finding | band_lo=8511 (d0.45), sim_dhw d0.05/0.10/0.15 = 15/29/56 of 288; super_carnot_typo=127 of 672 | m2_copcarnot_sweep.py, m2_copcarnot_partload_floor.py, m2_copcarnot_map_admits.py |
| M2 carnot-band \| winter_mild | yes | fail (low side, d=0.45 only) -> partload finding | band_lo=147, cop_eff_min=0.930226 | m2_copcarnot_sweep.py |
| M2 cop-monotone \| shoulder | yes | pass | mono_viol=0 | m2_copcarnot_sweep.py |
| M2 cop-monotone \| summer_cool | yes | pass | mono_viol=0 | m2_copcarnot_sweep.py |
| M2 cop-monotone \| summer_warm | yes | pass | mono_viol=0 | m2_copcarnot_sweep.py |
| M2 cop-monotone \| winter_cold | yes | pass | mono_viol=0 | m2_copcarnot_sweep.py |
| M2 cop-monotone \| winter_mild | yes | pass | mono_viol=0 | m2_copcarnot_sweep.py |

Notes (cop/carnot): the tree states no numeric Carnot-fraction band; the band used is [1/COP_Carnot, 1] (resistive floor, thermal_model.py:3252; Carnot bound). Monotone sweep: outdoor series + 0.01 K grid, flow 20..80 C by 0.25 K, nominal {1.5,3.5,6.0} x scale {0.5,1.0,1.6}, laws compute_cop / flow-curve bias -15/0/+15 / valve / compute_cop_dhw / _batch_cop / map (both defrost switches). Positive controls: --scale-max 2.0 gives band_hi>0 in all climates; removing the carnot_ratio outdoor cap gives mono_viol 8604/59922/175527 (shoulder/summer_cool/summer_warm). Gaps: eta uses water temperature as hot side (lenient); map monotonicity checked only on monotone maps. Lead (priced-inputs): compute_cop ignores flow_temp on a direct plant with flow_curve_cop off (documented in marginal_cop docstring).


| cell | examined | result | executed number | harness |
|---|---|---|---|---|
| M2 derate-unit-interval \| climate=shoulder | yes | pass | violations=0 of 5497729; max_jump=3.592e-10; max_jump_cop_rel=4.622e-10 | m2_derate_unit_interval.py --climate shoulder |
| M2 derate-unit-interval \| climate=summer_cool | yes | pass | violations=0 of 4927224; max_jump=3.592e-10 | m2_derate_unit_interval.py --climate summer_cool |
| M2 derate-unit-interval \| climate=summer_warm | yes | pass | violations=0 of 5785404; max_jump=3.592e-10 | m2_derate_unit_interval.py --climate summer_warm |
| M2 derate-unit-interval \| climate=winter_cold | yes | pass | violations=0 of 5209484; max_jump=3.592e-10 | m2_derate_unit_interval.py --climate winter_cold |
| M2 derate-unit-interval \| climate=winter_mild | yes | pass | violations=0 of 4639834; max_jump=3.592e-10 | m2_derate_unit_interval.py --climate winter_mild |

Notes (derate): drives defrost.DefrostDerate.factor/derate_from_duty/summary, ThermalModel._derate_factor, compute_cop/_batch_cop/compute_cop_dhw (learner ratio, 6 law arms), partload_factor, flow_lift_factor, cop_law.carnot_ratio, coordinator._capacity_caps/p_max; 76 learner states incl. adversarial stores; humidity 0..100 + None/NaN/-10/150. Tolerance 0 for bounds, 1e-6 for continuity. Null control null_empty_nonunit=0 in all cells. Sensitivity: --perturb max (DERATE_MAX=1.05) winter_mild violations 0 -> 382050; --perturb step max_jump 3.592e-10 -> 4.491e-01. Bounds held: defrost [0.55,1]; partload [0.5,1]; flow_lift [0.25,1]; capacity cap/p_max [0.6,1]. Gaps: cop_reference_temp / cop_flow_reference_temp not varied (dataclass defaults, no config key). Lead: carnot_ratio would exceed 1 if cop_reference_temp >= cop_flow_reference_temp-1 (not settable today; cop_law.py:carnot_ratio).


| cell | examined | result | executed number (valve same/shifted ; direct same/shifted ; valve min_ratio) | harness |
|---|---|---|---|---|
| M2 capacity-envelope \| climate=shoulder compressor_modulation=auto | yes | fail | 6014/6004 ; 0/0 ; 0.6000 | m2_capacity_envelope.py |
| M2 capacity-envelope \| climate=shoulder compressor_modulation=modulating | yes | fail | 6014/6004 ; 0/0 ; 0.6000 | m2_capacity_envelope.py |
| M2 capacity-envelope \| climate=shoulder compressor_modulation=on_off | yes | fail | 5722/5712 ; 0/0 ; 0.6000 | m2_capacity_envelope.py |
| M2 capacity-envelope \| climate=summer_cool compressor_modulation=auto | yes | pass | 0/0 ; 0/0 ; 0.6094 | m2_capacity_envelope.py |
| M2 capacity-envelope \| climate=summer_cool compressor_modulation=modulating | yes | pass | 0/0 ; 0/0 ; 0.6094 | m2_capacity_envelope.py |
| M2 capacity-envelope \| climate=summer_cool compressor_modulation=on_off | yes | pass | 0/0 ; 0/0 ; 0.6094 | m2_capacity_envelope.py |
| M2 capacity-envelope \| climate=summer_warm compressor_modulation=auto | yes | pass | 0/0 ; 0/0 ; 0.6098 | m2_capacity_envelope.py |
| M2 capacity-envelope \| climate=summer_warm compressor_modulation=modulating | yes | pass | 0/0 ; 0/0 ; 0.6098 | m2_capacity_envelope.py |
| M2 capacity-envelope \| climate=summer_warm compressor_modulation=on_off | yes | pass | 0/0 ; 0/0 ; 0.6098 | m2_capacity_envelope.py |
| M2 capacity-envelope \| climate=winter_cold compressor_modulation=auto | yes | fail | 44696/34962 ; 978/784 ; 0.7143 | m2_capacity_envelope.py |
| M2 capacity-envelope \| climate=winter_cold compressor_modulation=modulating | yes | fail | 44696/34962 ; 978/784 ; 0.7143 | m2_capacity_envelope.py |
| M2 capacity-envelope \| climate=winter_cold compressor_modulation=on_off | yes | fail | 44696/34962 ; 978/784 ; 0.7143 | m2_capacity_envelope.py |
| M2 capacity-envelope \| climate=winter_mild compressor_modulation=auto | yes | fail | 15714/13742 ; 0/16 ; 0.6387 | m2_capacity_envelope.py |
| M2 capacity-envelope \| climate=winter_mild compressor_modulation=modulating | yes | fail | 15714/13742 ; 0/16 ; 0.6387 | m2_capacity_envelope.py |
| M2 capacity-envelope \| climate=winter_mild compressor_modulation=on_off | yes | fail | 15359/13441 ; 0/16 ; 0.6387 | m2_capacity_envelope.py |

Notes (capacity): all 9 failing cells are one mechanism (finding above). Summer cells pass as written (demand below cap) though the ~0.61 ratio shows the same understatement. Non-findings: power_for_heat_per_cop_kw inverts heat_per_cop_kw exactly (--perturb forget1: direct min_ratio 1.0000); caps_under_run_floor=0 over all 60 arms; levels_clamped maps on_off->clamp; plan COP law matches simulate_step 30/30; defrost arm adds no violation. Gaps: cop_map installs not swept; flow-curve COP on direct plants not exercised; two-zone / DHW sharing cap / fuse guard / quiet windows not covered; _fold_capacity_envelope driven directly (frost gating emulated), COP-sensor path not run. Leads: optimizer _pump_unreachable/_held_unreachable reference ceiling ignores envelope caps (M3 savings); classify_space_steps gives no capacity code for a running step held at a positive cap. Severity note: capacity_curve_enabled defaults False (opt-in learner); bounded by 0.6*p_max floor.


| cell | examined | result | executed number (sub-floor/over viol, cost_gap, both_shortfall, space_dropped) | harness |
|---|---|---|---|---|
| M2 priced-inputs-surface \| space_setpoint_unit=flow compressor_modulation=auto | yes | fail (both-step level, collapse) | viol 0/480, gap 0; shortfall 0.4710; dropped 2 (0.60 kWh) | m2_priced_surface.py, m2_priced_bothstep.py |
| M2 priced-inputs-surface \| space_setpoint_unit=flow compressor_modulation=modulating | yes | fail (both-step level, collapse) | viol 0, gap 0; shortfall 0.4374; dropped 4 (1.24 kWh) | same |
| M2 priced-inputs-surface \| space_setpoint_unit=flow compressor_modulation=on_off | yes | fail (both-step level, collapse) | viol 0, gap 0; shortfall 0.4710; dropped 2 | same |
| M2 priced-inputs-surface \| space_setpoint_unit=indoor compressor_modulation=auto | yes | fail (collapse only) | viol 0, gap 0; shortfall n/a (no level written); dropped 2 | same |
| M2 priced-inputs-surface \| space_setpoint_unit=indoor compressor_modulation=modulating | yes | fail (collapse only) | viol 0, gap 0; dropped 4 | same |
| M2 priced-inputs-surface \| space_setpoint_unit=indoor compressor_modulation=on_off | yes | fail (collapse only) | viol 0, gap 0; dropped 2 | same |
| M2 priced-inputs-surface \| space_setpoint_unit=return compressor_modulation=auto | yes | fail (both-step level, collapse) | viol 0, gap 0; shortfall 0.4710; dropped 2 | same |
| M2 priced-inputs-surface \| space_setpoint_unit=return compressor_modulation=modulating | yes | fail (both-step level, collapse) | viol 0, gap 0; shortfall 0.4374; dropped 4 | same |
| M2 priced-inputs-surface \| space_setpoint_unit=return compressor_modulation=on_off | yes | fail (both-step level, collapse) | viol 0, gap 0; shortfall 0.4710; dropped 2 | same |

Part-load two-leg overstatement on every cell only with a derate configured (0.0658 on_off/auto, 0.1083 modulating).

Priced-input classification. Modelled terms: outdoor temperature; humidity via learned defrost derate; cop_scale (learned); flow temperature (curve + learned bias under opt-in flow_curve_cop, or buffer temperature behind a throttling valve); DHW COP at tank temperature; min/max power from solve_band; clamp_planned_levels from compressor_modulation (on_off clamps, modulating not, auto follows probe); capacity envelope (opt-in). Documented constants: cop_nominal, rating 7 C, slope 0.025, floor 0.3, cap 1.5, 35 C flow reference, resistive floor 1.0, start price, part-load derate (config, default 0). Out of scope: cop_map (opt-in); PV, grid fee, capacity tariff (M4). The setpoint unit enters none of the priced terms (ThermalParameters/OptimizationConfig fingerprint diff "none" on every cell).

Non-findings (priced): `m2_priced_surface.py`: priced_diff only clamp_planned_levels on modulating cells; clamped cells 0 steps in (0.1, p_min) or above p_max over 480 steps; cost_gap 0.000e+00 on all cells; `--perturb` moves subfloor_steps_any 0 -> 64. Auto resolution: switch+setpoint clamped=True, with frequency sensor False, setpoint alone False, all units. `m2_priced_supply.py`: emitter_excess_k max 3.176 K on 1 step (summer_cool), energy-weighted COP overstatement 0.0030-0.0031 vs 1% tolerance; priced_cop_hash identical across units. Gaps: coordinator path through _share/served_leg not driven (duty_legs.plan_legs under default LegRule used); learned leg rule not exercised; inlet reading absent (FLOW_HOLD fallback); cop_map + curve not swept. Leads: return unit writes default 55 C heating ceiling unchanged as a return target (pump_arbiter._heat_ceiling_c; D16); to_space collapse leaves a <5 min hot-water share unserved (D16/M3).
