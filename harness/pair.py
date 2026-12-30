"""pair.py <tree>: stress.py's own production-call comparison of <tree> against origin/main, on two ordinary scenarios and the hybrid one: as it stands, then with planted extra calls (the same plan, more work)."""
import os,subprocess,sys
T=sys.argv[1]; sys.path[:0]=[T+'/tests/hastub',T+'/tests',T+'/custom_components']; os.chdir(T)
import stress
pop=stress.calls_population(stress.sweep_combinations(), __import__('json').load(open('tests/stress_budgets.json')).get('scenarios') or stress.__dict__.get('BUDGET_TABLE') or {}) if False else None
sp=[dict(c) for c in stress.sweep_combinations()]
pick=[c for c in sp if c['label'] in ('winter/1z/space','summer/1z/space','winter/2z/space')][:3]+[c for c in sp if 'hybrid' in c['label']]
F='custom_components/heatpump_optimizer/thermal_model.py'; src=open(F).read()
PLANT='''

def _nop(): return None
def _slowed(f):
    import functools
    @functools.wraps(f)
    def w(*a, **k):
        for _ in range(3): _nop()
        return f(*a, **k)
    return w
for _n, _f in list(vars(ThermalModel).items()):
    if type(_f).__name__ == "function" and not _n.startswith("__"): setattr(ThermalModel, _n, _slowed(_f))
'''
try:
    for name,add in (('as it stands',''),('planted extra calls',PLANT)):
        open(F,'w').write(src+add)
        h,b,w=stress.capture_calls_pair(T,'origin/main',[dict(c) for c in pick])
        if h is None: print(name,'NO CAPTURE',w); continue
        print('==',name,w)
        for l in h: print(l,'here',sum((h[l].get('calls') or {}).values()),'base',b[l].get('unbuildable') or sum(b[l]['calls'].values()))
        print('cold',stress.calls_drift(h,b)); print('warm',stress.calls_drift(stress.project_warm_calls(h),stress.project_warm_calls(b)),flush=True)
finally: open(F,'w').write(src)
