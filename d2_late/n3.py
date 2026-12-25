"""The null of the sum rule: combi houses whose plans never pass the pump's maximum, solved on one tree; argv: tree, out file."""
import hashlib, json, os, sys
D = os.path.dirname(os.path.abspath(__file__)) + "/"
tree, out = map(os.path.abspath, sys.argv[1:3]); os.chdir(tree); sys.path[:0] = [tree + "/tests/hastub", tree + "/tests", tree + "/custom_components"]
import numpy as np
from datetime import datetime
from profiles import solve_inputs
from heatpump_optimizer import optimizer as O, thermal_model as TM
BASE = dict(dhw_enabled=True, dhw_tank_volume=200.0, dhw_min_temp=45.0, dhw_setpoint=55.0, dhw_windows=[(6.0, 9.0), (17.0, 22.0)], dhw_daily_consumption=150.0, mixing_valve_mode="smart_write",
            dhw_combi_tank_enabled=True, combi_potable_volume_l=40.0, buffer_tank_volume=500.0, heat_loss_coefficient=0.2, max_electrical_power=6.0,
            dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_combi_legionella_force=True)
z, step = np.zeros(96), np.arange(96)
PX = {"flat": np.ones(96), "night": np.where(step < 32, 0.8, 1.6), "wave": 1.0 + 0.8 * np.sin(4 * np.pi * step / 96)}
got, met, real_left = {}, [0, 0.0], O._left_beside
old = json.load(open(D + "out/n1.json"))


def left(h, space, dhw, p_max):
    out = real_left(h, space, dhw, p_max)
    cut = float(np.max(np.asarray(space) - out)) if len(out) else 0.0
    if cut > 1e-6:
        met[0], met[1] = met[0] + 1, max(met[1], cut)
    return out


O._left_beside = left
for two in (True, False):
    for air in (12.0, 7.0, 2.0):
        for px in PX:
            for lim in (50.0, 55.0):
                name = f"{'two' if two else 'one'} {air:g} {px} {lim:g}"
                if old[name][0]:
                    continue
                met[:] = [0, 0.0]
                p = TM.ThermalParameters(**{**BASE, "cop_flow_carnot": True, "dhw_legionella_enabled": False, "two_zone_enabled": two, "dhw_setpoint": lim})
                st = TM.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, buffer_tank_temperature=45.0, dhw_temperature=45.0,
                                     outdoor_temperature=air, dhw_hours_since_legionella=48.0)
                r = O.HeatPumpOptimizer(TM.ThermalModel(p), O.OptimizationConfig()).optimize(inputs=solve_inputs(
                    initial_state=st, prices=PX[px], outdoor_temps=np.full(96, air), wind_speeds=z, precipitation=z, solar_radiation=z, start_time=datetime(2026, 1, 15, 0, 0)))
                a = np.concatenate([np.asarray(x, dtype=float) for x in (r.power_schedule, r.dhw_power_schedule, r.buffer_temp_trajectory, r.room_temp_trajectory, [r.objective_value, r.dhw_breach_cost])])
                over = int((np.asarray(r.power_schedule) + np.asarray(r.dhw_power_schedule) > 6.0 + 1e-6).sum())
                got[f"{'two' if two else 'one'} {air:g} {px} {lim:g}"] = (over, hashlib.sha256(a.tobytes()).hexdigest(), float(r.objective_value))
                was, now = old[name], got[name]
                print(f"{name}: {'same' if now[1] == was[1] else 'differs'} price {was[2]:.3f} -> {now[2]:.3f} ({100 * (now[2] / was[2] - 1):+.2f} %), missed {float(r.dhw_breach_cost):.1f}, plans over the pump met {met[0]}, worst by {met[1]:.2f} kW, over in the shipped {over}", flush=True)
                json.dump(got, open(out, "w"))
print("done", len(got))
