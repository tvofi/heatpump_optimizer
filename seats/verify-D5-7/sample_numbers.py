#!/usr/bin/env python3
"""Execute tests/features.py up to a line in memory, then measure the numbers two sampled comments state.
Run from the export root: PYTHONPATH=tests/hastub python3 $HOME/verify-D5-7/sample_numbers.py slab|coil"""
import os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(k, "1")
which = sys.argv[1]; sys.argv = ['tests/features.py']
sys.path.insert(0, 'tests')
cut = {'slab': 12026, 'coil': 17491}[which]
src = '\n'.join(open('tests/features.py').read().split('\n')[:cut])
g = {'__name__': '__main__', '__file__': os.path.abspath('tests/features.py')}
exec(compile(src, 'tests/features.py', 'exec'), g)
print('=== MEASURE')
if which == 'slab':
    TP, TS, TM, mv = g['ThermalParameters'], g['ThermalState'], g['ThermalModel'], g['_mv']
    for two in (False, True):
        m = TM(TP(two_zone_enabled=two, buffer_tank_volume=750.0, mixing_valve_mode=mv.MODE_MANUAL,
                  mixing_valve_target=23.0, buffer_max_temp=70.0, cop_flow_carnot=True))
        for slab in (28.0, 30.0, 31.0, 31.2, 31.4, 33.0, 36.0):
            s = TS(room_temperature=21.0, slab_temperature=slab, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                   buffer_tank_temperature=69.5, outdoor_temperature=-5.0)
            r = m.simulate_step(s, 0.0, -5.0, dt_hours=0.25)
            print('two' if two else 'single', slab, 'tank drop at zero power K', round(69.5 - r.buffer_tank_temperature, 5))
else:
    import numpy as np
    for cs in (0.5, 0.6, 0.7, 1.0):
        res, p = g['_coil_plan'](enabled=True, wood=85.0, cop_scale=cs)
        t = np.asarray(res.dhw_temp_trajectory)[1:][g['_coil_on_window']]
        print('cop_scale', cs, 'margin K', round(float(t.min() - p.dhw_min_temp), 4))
