#!/usr/bin/env python3
"""ablate2 plus rows built as tests/features_dhw.py builds `_lim_refused` (combi store, booked cycle / user's limit).

Registration is at import time: a spawned worker re-runs this file as __mp_main__ before it calls ablate2.one.
"""
import ablate2 as ab

# name -> ("lim", price shape, outdoor degC, spec). "cycle": the test's `_lim_cycle`, hours since the last one 160 (else 48).
CYCLE = {
    "c_cycle_a": ("lim", "flat1", 0.0, {"limit": 50.0, "tap": 45.0, "cycle": True}),        # `_lim_ripe` as the test has it
    "c_cycle_b": ("lim", "cheap_night", 5.0, {"limit": 55.0, "tap": 45.0, "cycle": True}),  # other price shape, climate, limit
    "c_over_limit": ("lim", "flat1", 0.0, {"limit": 55.0, "tap": 40.0, "cycle": False}),  # b238b5881's flat-price house
}
ab.ALL.update(CYCLE)
ab.ROWS["cycle"] = CYCLE
_build = ab.build


def build(spec, jitter, seed=12345):
    if spec[0] != "lim":
        return _build(spec, jitter, seed)
    from datetime import datetime
    import numpy as np
    import heatpump_optimizer.optimizer as om
    _, price, outdoor, x = spec
    p = np.ones(96) if price == "flat1" else np.where(np.arange(96) < 32, 0.4, 2.2)
    if jitter:
        p = p * (1.0 + jitter * np.random.default_rng(seed).choice([-1.0, 1.0], size=p.size))
    cycle = dict(dhw_legionella_temp=60.0, dhw_combi_legionella_force=True) if x["cycle"] else {}
    params = om.ThermalParameters(
        dhw_enabled=True, dhw_tank_volume=200.0, dhw_min_temp=x["tap"], dhw_setpoint=x["limit"],
        dhw_windows=[(6.0, 9.0), (17.0, 22.0)], dhw_daily_consumption=150.0, max_electrical_power=6.0,
        heat_loss_coefficient=0.2, mixing_valve_mode="smart_write", dhw_combi_tank_enabled=True,
        combi_potable_volume_l=40.0, buffer_tank_volume=500.0, **({"dhw_legionella_enabled": True, **cycle} if x["cycle"] else {}))
    opt = om.HeatPumpOptimizer(om.ThermalModel(params), om.OptimizationConfig())
    state = om.ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=45.0, buffer_tank_temperature=45.0,
                            outdoor_temperature=outdoor, dhw_hours_since_legionella=160.0 if x["cycle"] else 48.0)
    inputs = om.SolveInputs(state=state, start_time=datetime(2026, 1, 15, 6, 0), forecast=om.ForecastSeries(
        prices=p, outdoor_temps=np.full(96, outdoor), wind_speeds=np.zeros(96), precipitation=np.zeros(96),
        solar_radiation=np.zeros(96)))
    return opt, inputs, float(np.mean(p))


ab.build = build

if __name__ == "__main__":
    ab.main()
