#!/usr/bin/env python3
"""ablate2 plus tests/features_plan.py's R12-SEAM-solver-tank-credit houses, built with tests/plant_cells.py.

Registration is at import time: a spawned worker re-runs this file as __mp_main__ before it calls ablate2.one.
Extra ``hits`` entries: cap_rounds, repair_spent (evaluations after the repair / before it, less 1), late_kWh.
"""
import ablate2 as ab

# name -> ("cell", buffer litres, heat loss, outdoor degC, price shape, comfort ceiling)
QUIET = {
    "c_quiet": ("cell", 300.0, 0.2, 0.0, "night", 21.3),    # `_cbs_tail`'s cell scoring 121.0 / 146.4
    "c_quiet_b": ("cell", 1000.0, 0.2, 0.0, "night", 23.0),  # `_cbs_big`, the 1000 L store
    "c_spend": ("cell", 250.0, 0.22, 9.0, "dips", 21.3),     # `_cbs_dips`, the "slow house"
}
ab.ALL.update(QUIET)
ab.ROWS["quiet"] = QUIET
_build = ab.build


def build(spec, jitter, seed=12345):
    if spec[0] != "cell":
        return _build(spec, jitter, seed)
    from datetime import datetime
    import numpy as np
    import heatpump_optimizer.optimizer as om
    import heatpump_optimizer.dhw_charges as dc
    from plant_cells import cell_plant, cell_state
    from profiles import solve_inputs
    _, volume, loss, outdoor, shape, ceiling = spec
    half = np.arange(48) / 4 % 12
    p = (np.where(np.arange(48) < 16, 0.5, 1.5) if shape == "night"
         else np.where((half > 2) & (half < 5), 0.4, 1.4))
    if jitter:
        p = p * (1.0 + jitter * np.random.default_rng(seed).choice([-1.0, 1.0], size=p.size))
    opt = om.HeatPumpOptimizer(
        om.ThermalModel(cell_plant("pump outlet 55 C, combi", buffer_tank_volume=volume, buffer_max_temp=70.0,
                                   pump_max_outlet_c=55.0, heat_loss_coefficient=loss)),
        om.OptimizationConfig(horizon_hours=12, time_step_minutes=15, target_temp=21.0, min_temp=20.7, max_temp=ceiling))
    if shape == "dips":  # `_cbs_worked` ranks equal prices late first
        ranked = om._price_ranked_start
        om._price_ranked_start = lambda prices, *a: ranked(prices - 1e-9 * np.arange(len(prices)), *a)

    cap_round, repair, optimize = dc.cap_round, om.HeatPumpOptimizer._repair_throttled_buffer_caps, opt.optimize

    def counted_round(*a, **k):
        ab.HITS["cap_rounds"] += 1
        return cap_round(*a, **k)

    def measured_repair(self, *a, **k):
        first = self._evaluations
        got = repair(self, *a, **k)
        ab.HITS["repair_spent"] = round((self._evaluations - first) / max(first, 1), 3)
        return got

    def solved(**k):
        ab.HITS.setdefault("cap_rounds", 0)
        res = optimize(**k)
        charged = np.flatnonzero(np.asarray(res.dhw_power_schedule) > 1e-6)
        ab.HITS["late_kWh"] = round(float(np.sum(res.power_schedule[charged[-1] + 1:]) / 4), 3) if charged.size else 0.0
        return res
    ab.HITS["cap_rounds"] = 0
    dc.cap_round, om.HeatPumpOptimizer._repair_throttled_buffer_caps, opt.optimize = counted_round, measured_repair, solved
    inputs = solve_inputs(initial_state=cell_state(50.0, None), prices=p, outdoor_temps=np.full(48, outdoor),
                          wind_speeds=np.zeros(48), precipitation=np.zeros(48), solar_radiation=np.zeros(48),
                          start_time=datetime(2026, 1, 15))
    return opt, inputs, float(np.mean(p))


ab.build = build

if __name__ == "__main__":
    ab.main()
