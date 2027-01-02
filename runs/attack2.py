"""Null control of commit 2 over how a home comes to another target than 21 on a day step. attack.py OUT JOBS"""
import os,sys,json
for n in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ.setdefault(n,"1")
from datetime import datetime,timedelta
from concurrent.futures import ProcessPoolExecutor,as_completed
SRC=open('./dev/audit/harnesses/r13_objective/lived.py').read().split('def main():')[0]
SRC=SRC.replace("comfort_temp_day=a[\"day_temp\"] + 0.01 * nudge * a[\"by_target\"], **more))","comfort_temp_day=a[\"day_temp\"], **more))\n    opt.config = VAR(opt, a, START)")
SRC=SRC.replace("    at = 21.0 + (0.0 if","    at = a['at'] + (0.0 if")
SRC=SRC.replace("p = replace(p, zone_groups=tuple(ZoneGroupSpec(f\"g{i}\", f\"g{i}\", thermal_mass_kwh_per_k=2.0) for i in range(groups)))",
 "p = replace(p, zone_groups=tuple(ZoneGroupSpec(f\"g{i}\", f\"g{i}\", thermal_mass_kwh_per_k=2.0, **(a['g'][i] if a['g'] else {})) for i in range(groups)))")
def VAR(opt,a,START):
    from dataclasses import replace
    from heatpump_optimizer import away
    from heatpump_optimizer.optimizer import OptimizationConfig
    c=replace(opt.config,**a['cfg'])
    if a['away'] is not None or a['widen'] or c.zones:
        st=None
        if a['away'] is not None:
            h=a['away']; kw=dict(active=True,target_temperature=16.0)
            if h>0: kw.update(return_time=(START+timedelta(hours=h)).astimezone(),hours_until_return=float(h))
            st=away.AwayState(**kw)
        f,_=away.solve_bands(c,opt.model.params,st,tuple(a['widen']))
        c=replace(c,**f)
    return c
def run(job):
    arm,var,house,day,nudge=job
    os.environ['DOB']=arm
    V=VARS[var]; a=dict(step=15,every=30,hours=24,mode='plan',by_target=False,label=arm or 'base',day_temp=21.0,at=V.get('at',21.0),cfg=V.get('cfg',{}),away=V.get('away'),widen=V.get('widen',()),g=V.get('g'))
    import heatpump_optimizer.optimizer as O
    O._ARM=frozenset(x for x in arm.split(',') if x)
    ns={'VAR':VAR,'__name__':'x'}; exec(compile(SRC,'lived','exec'),ns)
    if 'start' in V: ns['START']=V['start']
    r=ns['one']((house,day,nudge,a)); r['var']=var; return r
from datetime import date
T=datetime(2026,1,15); SAT=datetime(2026,1,17)
G=lambda fh,ds:[dict(comfort_day_c=d,**({'from_house':True} if fh else {})) for d in ds]
VARS={'null':{},'floor17':{'cfg':{'min_temp':17.0}},'floor20':{'cfg':{'min_temp':20.0}},'floor20.5':{'cfg':{'min_temp':20.5}},
 'weekend':{'start':SAT},'weekend day 19.5':{'start':SAT,'cfg':{'comfort_temp_day_weekend':19.5}},
 'holiday 18':{'cfg':{'holiday_dates':frozenset({date(2026,1,15)}),'holiday_comfort_day':18.0,'holiday_comfort_night':17.0}},
 'economy':{'widen':(1.0,)},
 'away, no return in the plan':{'away':0},'away, house at 17':{'away':0,'at':17.0},'away, back in 14 h':{'away':14},
 'groups 21/18/23 own':{'g':G(False,(None,18.0,23.0))},'groups 21/18/21 own':{'g':G(False,(None,18.0,None))}}
H1=['1z no tank','1z 500 l valve dhw','2z no tank dhw','2z 500 l valve','2z wood tank dhw','1z small pump','2z gas','3 groups']

NG=[dict(comfort_day_c=d,comfort_night_c=n,from_house=True) for d,n in ((None,None),(18.0,17.0),(23.0,22.0))]
VARS.update({'zones 21/18/23':{'g':NG},'zones 21/18/21':{'g':[NG[0],NG[1],NG[0]]},'day 22':{'cfg':{'comfort_temp_day':22.0}},'day 20':{'cfg':{'comfort_temp_day':20.0}}})
if __name__=='__main__':
    J=[]
    for d in ('cold','moderate'):
        for v in ('zones 21/18/23','zones 21/18/21'):
            for h in ('3 groups','3 groups dhw'): J+=[(a,v,h,d,n) for a in ('','band','cap') for n in (0,1)]
        for v in ('day 22','day 20','away, no return in the plan','null'):
            for h in ('1z no tank','1z 35 l dhw','1z 500 l valve dhw','2z no tank dhw','2z 500 l valve','2z wood tank dhw','2z gas','3 groups'):
                J+=[('cap',v,h,d,0)]+([(a,v,h,d,0) for a in ('','band')] if v.startswith('day') else [])
    with ProcessPoolExecutor(int(sys.argv[2])) as ex, open(sys.argv[1],'a') as g:
        for f in as_completed([ex.submit(run,j) for j in J]):
            try: g.write(json.dumps(f.result())+'\n'); g.flush()
            except Exception as e: print('FAILED',repr(e)[:300],flush=True)
    print('finished',len(J),flush=True)
