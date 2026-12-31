"""Stored plans on the repaired plant over 20 seeds (its house, coil and household vary by up to 15 % each), and each plan's own tap at its own store.
usage: seeds.py <capture> [old]   old: a v11.3.5 capture, whose house is the migrated setup; both parts start at that version's one temperature"""
import pickle, sys, types
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
import numpy as np
import setup_outcomes as so
from heatpump_optimizer import thermal_model as TM
g = pickle.load(open(sys.argv[1], 'rb')); cfg = g['cfg']
if len(sys.argv) > 2: cfg = TM.store_as_two_tanks(cfg)
p = TM.ThermalParameters.from_config(cfg); s = dict(g['state'])
if len(sys.argv) > 2: s['dhw_temperature'] = s['buffer_tank_temperature']
sq = g['sq']
r = types.SimpleNamespace(power_schedule=g['pw'], dhw_power_schedule=g['dq'], source_kw_schedule=sq, timestamps=g['ts'], buffer_temp_trajectory=list(g['buf']), dhw_temp_trajectory=list(g['dhw']) if g['dhw'] is not None else [])
M = TM.ThermalModel(p); traj = g['buf'] if len(sys.argv) > 2 else g['dhw']
drawn = [i for i, t in enumerate(g['ts']) if M.dhw_draw_rate(t.hour + t.minute / 60) > 0]
tap = np.array([p.dhw_store.tap_temp_for_store(traj[i + 1]) for i in drawn])
miss = [so.check_plant_and_dhw_floor(cfg, p, g['climate'], r, initial_state=types.SimpleNamespace(**s), seed=k)['missed_hw_h'] for k in range(1, 21)]
print(f"{sys.argv[1].rsplit('/', 1)[-1][:-4]:46s} litres {p.dhw_tank_volume:.0f}+{p.buffer_tank_volume:.0f} start {s['dhw_temperature']:.1f}/{s['buffer_tank_temperature']:.1f} | plan's own tap under 45: {.25 * (tap < 44.95).sum():.2f} h, coldest {tap.min():.1f} C | plant seed 1: {miss[0]:.2f} h, seeds 1-20: {sum(m > 0 for m in miss)} miss, worst {max(miss):.2f} h | space {g['pw'].sum()/4:.0f} dhw {g['dq'].sum()/4:.1f} kWh")
