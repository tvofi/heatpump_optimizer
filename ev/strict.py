"""The plans on the repaired plant with the household and the pump the plan reckons with: its own draw (times a factor) and its own heat per kW of hot water."""
import os, pickle, sys, types
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
import numpy as np
import house_plant as hp, setup_outcomes as so
from heatpump_optimizer import thermal_model as TM
base = hp.Plant.step
for f in sys.argv[1:]:
    g = pickle.load(open(f, 'rb')); p = TM.ThermalParameters.from_config(g['cfg']); M = TM.ThermalModel(p)
    r = types.SimpleNamespace(power_schedule=g['pw'], dhw_power_schedule=g['dq'], source_kw_schedule=g['sq'], timestamps=g['ts'], buffer_temp_trajectory=list(g['buf']), dhw_temp_trajectory=list(g['dhw']))
    rates = np.asarray(M.dhw_draw_rates(np.arange(96) / 4), float); row = []
    for factor in (0.88, 1.0, 1.15):
        deg = [0.0, 99.0, 0.0]
        def step(self, on, q_el, q_dhw, out, so_, hour, set_t, dt):
            self.draw = rates * factor
            t = self.S[0][0]; real = TM.dhw_charge_kw(M, t, q_dhw, out) if q_dhw > 0 else 0.0
            heat = base(self, on, q_el, real / self.cop(out, t), out, so_, hour, set_t, dt)
            if self.draw[int(hour * 4) % 96] > 0:
                tap = self.hot_store.tap_temp_for_store(self.S[0][0]); deg[0] += max(0.0, 45 - tap) * dt; deg[1] = min(deg[1], tap); deg[2] += dt * (tap < 44.95)
            return heat
        hp.Plant.step = step
        so.check_plant_and_dhw_floor(g['cfg'], p, g['climate'], r, initial_state=types.SimpleNamespace(**g['state']))
        row.append(f"x{factor}: {deg[2]:.2f} h, {deg[0]:.2f} K h, coldest {deg[1]:.1f} C")
    hp.Plant.step = base
    print(f.rsplit('/', 1)[-1][:-4], '|', ' | '.join(row))
