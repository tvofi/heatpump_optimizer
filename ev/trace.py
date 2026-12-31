"""One stored plan, step by step: the plan's own two parts, and the shared test plant's two nodes as it stands in the tree at the base."""
import pickle, sys
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components', __file__.rsplit('/', 1)[0]]
import numpy as np
import old_plant as hp
from heatpump_optimizer import thermal_model as TM
from profiles import weather
g = pickle.load(open(sys.argv[1], 'rb')); n = int(sys.argv[2]) if len(sys.argv) > 2 else 96
p = TM.ThermalParameters.from_config(g['cfg']); st = g['state']
print({k: st[k] for k in ('room_temperature', 'slab_temperature', 'dhw_temperature', 'buffer_tank_temperature')})
print('litres upper/lower', p.dhw_tank_volume, p.buffer_tank_volume, 'share below', p.dhw_charge_below, 'cop', p.cop_nominal, 'loss', p.heat_loss_coefficient, 'slab UA', p.slab_heat_transfer)
ot, _, _, so = (np.asarray(x, float) for x in weather(g['climate'], hp.DEFAULT_START_DATE))
s = hp.House(g['cfg'], p, 1, 40.0); s.T = [st['room_temperature']]; s.slab = st['slab_temperature']
d, b = st['dhw_temperature'], st['buffer_tank_temperature']
s.S[0] = [d, max(18.0, 2 * b - d)] if d > b else [b, b]
print('plant draw kWh/day', s.draw.sum() / 4, 'model', TM.ThermalModel(p).dhw_draw_rates(np.arange(96) / 4).sum() / 4)
print('step time  space  dhw | plan upper lower slab room | plant top  low slab room missed_h | draw')
for i in range(min(n, len(g['pw']))):
    t = g['ts'][i]; h = t.hour + t.minute / 60
    for m in range(15):
        c = h + m / 60; k = int(c * 4) % 96
        s.minute(g['pw'][i] + g['dq'][i], 0, 0, ot[k], so[k], c, 21.0)
    print(f"{i:3d} {t:%H:%M} {g['pw'][i]:5.2f} {g['dq'][i]:5.2f} | {g['dhw'][i+1]:5.1f} {g['buf'][i+1]:5.1f} {g['slab'][i+1]:5.1f} {g['room'][i+1]:5.1f} | {s.S[0][0]:5.1f} {s.S[0][1]:5.1f} {s.slab:5.1f} {s.T[0]:5.1f} {s.missed:5.2f} | {s.draw[int(h*4)]:.2f}")
