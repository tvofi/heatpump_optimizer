#!/usr/bin/env python3
"""Reviewer's instrument (not the finder's): does _co_optimize's replanned hot-water candidate
(optimizer.py, `if score < best_score - 1e-9`) rank on a score that omits the walk's hot-water
shortfall, and would the priced ranking (objective + hot_water_breach_cost x price_weight) decide it
differently?  Run from a tree's root with PYTHONPATH=tests/hastub:tests:custom_components."""
from __future__ import annotations

import sys
from datetime import datetime, timezone

import numpy as np

import heatpump_optimizer.optimizer as om
from heatpump_optimizer.dhw_planner import hot_water_breach_cost
from profiles import solve_inputs

real = om.HeatPumpOptimizer._co_optimize
LOG: list[str] = []


def walk_cost(self, h, space, dhw, req, draw_rates):
    walk = self.model.simulate_trajectory_with_dhw(
        initial_state=h.initial_state, space_power_schedule=space, dhw_power_schedule=dhw,
        weather=om.WeatherSeries.from_horizon(h), step_hours=h.step_hours, dt_hours=h.dt,
        dhw_draw_rates=draw_rates, valve_targets=h.valve_targets)
    return hot_water_breach_cost(req, walk[4], h.prices) * self.config.price_weight


def wrapped(self, h, *, space_power, dhw_power, status, best_score, solve_space, p_max, planner, draw_rates):
    seen = {}
    req_in = None if self._dhw_requirement is None else np.array(self._dhw_requirement, dtype=float)

    def spy(*a, **k):
        out = solve_space(*a, **k)
        seen["cand"] = (np.asarray(a[0], dtype=float), out)
        return out
    res = real(self, h, space_power=space_power, dhw_power=dhw_power, status=status, best_score=best_score,
               solve_space=spy, p_max=p_max, planner=planner, draw_rates=draw_rates)
    if "cand" not in seen or req_in is None:
        LOG.append("  co_optimize: no scored candidate")
        return res
    replanned, (cand_space, _st, score) = seen["cand"]
    req_c = np.array(self._dhw_requirement, dtype=float)
    rates = draw_rates if draw_rates is not None else self.model.dhw_draw_rates(np.asarray(h.step_hours, dtype=float) % 24.0)
    b_in = walk_cost(self, h, np.asarray(space_power, dtype=float), np.asarray(dhw_power, dtype=float), req_in, rates)
    b_c = walk_cost(self, h, np.asarray(cand_space, dtype=float), replanned, req_c, rates)
    adopted_unpriced = score < best_score - 1e-9
    adopted_priced = score + b_c < best_score + b_in - 1e-9
    LOG.append(f"  co_optimize: incumbent score {best_score:.4f} breach {b_in:.4f} | candidate score {score:.4f} "
               f"breach {b_c:.4f} | adopted unpriced {adopted_unpriced} priced {adopted_priced}"
               + ("  <-- DIFFERS" if adopted_unpriced != adopted_priced else ""))
    return res


om.HeatPumpOptimizer._co_optimize = wrapped
_MOD = {"min_electrical_power": 0.53, "max_electrical_power": 3.0}
ROWS = [
    ("separate store, no buffer", {"dhw_enabled": True, "dhw_tank_volume": 200.0}),
    ("separate store, 750 l buffer behind a valve",
     {"dhw_enabled": True, "dhw_tank_volume": 200.0, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}),
    ("separate store, two zones, buffer behind a valve",
     {"dhw_enabled": True, "dhw_tank_volume": 200.0, "two_zone_enabled": True, "buffer_tank_volume": 750.0,
      "mixing_valve_mode": "manual"}),
    ("separate store, small 120 l tank", {"dhw_enabled": True, "dhw_tank_volume": 120.0}),
    ("separate store, weak 1.5 kW pump", {"dhw_enabled": True, "dhw_tank_volume": 200.0, "max_electrical_power": 1.5,
                                           "min_electrical_power": 0.4}),
]
for out_c in (float(x) for x in (sys.argv[1:] or ["0", "-10", "-20"])):
    for name, plant in ROWS:
        for clamp in (True, False):
            opt = om.HeatPumpOptimizer(om.ThermalModel(om.ThermalParameters(**{**_MOD, **plant})),
                                       om.OptimizationConfig(clamp_planned_levels=clamp))
            n = opt.config.n_steps
            state = om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out_c)
            inputs = solve_inputs(initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
                                  outdoor_temps=np.full(n, out_c), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc))
            LOG.clear()
            try:
                opt.optimize(inputs=inputs)
            except Exception as e:  # noqa: BLE001
                LOG.append(f"  raised {e!r}")
            print(f"{name} at {out_c:g} degC clamp={clamp}")
            print("\n".join(LOG) or "  co_optimize: not called")
            sys.stdout.flush()
