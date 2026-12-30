# RESULT: ciproxy-brc-820242c6-mut

head=820242c65bb0f6e8631a0d9b985768e3d2442776
target=820242c65bb0f6e8631a0d9b985768e3d2442776
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=541474eda5339147295584fd79615d2a54bb2380

mutation rc=1 (4 s, logs/000.log)
mutation rc=1 (1 of 1 steps)

    the last lines:
    | MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory:
    |     - custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._plumbing_errors BOOLOP 0aafcf81: disposition names no site the inventory generates (old pin '        if params.one_store and params.buffer_max_temp < params.dhw_setpoint:')
    |     - custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._plumbing_errors CMP_BOUND 0aafcf81: disposition names no site the inventory generates (old pin '        if params.one_store and params.buffer_max_temp < params.dhw_setpoint:')
    |     - custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._plumbing_errors GUARD_OFF 0aafcf81: disposition names no site the inventory generates (old pin '        if params.one_store and params.buffer_max_temp < params.dhw_setpoint:')
    |     - custom_components/heatpump_optimizer/config_flow.py:_field_marker RETURN_DEL 384ba4e5: disposition names no site the inventory generates (old pin '    return (vol.Required if row.required else vol.Optional)(row.key, default=value)')
    |     - custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._start_anchor GUARD_OFF 0284f7ec: disposition names no site the inventory generates (old pin '        if not self.model.params.several_zones:')
    |     - custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.dhw_cycle_temp CLAMP_DROP 50f2fd53: disposition names no site the inventory generates (old pin '        return None if target is None else max(self.dhw_tank_setpoint, target + self.dhw_cycle_headroom_c)')
    |     - custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.dhw_cycle_temp RETURN_DEL 50f2fd53: disposition names no site the inventory generates (old pin '        return None if target is None else max(self.dhw_tank_setpoint, target + self.dhw_cycle_headroom_c)')
    |     - custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.dhw_tank_setpoint CLAMP_DROP 54bd3464: disposition names no site the inventory generates (old pin '        return min(want, *(c for c in (self.buffer_max_temp, self.pump_max_outlet_c) if c is not None))')
    |     - custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.dhw_tank_setpoint RETURN_DEL 54bd3464: disposition names no site the inventory generates (old pin '        return min(want, *(c for c in (self.buffer_max_temp, self.pump_max_outlet_c) if c is not None))')
    |     - custom_components/heatpump_optimizer/thermal_model.py:_step_horizon GUARD_OFF ee8c1f9e: disposition names no site the inventory generates (old pin '    if measured_kw is not None:')
    |     - custom_components/heatpump_optimizer/thermal_model.py:_step_horizon RETURN_DEL f8b8b381: disposition names no site the inventory generates (old pin '    return _nzone_pump_heat(model, power, power if level_kw is None else level_kw, weather), weather')
    |     - custom_components/heatpump_optimizer/valve_store.py:_straight_flows BOOLOP b38ba568: disposition names no site the inventory generates (old pin '    if p.slab_fed_direct and not p.nzone_active:')
    |     - custom_components/heatpump_optimizer/valve_store.py:_straight_flows GUARD_OFF b38ba568: disposition names no site the inventory generates (old pin '    if p.slab_fed_direct and not p.nzone_active:')
    |     - custom_components/heatpump_optimizer/zone_physics.py:nzone_substeps CLAMP_DROP 3d9430f5: disposition names no site the inventory generates (old pin '    return max(1, math.ceil(worst * dt_hours / EULER_MONOTONE_MAX_RATIO))')
    |     - custom_components/heatpump_optimizer/zone_physics.py:nzone_substeps CLAMP_DROP 497e0aeb: disposition names no site the inventory generates (old pin '    worst = max(tanks, float((np.array(zone_conductances(p)) / zones.c_node).max()))')
    |     - custom_components/heatpump_optimizer/zone_physics.py:nzone_substeps CLAMP_DROP 49c27190: disposition names no site the inventory generates (old pin '        worst = max(worst, house_emitters(p).stiffness)')
    |     - custom_components/heatpump_optimizer/zone_physics.py:nzone_substeps CLAMP_DROP 939fe978: disposition names no site the inventory generates (old pin '        tanks = max(tanks, ua / c_w)')
    |     - custom_components/heatpump_optimizer/zone_physics.py:nzone_substeps GUARD_OFF 99adaacb: disposition names no site the inventory generates (old pin '        if tanks_coupled(p):')
    |     - custom_components/heatpump_optimizer/zone_physics.py:nzone_substeps GUARD_OFF a594d48b: disposition names no site the inventory generates (old pin '    if two_tank:')
    |     - custom_components/heatpump_optimizer/zone_physics.py:nzone_substeps GUARD_OFF dc786800: disposition names no site the inventory generates (old pin '    if not p.nzone_active:')
    |     - custom_components/heatpump_optimizer/zone_physics.py:nzone_substeps RETURN_DEL 3d9430f5: disposition names no site the inventory generates (old pin '    return max(1, math.ceil(worst * dt_hours / EULER_MONOTONE_MAX_RATIO))')
NOTE the plan names no closures, no coverage, no stress: ask another record or GitHub for these
REASON: mutation rc=1: - custom_components/heatpump_optimizer/zone_physics.py:nzone_substeps RETURN_DEL 3d9430f5: disposition names no site the inventory generates (old pin '    return max(1, math.ceil(worst * dt_hours / EULER_MONOTONE_MAX_RATIO))')
VERDICT: INCOMPLETE
