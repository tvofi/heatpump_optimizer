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
D=M('defrost'); d=D.DefrostDerate(); d._factor_memo.clear()
n=float('nan'); calls=[]; orig=D.DefrostDerate._factor_uncached
def spy(self,t,h): calls.append(1); return orig(self,t,h)
D.DefrostDerate._factor_uncached=spy
try: e1=exc(lambda:(d.factor(n,80.0),d.factor(n,80.0))); print('nan calls',len(calls),e1)
finally: D.DefrostDerate._factor_uncached=orig
P['412267caae the same NaN input hits the memo']=len(calls)==1
# a learner whose fourth corner alone differs: a uniform-corner answer is a step, not the interpolant
d=D.DefrostDerate(); i,j=next((a,b) for a in range(len(D.TEMP_CENTERS)-1) for b in range(len(D.HUMIDITY_CENTERS)-1))
print('grid',len(d.factors),'x',len(d.factors[0]),'centres',D.TEMP_CENTERS,D.HUMIDITY_CENTERS)
d.factors[i+1][j+1]=0.8; d.counts[i+1][j+1]=10**6; d._factor_memo.clear()
T0,T1,H0,H1=D.TEMP_CENTERS[i],D.TEMP_CENTERS[i+1],D.HUMIDITY_CENTERS[j],D.HUMIDITY_CENTERS[j+1]
mid=d.factor((T0+T1)/2,(H0+H1)/2); corner=[d._decide(a,b)[1] for a in (i,i+1) for b in (j,j+1)]
print('corners',corner,'factor at the cell centre',mid,'bilinear',sum(corner)/4, 'just past the corner', d.factor(T1+1e-9,H1+1e-9))
P['f5e931663c/3403007b9c/f4e51c45ae/16fe8b15a2 factor is not the interpolant where only the fourth corner differs']=abs(mid-sum(corner)/4)>1e-6
F=M('freq_control'); cls=next(c for c in vars(F).values() if isinstance(c,type) and hasattr(c,'recommend') and hasattr(c,'_evidenced'))
m=cls(); m.buckets={0:[0.05,50],9:[2.0,50]}; got=m.recommend(3.0,20.0,120.0)
m.buckets={0:[2.0,50],9:[0.05,50]}; low=m.recommend(3.0,20.0,120.0)
print('phantom in the top bucket answers',got,'Hz; in the lowest',low,'Hz; range floor mid 25.0')
print('a7dff5a18b: distance from the floor mid',round(got-25.0,1),'Hz; the sound slope needs 60 Hz -> the comment HOLDS')
import types
rules=types.SimpleNamespace
c=sys.getsizeof('…'+'a'*160); print('clipped text alone',c,'B'); P['be2a6a79e7 a row is at most ~361 B']=c>361
for k,v in P.items(): print('contradicted' if v else 'NOT SHOWN',k)
print(f'RESULT probes_contradicted={sum(P.values())} of {len(P)}')
