"""Reviewer-built probe (not the finder's). On a wood-tank coil horizon, the draws _avoid_priced_switches hands
_hot_water_better (plan.draw_rates from _dhw_build, the planner's coil-credited draws) against the raw draws
arm_through's published walk uses; the tank walk and hot_water_breach_cost x price_weight of one plan under each.
dhw_planner.py: "Planners may see the coil; physics must not -- simulate_trajectory_with_dhw applies
dhw_coil_draw_reduction itself (#400)." Null control: the same on a non-wood separate store (draws equal)."""
from datetime import datetime, timezone
import numpy as np
import heatpump_optimizer.optimizer as om
from heatpump_optimizer.dhw_planner import hot_water_breach_cost
from profiles import solve_inputs

MOD = {"min_electrical_power": 0.53, "max_electrical_power": 3.0}
WOOD = {"two_zone_enabled": True, "buffer_tank_volume": 200.0, "mixing_valve_mode": "manual", "mixing_valve_target": 21.0,
        "wood_tank_configured": True, "wood_tank_volume": 500.0, "dhw_enabled": True, "dhw_tank_volume": 200.0,
        "dhw_wood_coil_enabled": True, "topology_layout_override": "two_tank_4way"}
real = om.HeatPumpOptimizer._co_optimize
def spy(self, h, **kw):
    cap.update(self=self, h=h, kw=kw); return real(self, h, **kw)
om.HeatPumpOptimizer._co_optimize = spy
steps = np.arange(96); prices = 1.3 + 0.9 * np.sin(2 * np.pi * (steps - 30) / 96.0)
for name, plant, wood in (("separate store, no wood (null)", {"dhw_enabled": True, "dhw_tank_volume": 200.0}, None),
                          ("wood coil 200 l, wood 60 degC", WOOD, 60.0), ("wood coil 120 l, wood 60 degC", {**WOOD, "dhw_tank_volume": 120.0}, 60.0),
                          ("wood coil 200 l, wood 75 degC", WOOD, 75.0)):
    cap = {}
    opt = om.HeatPumpOptimizer(om.ThermalModel(om.ThermalParameters(**{**MOD, **plant})), om.OptimizationConfig(clamp_planned_levels=True))
    st = om.ThermalState(room_temperature=20.5, slab_temperature=21.0, outdoor_temperature=0.0, dhw_temperature=45.0,
                         buffer_tank_temperature=30.0, wood_tank_temperature=wood)
    opt.optimize(inputs=solve_inputs(initial_state=st, prices=prices, outdoor_temps=np.zeros(96),
                                     start_time=datetime(2026, 1, 10, tzinfo=timezone.utc)))
    h, kw = cap["h"], cap["kw"]
    plan, req = om._dhw_build(kw["planner"], h, kw["p_max"], wood_temps=kw["planner"]._dhw_coil_wood_forecast(h))
    raw = np.asarray(opt.model.dhw_draw_rates(np.asarray(h.step_hours, dtype=float) % 24.0), dtype=float)
    p = opt.model.params
    def walk(rates, space, dhw):
        space, dhw = om._realize_joint(opt.config.clamp_planned_levels, space, dhw, p.min_electrical_power, p.max_electrical_power)
        t = opt.model.simulate_trajectory_with_dhw(initial_state=h.initial_state, space_power_schedule=space, dhw_power_schedule=dhw,
            dt_hours=h.dt, weather=om.WeatherSeries.from_horizon(h), step_hours=h.step_hours, dhw_draw_rates=rates,
            valve_targets=h.valve_targets)[4]
        return np.asarray(t, float), hot_water_breach_cost(req, t, h.prices) * opt.config.price_weight
    print(name, f"draws: planner sum {np.sum(plan.draw_rates):.3f} raw sum {np.sum(raw):.3f} equal {np.allclose(plan.draw_rates, raw)}")
    for label, space, dhw in (("incumbent", kw["space_power"], kw["dhw_power"]), ("switch-pass build", kw["space_power"], plan.schedule)):
        tp, bp = walk(plan.draw_rates, np.asarray(space, float), np.asarray(dhw, float))
        tr, br = walk(raw, np.asarray(space, float), np.asarray(dhw, float))
        print(f"  {label}: breach with plan.draw_rates {bp:.3f} | with raw draws {br:.3f} | max tank diff {np.max(np.abs(tp-tr)):.3f} K | min tank {tp.min():.2f} vs {tr.min():.2f}", flush=True)
