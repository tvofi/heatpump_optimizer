"""house2.py where the plan keeps its draws but the tank does not lose them before the return: a really empty house.
The tank is stepped at the plan's own hot-water power through the model's dhw_charge_kw and store_step, draw 0."""
import os, runpy, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig
from heatpump_optimizer.thermal_model import dhw_charge_kw, store_step
real = rig.solve; N = [0]
def solve(co):
    out = real(co); r, st = co._optimization_result, co._away_state
    if st.active and r.dhw_temp_trajectory:
        m = co._thermal_model; s = co._ctx._current_state; t = float(s.dhw_temperature); tr = list(r.dhw_temp_trajectory); tr[0] = t
        for q in range(4):
            t = store_step(m.params.dhw_store, t, dhw_charge_kw(m, t, float(r.dhw_power_schedule[q]), float(s.outdoor_temperature)), 0.0, float(s.room_temperature), 0.25)[0]; tr[q + 1] = t
        r.dhw_temp_trajectory = tr; N[0] += 1
    return out
rig.solve = solve
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "house2.py"), run_name="__main__")
print("LEVER steps", N[0])
