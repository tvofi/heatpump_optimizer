"""Boost, unload and removal in the middle of an owed or open write."""
import asyncio, rig
from rig import OR
from m1 import st, only
from heatpump_optimizer import boost
K="switch.hp"; W=lambda e,a,b,h: only(e,lambda m,s:h if a<=m<b else None)
def unload(final):
    async def go(c,h,p):
        async def restore(): await OR.async_unload(h,c.entry,c.effective_config,final=final)
        await c.async_shutdown(restore)
        if final: await OR.async_remove(h,c.entry) if hasattr(OR,"async_remove") else None
    return go
def show(n,**k):
    try: r=asyncio.run(rig.run(**k))
    except Exception as e: print(n,"ERR",repr(e)[:200]); return
    print(f"{n:46s} sw={r['switch']} valve={r['every'].get('number.valve')} vvc={r['every'].get('switch.vvc')} late={[(l[0],l[1],l[2],l[3]) for l in r['log'] if l[0]>=31 and l[2] in (K,'number.valve','switch.vvc')][:0] if 0 else ''} n={len(r['log'])} armed={sorted(r['armed'])}",flush=True)
bst=lambda c,h,p: boost.set_channel(c,"space",True)
for d in ("off","control"):
    show(d+" boost 45, ON refused 45-50",duty=d,hours=5,behave=W(K,45,50,"raise"),actions={45:[bst]})
    show(d+" boost 45, ON raise+arrive 45-50, person off 47",duty=d,hours=5,behave=W(K,45,50,"raise+arrive"),actions={45:[bst],47:[st(K,"off","u")]})
    show(d+" boost 31, OFF owed from 30",duty=d,hours=3,behave=W(K,30,36,"raise"),actions={31:[bst]})
    for w,h in (("raise","owed"),("raise+arrive","arrived"),(("slow",4),"open 4 min"),("hang","open for good")):
        for f in (False,True):
            show(f"{d} {'removal' if f else 'reload'} 32, OFF {h}",duty=d,hours=2,behave=W(K,30,32,w),actions={32:[unload(f)]})
    show(d+" reload 62, valve raises 60-62",duty=d,hours=2,behave=W("number.valve",1,62,"raise+arrive"),actions={62:[unload(False)]})
    show(d+" reload 62, switch away 28-90",duty=d,hours=2,actions={28:[st(K,"unavailable")],62:[unload(False)],90:[st(K,"on")]})
