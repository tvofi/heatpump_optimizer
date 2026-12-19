#!/bin/bash
# Counts the multi-start sets _space_only_starts and _dhw_space_starts return, one and two zones,
# against the count docs/how-it-works.md states ("each space solve scores N candidate profiles").
# RESULT mismatches = configurations whose start count differs from the stated N.
ROOT=${1:-.}
cd "$ROOT" && timeout 300 python3 -I - <<'PY'
import sys, types, os, re
import numpy as np
d = os.path.join(os.getcwd(), 'custom_components', 'heatpump_optimizer')
m = types.ModuleType('heatpump_optimizer'); m.__path__ = [d]; sys.modules['heatpump_optimizer'] = m
from heatpump_optimizer import optimizer as o
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
doc = open('docs/how-it-works.md').read()
mm = re.search(r'each space solve scores (\w+) candidate', ' '.join(doc.split()))
words = {'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8}
n_doc = words.get(mm.group(1), -1) if mm else -1
bad = 0
n = 96; dt = 0.25
prices = 1.0 + 0.5*np.sin(np.arange(n)/8.0)
init = np.full(n, 0.8); ref = np.full(n, 1.0) + 0.3*np.cos(np.arange(n)/5.0)
for tz in (False, True):
    model = ThermalModel(ThermalParameters(two_zone_enabled=tz))
    a = len(o._space_only_starts(model, ThermalState(), 21.0, init, ref, prices, [(0.0, 3.0)]*n, 3.0, dt))
    b = len(o._dhw_space_starts(init, init, ref, np.full(n, 3.0), prices, 3.0, dt, tz))
    print('two_zone', tz, 'space_only', a, 'dhw_path', b, 'doc', n_doc)
    bad += (a != n_doc) + (b != n_doc)
print(f'RESULT mismatches={bad}')
PY
