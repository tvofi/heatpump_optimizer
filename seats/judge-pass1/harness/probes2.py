"""Judge pass 1, own probes 2: D2-s3-73 (is the clamped guess worse than the unclamped one on a negative day) and D1-s1-71 (who else writes the experiment).
run (repository root): PYTHONPATH=tests/hastub python3 probes2.py ; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; expected: exact
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ.setdefault(k,"1")
import sys,ast,inspect
sys.path[:0]=['tests','tests/hastub','custom_components']
from datetime import datetime,timedelta
import numpy as np
from heatpump_optimizer import price_model as pm
print('observe_day',inspect.signature(pm.PriceShapeModel.observe_day))
rng=np.random.default_rng(13);h=np.arange(24)
shape=1+.35*np.exp(-(h-8)**2/8)+.45*np.exp(-(h-18)**2/8)-.45*np.exp(-(h-13)**2/10)
m=pm.PriceShapeModel();d0=datetime(2026,6,1)
for k in range(28):
    d=d0+timedelta(days=k);m.observe_day(d,list(shape/shape.mean()*.6+rng.normal(0,.03,24)))
c=u=0.;n=0
for k in range(28,42):
    d=d0+timedelta(days=k);act=.6*(shape/shape.mean())-.75+rng.normal(0,.03,24);lvl=float(act.mean())
    p=np.array([m.predict(d+timedelta(hours=int(i)),lvl) for i in h]);u+=((p-act)**2).sum();c+=((np.maximum(0,p)-act)**2).sum();n+=24
    r=np.corrcoef(p,act)[0,1]
print(f'RESULT D2-s3-73_rmse_clamped={(c/n)**.5:.3f} price units');print(f'RESULT D2-s3-73_rmse_unclamped={(u/n)**.5:.3f} price units');print(f'RESULT D2-s3-73_unclamped_shape_correlation={r:.2f} ratio (level {lvl:.3f})')
t=open('custom_components/heatpump_optimizer/coordinator.py').read();T=ast.parse(t)
for ln in(4452,5810,7905,7909):
    f=[x for x in ast.walk(T) if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)) and x.lineno<=ln<=x.end_lineno];f=max(f,key=lambda x:x.lineno)
    callers=[i+1 for i,l in enumerate(t.splitlines()) if f.name+'(' in l and 'def ' not in l]
    print(f'RESULT D1-s1-71_line_{ln}={f.name} (called at {callers[:5]})')
# what a plan would pay: the mean actual price of the 6 hours the guess calls cheapest, against the day's mean (a flat guess)
un=cl=be=0.
for k in range(28,42):
    d=d0+timedelta(days=k);act=.6*(shape/shape.mean())-.75+rng.normal(0,.03,24);lvl=float(act.mean())
    p=np.array([m.predict(d+timedelta(hours=int(i)),lvl) for i in h]);q=np.maximum(0,p)
    un+=act[np.argsort(p,kind='stable')[:6]].mean();cl+=act.mean() if np.ptp(q)==0 else act[np.argsort(q,kind='stable')[:6]].mean();be+=np.sort(act)[:6].mean()
print(f'RESULT D2-s3-73_price_paid_unclamped={un/14:.3f} clamped={cl/14:.3f} best={be/14:.3f} price units')
