| file:line | enclosing function | kind | note |
|---|---|---|---|
| custom_components/heatpump_optimizer/accuracy.py:1485 | residual | O | stored known dhw temp |
| custom_components/heatpump_optimizer/accuracy.py:1487 | residual | N | outdoor only |
| custom_components/heatpump_optimizer/battery.py:34 | <module> | D |  |
| custom_components/heatpump_optimizer/battery.py:97 | <module> | D |  |
| custom_components/heatpump_optimizer/battery.py:391 | build | N | nameplate heat_per_cop |
| custom_components/heatpump_optimizer/const.py:191 | <module> | D |  |
| custom_components/heatpump_optimizer/coordinator.py:350 | <module> | D | import/comment |
| custom_components/heatpump_optimizer/coordinator.py:386 | <module> | D | import/comment |
| custom_components/heatpump_optimizer/coordinator.py:1270 | _async_learn_heat_span | N | outdoor only |
| custom_components/heatpump_optimizer/coordinator.py:1322 | _watch_lift | O | measured supply / dhw_reference_temp |
| custom_components/heatpump_optimizer/coordinator.py:4528 | _dhw_setpoint_sweep | T | marginal_cop dhw |
| custom_components/heatpump_optimizer/coordinator.py:4529 | _dhw_setpoint_sweep | OPEN? | DHW heat->power via power_for_heat_per_cop_kw, not dhw_power_kw (no taper) |
| custom_components/heatpump_optimizer/coordinator.py:5135 | _max_pump_rise | N | outdoor only |
| custom_components/heatpump_optimizer/coordinator.py:5328 | _cop_reference_curve | O | measured supply / dhw_reference_temp |
| custom_components/heatpump_optimizer/coordinator.py:5330 | _cop_reference_curve | O | measured supply / dhw_reference_temp |
| custom_components/heatpump_optimizer/coordinator.py:6699 | _update_current_state | D | import/comment |
| custom_components/heatpump_optimizer/coordinator.py:9114 | _capacity_caps | N | outdoor only |
| custom_components/heatpump_optimizer/coordinator.py:9115 | _capacity_caps | N | outdoor only |
| custom_components/heatpump_optimizer/coordinator.py:10808 | _run_system_identification | N | outdoor only |
| custom_components/heatpump_optimizer/coordinator.py:10857 | _battery_view | N | outdoor only |
| custom_components/heatpump_optimizer/cop_law.py:7 | <module> | D |  |
| custom_components/heatpump_optimizer/dhw_charges.py:23 | <module> | D |  |
| custom_components/heatpump_optimizer/dhw_charges.py:170 | __init__ | T |  |
| custom_components/heatpump_optimizer/dhw_charges.py:177 | _rise | TT |  |
| custom_components/heatpump_optimizer/dhw_charges.py:187 | _to_ceiling | TT |  |
| custom_components/heatpump_optimizer/dhw_charges.py:188 | _to_ceiling | TT |  |
| custom_components/heatpump_optimizer/dhw_planner.py:58 | <module> | D |  |
| custom_components/heatpump_optimizer/dhw_planner.py:59 | <module> | D |  |
| custom_components/heatpump_optimizer/dhw_planner.py:60 | <module> | D |  |
| custom_components/heatpump_optimizer/dhw_planner.py:61 | <module> | D |  |
| custom_components/heatpump_optimizer/dhw_planner.py:455 | _baseline_dhw_economics | T |  |
| custom_components/heatpump_optimizer/dhw_planner.py:464 | _baseline_dhw_economics | TT |  |
| custom_components/heatpump_optimizer/dhw_planner.py:726 | _dhw_legionella_ceilings | T |  |
| custom_components/heatpump_optimizer/dhw_planner.py:730 | _dhw_legionella_ceilings | TT |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1315 | _dhw_cop_profile | D |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1326 | _dhw_cop_profile | T |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1416 | _plan_dhw_min_cost | T |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1453 | _plan_dhw_min_cost | TT |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1516 | _plan_dhw_min_cost | TT |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1522 | _plan_dhw_min_cost | T |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1590 | _dhw_plan_temps | TT |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1738 | _repair_dhw_floor | T |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1744 | _repair_dhw_floor | TT |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1748 | _repair_dhw_floor | D | comment |
| custom_components/heatpump_optimizer/dhw_planner.py:1754 | _repair_dhw_floor | T |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1757 | _repair_dhw_floor | TT |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1848 | _clamp_dhw_to_capacity | T |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1884 | _clamp_dhw_to_capacity | TT |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1892 | _clamp_dhw_to_capacity | TT |  |
| custom_components/heatpump_optimizer/dhw_planner.py:1991 | _apply_dhw_min_run | TT |  |
| custom_components/heatpump_optimizer/dhw_planner.py:2024 | _dhw_raise_fits | TT |  |
| custom_components/heatpump_optimizer/dhw_planner.py:2145 | retained_fraction | T |  |
| custom_components/heatpump_optimizer/dhw_planner.py:2148 | retained_fraction | TT |  |
| custom_components/heatpump_optimizer/dhw_planner.py:2169 | retained_fraction | TT |  |
| custom_components/heatpump_optimizer/dhw_planner.py:2178 | retained_fraction | TT |  |
| custom_components/heatpump_optimizer/flow_lift.py:3 | <module> | D |  |
| custom_components/heatpump_optimizer/flow_meter.py:33 | <module> | D |  |
| custom_components/heatpump_optimizer/flow_meter.py:335 | space_reference_cop | D |  |
| custom_components/heatpump_optimizer/flow_meter.py:343 | space_reference_cop | N | outdoor only |
| custom_components/heatpump_optimizer/flow_meter.py:344 | space_reference_cop | O | measured supply |
| custom_components/heatpump_optimizer/flow_meter.py:347 | dhw_reference_temp | D |  |
| custom_components/heatpump_optimizer/flow_meter.py:350 | dhw_reference_temp | D |  |
| custom_components/heatpump_optimizer/flow_meter.py:353 | dhw_reference_temp | D |  |
| custom_components/heatpump_optimizer/heat_price.py:7 | <module> | D |  |
| custom_components/heatpump_optimizer/heat_price.py:11 | <module> | D |  |
| custom_components/heatpump_optimizer/heat_price.py:50 | space_cops | OPEN? | compute_cop(flow_temp=buffer temp) direct, no charging_outlet_c offset / marginal_cop |
| custom_components/heatpump_optimizer/heat_price.py:64 | dhw_cops | D |  |
| custom_components/heatpump_optimizer/heat_price.py:72 | dhw_cops | T | follows _dhw_cop_profile |
| custom_components/heatpump_optimizer/hybrid_source.py:325 | _cops_at_tank | S | marginal_cop buffer |
| custom_components/heatpump_optimizer/optimizer.py:104 | <module> | D | import/doc/comment |
| custom_components/heatpump_optimizer/optimizer.py:111 | <module> | D | import/doc/comment |
| custom_components/heatpump_optimizer/optimizer.py:115 | <module> | D | import/doc/comment |
| custom_components/heatpump_optimizer/optimizer.py:116 | <module> | D | import/doc/comment |
| custom_components/heatpump_optimizer/optimizer.py:964 | _settlement_schedule | N | outdoor-only/steady COP |
| custom_components/heatpump_optimizer/optimizer.py:978 | _l | N | outdoor-only/steady COP |
| custom_components/heatpump_optimizer/optimizer.py:1178 | _pump_unreachable | S | buffer via marginal_cop / _reference_cop |
| custom_components/heatpump_optimizer/optimizer.py:1251 | _reference_cop | S | buffer via marginal_cop / _reference_cop |
| custom_components/heatpump_optimizer/optimizer.py:1991 | _combi_dhw_exo | TT | simulate_dhw_only |
| custom_components/heatpump_optimizer/optimizer.py:3612 | _refill_law | V | untapered stored-kWh valuation |
| custom_components/heatpump_optimizer/optimizer.py:3622 | _refill_law | D | import/doc/comment |
| custom_components/heatpump_optimizer/optimizer.py:3627 | _refill_law | V | untapered stored-kWh valuation |
| custom_components/heatpump_optimizer/optimizer.py:3630 | _bought_back | V | untapered stored-kWh valuation |
| custom_components/heatpump_optimizer/optimizer.py:3634 | _bought_back | D | import/doc/comment |
| custom_components/heatpump_optimizer/optimizer.py:3635 | _bought_back | V | untapered stored-kWh valuation |
| custom_components/heatpump_optimizer/optimizer.py:3660 | _terminal_row_cost | D | import/doc/comment |
| custom_components/heatpump_optimizer/optimizer.py:4031 | _terminal_cost | D | import/doc/comment |
| custom_components/heatpump_optimizer/optimizer.py:4050 | _terminal_cost | N | outdoor-only/steady COP |
| custom_components/heatpump_optimizer/optimizer.py:4054 | _terminal_cost | S | buffer via marginal_cop / _reference_cop |
| custom_components/heatpump_optimizer/optimizer.py:4090 | _terminal_cost | V | untapered stored-kWh valuation |
| custom_components/heatpump_optimizer/optimizer.py:5426 | _tighten_buffer_caps | S | buffer via marginal_cop / _reference_cop |
| custom_components/heatpump_optimizer/optimizer.py:5432 | _tighten_buffer_caps | S | buffer via marginal_cop / _reference_cop |
| custom_components/heatpump_optimizer/optimizer.py:6324 | net | S | buffer via marginal_cop / _reference_cop |
| custom_components/heatpump_optimizer/optimizer.py:6327 | net | S | buffer via marginal_cop / _reference_cop |
| custom_components/heatpump_optimizer/optimizer.py:6381 | _deferred_energy_cost | N | outdoor-only/steady COP |
| custom_components/heatpump_optimizer/optimizer.py:6393 | _deferred_energy_cost | D | import/doc/comment |
| custom_components/heatpump_optimizer/optimizer.py:6418 | _capped | V | marginal_cop(store) over tanks; stored-kWh valuation |
| custom_components/heatpump_optimizer/optimizer.py:6424 | _deferred_energy_cost | V | untapered stored-kWh valuation |
| custom_components/heatpump_optimizer/optimizer.py:6530 | _compute_baseline_power | S | buffer via marginal_cop / _reference_cop |
| custom_components/heatpump_optimizer/sensor.py:710 | native_value | N |  |
| custom_components/heatpump_optimizer/sensor.py:1796 | _modelled_cop | N |  |
| custom_components/heatpump_optimizer/sysid.py:291 | _valve_drive | D |  |
| custom_components/heatpump_optimizer/sysid.py:304 | _valve_drive | N |  |
| custom_components/heatpump_optimizer/thermal_model.py:51 | <module> | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:442 | _flow_curve_values | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:454 | _flow_curve_values | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:585 | _flow_curve_values | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2241 | combi_dhw_net_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2249 | combi_dhw_net_kw | TT | forward law |
| custom_components/heatpump_optimizer/thermal_model.py:2254 | dhw_charge_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2255 | dhw_charge_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2258 | dhw_charge_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2259 | dhw_charge_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2261 | dhw_charge_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2262 | dhw_charge_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2569 | partload_factor | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2580 | heat_per_cop_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2595 | power_for_heat_per_cop_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2598 | power_for_heat_per_cop_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2629 | refill_power_kwh | V | refill_power_kwh def/body |
| custom_components/heatpump_optimizer/thermal_model.py:2631 | refill_power_kwh | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2639 | refill_power_kwh | V | refill_power_kwh def/body |
| custom_components/heatpump_optimizer/thermal_model.py:2644 | added_power_for_heat_per_cop_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2656 | added_power_for_heat_per_cop_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2657 | added_power_for_heat_per_cop_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2660 | dhw_cap_per_cop_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2667 | dhw_cap_per_cop_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2671 | dhw_heat_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2675 | dhw_heat_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2679 | dhw_power_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2682 | dhw_power_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2683 | dhw_power_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2686 | dhw_added_power_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2689 | dhw_added_power_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2691 | dhw_added_power_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2692 | dhw_added_power_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2695 | delivered_heat_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2697 | delivered_heat_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:2702 | delivered_heat_kw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3196 | compute_cop | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3228 | compute_cop | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3266 | _cop_law | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3287 | _cop_law | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3313 | lift_factor | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3315 | lift_factor | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3319 | lift_factor | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3322 | flow_lift_factor | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3334 | marginal_cop | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3347 | marginal_cop | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3357 | marginal_cop | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3364 | marginal_cop | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3365 | marginal_cop | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3369 | marginal_cop | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3371 | marginal_cop | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3373 | compute_cop_dhw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3389 | compute_cop_dhw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3392 | compute_cop_dhw | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3600 | simulate_dhw_step | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3611 | simulate_dhw_step | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3626 | simulate_dhw_step | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3627 | simulate_dhw_step | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3632 | simulate_dhw_step | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3637 | simulate_dhw_only | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3657 | simulate_dhw_only | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3668 | extend_dhw_temps | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:3680 | extend_dhw_temps | TT | forward law |
| custom_components/heatpump_optimizer/thermal_model.py:3687 | extend_dhw_temps | T | marginal_cop dhw |
| custom_components/heatpump_optimizer/thermal_model.py:3690 | extend_dhw_temps | TT | forward law |
| custom_components/heatpump_optimizer/thermal_model.py:3742 | _simulate_step_single | S | buffer |
| custom_components/heatpump_optimizer/thermal_model.py:3749 | _simulate_step_single | S | buffer |
| custom_components/heatpump_optimizer/thermal_model.py:3840 | _simulate_step_two_zone | S | buffer |
| custom_components/heatpump_optimizer/thermal_model.py:3850 | _simulate_step_two_zone | S | buffer |
| custom_components/heatpump_optimizer/thermal_model.py:4006 | simulate_step | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:4083 | simulate_step | N | outdoor only |
| custom_components/heatpump_optimizer/thermal_model.py:4333 | _batch_cop | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:4342 | _batch_cop | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:4351 | _batch_cop | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:4376 | _batch_cop | D |  |
| custom_components/heatpump_optimizer/thermal_model.py:4417 | simulate_trajectory_batch | S | buffer |
| custom_components/heatpump_optimizer/thermal_model.py:4522 | simulate_trajectory_batch | D | comment |
| custom_components/heatpump_optimizer/thermal_model.py:4524 | simulate_trajectory_batch | S | buffer |
| custom_components/heatpump_optimizer/thermal_model.py:4589 | simulate_trajectory_batch | S | buffer |
| custom_components/heatpump_optimizer/thermal_model.py:4745 | simulate_trajectory_with_dhw | TT | forward law |
| custom_components/heatpump_optimizer/valve_store.py:37 | charging_outlet_c | D |  |
| custom_components/heatpump_optimizer/wood_fuel.py:707 | wood_fuel_from_parts | N | outdoor only |

Counts: D=99, N=18, O=5, OPEN?=2, S=16, T=13, TT=22, V=9 (total 184)
