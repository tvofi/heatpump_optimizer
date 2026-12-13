"""Reviewer-built probe (not the finder's): _avoid_priced_switches' _hot_water_better walk on a wood-tank coil.
Per switch-pass call, the decision _hot_water_better makes with the draws production passes (plan.draw_rates,
the planner's coil-credited draws) beside the same with the raw draws the published walk uses (arm_through:
dhw_draw_rates; dhw_planner: "physics must not" see the coil). Null control: a non-wood row, where the two
draw arrays are equal, must read draws-equal and AGREE."""
import sys
from datetime import datetime, timezone
import numpy as np
import heatpump_optimizer.optimizer as om
from heatpump_optimizer.dhw_planner import hot_water_breach_cost
from profiles import solve_inputs

real = om._hot_water_better
log = []

def cost(opt, h, rates, side):
    score, space, dhw, req = side
    p = opt.model.params
    space, dhw = om._realize_joint(opt.config.clamp_planned_levels, space, dhw, p.min_electrical_power, p.max_electrical_power)
    tank = opt.model.simulate_trajectory_with_dhw(initial_state=h.initial_state, space_power_schedule=space,
        dhw_power_schedule=dhw, dt_hours=h.dt, weather=om.WeatherSeries.from_horizon(h), step_hours=h.step_hours,
        dhw_draw_rates=rates, valve_targets=h.valve_targets)[4]
    return score + hot_water_breach_cost(req, tank, h.prices) * opt.config.price_weight

def spy(opt, h, draw_rates, inc, cand):
    import inspect
    caller = inspect.stack()[1].function
    got = real(opt, h, draw_rates, inc, cand)
    raw = np.asarray(opt.model.dhw_draw_rates(np.asarray(h.step_hours, dtype=float) % 24.0), dtype=float)
    same = draw_rates is not None and np.allclose(np.asarray(draw_rates, dtype=float), raw)
    ci, cc = cost(opt, h, raw, inc), cost(opt, h, raw, cand)
    di, dc = cost(opt, h, draw_rates, inc), cost(opt, h, draw_rates, cand)
    phys = cc < ci - 1e-9
    log.append(f"  {caller}: passed-draws inc {di:.3f} cand {dc:.3f} -> {got} | raw-draws inc {ci:.3f} cand {cc:.3f} -> {phys}"
               f" | draws-equal {same} {'AGREES' if got == phys else 'DIFFERS'}")
    return got

om._hot_water_better = spy
MOD = {"min_electrical_power": 0.53, "max_electrical_power": 3.0}
WOOD = {"two_zone_enabled": True, "buffer_tank_volume": 200.0, "mixing_valve_mode": "manual", "mixing_valve_target": 21.0,
        "wood_tank_configured": True, "wood_tank_volume": 500.0, "dhw_enabled": True, "dhw_tank_volume": 200.0,
        "dhw_wood_coil_enabled": True, "topology_layout_override": "two_tank_4way"}
ROWS = [("wood coil 200 l", WOOD, 60.0), ("wood coil 120 l", {**WOOD, "dhw_tank_volume": 120.0}, 60.0),
        ("wood coil 200 l, wood 45", WOOD, 45.0)]
steps = np.arange(96); prices = 1.3 + 0.9 * np.sin(2 * np.pi * (steps - 30) / 96.0)
for out_c in (0.0,):
  for name, plant, wood in ROWS:
    for clamp in (True, False):
      for pair in ((1.0, 1.0),):
        opt = om.HeatPumpOptimizer(om.ThermalModel(om.ThermalParameters(**{**MOD, **plant})),
                                   om.OptimizationConfig(clamp_planned_levels=clamp, cycling_cost=0.3))
        opt.config.duty_switch_stop_probability, opt.config.duty_switch_off_seconds = pair, (501.0, 0.0)
        log.clear()
        st = om.ThermalState(room_temperature=20.5, slab_temperature=21.0, outdoor_temperature=out_c,
                             dhw_temperature=45.0, buffer_tank_temperature=30.0, wood_tank_temperature=wood)
        res = opt.optimize(inputs=solve_inputs(initial_state=st, prices=prices, outdoor_temps=np.full(96, out_c),
                                               start_time=datetime(2026, 1, 10, tzinfo=timezone.utc)))
        sw = [l for l in log if "draws-equal" in l]
        print(f"{name} at {out_c:g} degC clamp={clamp} pair={pair} breach_published={getattr(res,'dhw_breach_cost',None)}", flush=True)
        print("\n".join(log) or "  _hot_water_better: not called", flush=True)
