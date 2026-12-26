import re,sys
p="dev/audit/harnesses/disinfection_cycle.py"; s=open(p).read()
def sub(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
sub('    async def go():\n        nonlocal short,under,T,R,hotm,spm,rmin,rsum,cred,first,peak\n',
'''    seed=int(os.environ.get("HPO_SEED","0"))
    if seed:
        import numpy as np
        g_=np.random.default_rng(seed)
        co._prices=[{k:(v*(1+1e-6*g_.uniform(-1,1)) if isinstance(v,float) else v) for k,v in p.items()} for p in co._prices]
    from heatpump_optimizer.const import DEFAULT_DHW_WINDOWS as W_
    hm=lambda x:int(x[:2])*60+int(x[3:5])
    wins=[tuple(hm(y.strip()) for y in part.split("-")) for part in W_.split(",")]
    c=dict(missed_in=0.0,missed_out=0.0,tank_starts=0,pump_starts=0,bill=0.0); was=[False,False]
    async def go():
        nonlocal short,under,T,R,hotm,spm,rmin,rsum,cred,first,peak
''')
sub('            hotm+=tank; spm+=space; ',
'''            at=t.hour*60+t.minute; inside=any(a<=at<b for a,b in wins)
            c["missed_in" if inside else "missed_out"]+=max(low-T,0)/60
            c["tank_starts"]+=bool(tank and not was[0]); c["pump_starts"]+=bool((tank or space) and not was[1]); was[:]=[tank,tank or space]
            price=next(v for v in co._prices[min(m//60+2,len(co._prices)-1)].values() if isinstance(v,(int,float)))
            c["bill"]+=price*(tank or space)/60
            hotm+=tank; spm+=space; ''')
sub('return name,dict(on=','return name,dict(seed=seed,windows=W_,**{k:round(v,3) for k,v in c.items()},on=')
open(p,"w").write(s); print("PATCHED")
