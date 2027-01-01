#!/usr/bin/env python3
"""D6-s2-05, reach of 'below your minimum' + 'above the floor and coasting' in one message.
Metric: room temperatures (0.05 K grid, 17-20 C) that the optimizer labels idle_coasting against the night floor (min - 0.5 K) while notifier._comfort raises comfort_at_risk at min 19 C; control: the day floor (19.0).
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D6-1/v_night.py"""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v,'1')
import re, sys
sys.path[:0]=['tests','custom_components']
import numpy as np
from heatpump_optimizer import const, notifier, optimizer
for name,floor in (('night_18.5',18.5),('day_19.0',19.0)):
    hit=[]
    for t in np.round(np.arange(17.,20.001,.05),2):
        why=optimizer.idle_codes(1,np.zeros(1),None,np.array([t,t]),np.array([floor]),None,None,None,.05)[0]
        e=notifier._comfort({'min_temperature':19.,'horizon':{'t':['2027-01-12T03:00:00'],'room':[float(t)],'space_reason':[why]}})
        if e and e['comfort'].data['cause']=='idle_coasting': hit.append(float(t))
    print(f'RESULT contradictory_alert_temperatures_{name}={len(hit)} count', (min(hit),max(hit)) if hit else '')
print('RESULT config_entry_version_in_tree=',const.CONFIG_ENTRY_VERSION,const.CONFIG_ENTRY_MINOR_VERSION)
n=open('RELEASE_NOTES.md',encoding='utf-8').read().split('\n')
for i in (134,326,389,739,961,1007,1014,1015,1095): print(i,n[i-1][:330])
src=open('custom_components/heatpump_optimizer/optimizer.py').read()
print('night floor lines',[l.strip() for l in src.split('\n') if 'night' in l.lower() and 'min' in l.lower()][:8])
