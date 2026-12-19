FILES = {
 "price_feed_stale": "price_model.py coordinator.py issues.py",
 "cop_degradation": "coordinator.py", "accuracy_drift": "coordinator.py", "accuracy_drift_rolled_back": "coordinator.py",
 "freq_watchdog": "coordinator.py", "solve_failures": "coordinator.py", "solve_worker_fallback": "coordinator.py",
 "floor_return_silent": "notifier.py", "pump_mode_unreadable": "coordinator.py",
 "dhw_disinfection": "legionella.py", "dhw_legionella": "legionella.py",
 "price_currency_mismatch": "coordinator.py", "price_unit_unrecognised": "coordinator.py",
 "grid_fee": "coordinator.py", "floor_return_implausible": "slab_seed.py", "lower_floor_modelled": "coordinator.py",
 "valve_target_above_comfort": "mixing_valve.py", "comfort_band_contradiction": "coordinator.py comfort_band.py",
 "dhw_setpoint_below_disinfection": "setpoint_check.py repairs.py", "space_setpoint_unreadable": "setpoint_check.py",
 "pump_fault_hold": "fault_hold.py", "pump_mode_cooling": "supply_hold.py", "pump_write_ignored": "pump_arbiter.py",
 "store_version": "store.py", "quiet_silent_not_enforced": "setpoint_check.py quiet_windows.py",
 "dhw_minimum_above_start": "setpoint_check.py", "scenario_external_offer": "scenario_offer.py repairs.py",
}
def files_for(key):
    best = max((p for p in FILES if key.startswith(p)), key=len)
    return FILES[best]
