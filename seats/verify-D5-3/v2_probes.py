"""V2: executed probes of units whose truth turns on behaviour. Run from the tree's root: PYTHONPATH=tests/hastub python3 ~/verify-D5-3/v2_probes.py
Metric: probes whose result contradicts the unit's words."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(k,"1")
import sys; sys.path[:0]=['.','tests/hastub']
import numpy as np, importlib
M=lambda n: importlib.import_module('custom_components.heatpump_optimizer.'+n)
def exc(f):
    try: f(); return None
    except Exception as e: return type(e).__name__
S=M('dhw_schedule'); P={}
P['5309256fbb isfinite(10**30) raises TypeError, not ValueError']=exc(lambda: np.isfinite(int('9'*30)))=='TypeError'
P['2128857d3c None step becomes nan, no raise']=bool(np.isnan(np.asarray([None],dtype=float)[0]))
P['e45d9e8fa4 max(0.0, nan) is 0.0']=max(0.0,float('nan'))==0.0
a=S.parse_weekly_windows('17:00-22:00, weekdays 06:00-07:00'); b=S.parse_weekly_windows('weekdays 06:00-07:00, 17:00-22:00')
P['f05d3bffc0 a leading dayless segment is dropped']=a!=b; print(a,b,sep='\n')
P['3ff260daa2 a day selector naming all seven days is accepted']=S.day_spec_problem('daily 06:00-08:30') is None
P['37d4dcd81c non-text first_day raises TypeError']=exc(lambda: __import__('datetime').date.fromisoformat(5))=='TypeError'
for k,v in P.items(): print('contradicted' if v else 'NOT SHOWN',k)
print(f'RESULT probes_contradicted={sum(P.values())} of {len(P)}')
