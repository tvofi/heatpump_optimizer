"""Spike: is a planned stop of the space circulation pump worth money and comfort?

Runs the shipped solver unmodified. A stopped pump is a per-step valve target far
below the rooms: on mixed circuits that draws exactly nothing. A valve that does not
close is a target far above them: the circuits see tank water. Run from the repository
root: python3 pump.py <case> on <dir>, then <case> <level> <dir>; jobs of one phase are independent.
"""
import sys, time
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from datetime import datetime
import numpy as np
from profiles import solve_inputs, prices, weather, house, DT, N
from heatpump_optimizer import valve_store
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig, _Horizon
import heatpump_optimizer.optimizer as om

OFF, OPEN, MIN_STEPS = -60.0, 200.0, 2
CASES = {  # name: (two zones, tank C, room C, valve closes, tank litres, outdoor shift K, radiators plus floor kW/K)
    f"{'open' if not c else 'shut'}-{'2z' if z else '1z'}-{h}": (z, t, r, c, 750, 20, 0.30)
    for c in (False, True) for z in (True, False) for h, t, r in (("hot", 65, 22.8), ("mild", 50, 21.5), ("cool", 40, 20.6))
}

def build(two, litres, ua):
    p = ThermalParameters.from_config(house(two_zone=two)); p.dhw_enabled = False
    p.mixing_valve_mode, p.buffer_tank_volume, p.buffer_max_temp = "smart_write", float(litres), 70.0
    p.emitter_design_delta_t *= valve_store.valve_ua(p) / ua
    return HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(
        horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=20.0, max_temp=23.0)), p

def solve(opt, targets, inp):
    real = om._Horizon
    om._Horizon = lambda **k: real(**{**k, "valve_targets": targets})   # the seam production would widen
    hold, HeatPumpOptimizer._derive_hold_schedule = HeatPumpOptimizer._derive_hold_schedule, lambda *a: None
    try: return opt.optimize(inputs=inp)
    finally: om._Horizon, HeatPumpOptimizer._derive_hold_schedule = real, hold

def thermostat(opt, st, power, wx, on_t, level):
    """Closed loop: stop while the warmest zone is over level, each state at least MIN_STEPS."""
    m, s, on, age, mask = opt.model, st, True, MIN_STEPS, []
    for i in range(len(power)):
        warm = max([s.room_temperature] + ([s.upper_floor_temperature, s.lower_floor_temperature] if m.params.two_zone_enabled else []))
        cold = min([s.room_temperature] + ([s.upper_floor_temperature, s.lower_floor_temperature] if m.params.two_zone_enabled else []))
        want = not warm > level if level else bool(max(power[i], power[min(i + 1, len(power) - 1)]) > 0.05 or cold < 20.3)  # 0: today's rail
        if want != on and age >= MIN_STEPS: on, age = want, 0
        age += 1; mask.append(on)
        s = m.simulate_step(s, power[i], wx[0][i], wx[1][i], wx[2][i], wx[3][i], dt_hours=DT, valve_target=on_t if on else OFF)
    return np.array(mask)

def main(name, level, folder):
    two, tank, room, closes, litres, shift, ua = CASES[name]
    opt, p = build(two, litres, ua); start = datetime(2026, 3, 10)
    pr = prices("winter_typical", start); wx = list(weather("winter_cold", start)); wx[0] = wx[0] + shift
    st = ThermalState(room_temperature=room, slab_temperature=room + 1, outdoor_temperature=float(wx[0][0]),
                      upper_floor_temperature=room, lower_floor_temperature=room, buffer_tank_temperature=float(tank))
    inp = solve_inputs(initial_state=st, prices=pr, outdoor_temps=wx[0], wind_speeds=wx[1], precipitation=wx[2],
                       solar_radiation=wx[3], start_time=start)
    on_t, saved = p.comfort_ceiling if closes else OPEN, f"{folder}/{name}.npy"
    mask = np.ones(N, bool) if level == "on" else thermostat(opt, st, np.load(saved), wx, on_t, float(0 if level == "today" else level))
    t0 = time.time(); r = solve(opt, np.where(mask, on_t, OFF), inp); took = time.time() - t0
    if level == "on": np.save(saved, np.array(r.power_schedule))
    np.savez(f"{folder}/{name}.{level}.npz", power=r.power_schedule, mask=mask, score=r.objective_value)
    zones = [np.array(z) for z in ((r.upper_temp_trajectory, r.lower_temp_trajectory) if two else (r.room_temp_trajectory,))]
    over = sum(float(np.maximum(z[1:] - 23.0, 0).sum()) for z in zones) * DT
    print(f"{name:13s} {level:>5s} obj {r.objective_value:7.2f} cost {r.predicted_cost:6.2f} deferred {r.deferred_energy_cost:6.2f} "
          f"max {max(z.max() for z in zones):5.2f} min {min(z.min() for z in zones):5.2f} over23 {over:5.2f} Kh "
          f"tank_end {r.buffer_temp_trajectory[-1]:5.1f} kWh {sum(r.power_schedule)*DT:5.1f} off {int((~mask).sum())*DT:4.1f} h "
          f"stops {int(np.sum(np.r_[True, mask[:-1]] & ~mask))} out {wx[0].min():.0f}..{wx[0].max():.0f} C, {took:.0f} s", flush=True)
main(*sys.argv[1:4])
