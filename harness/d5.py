"""A call to the power switch that never returns: the pump until the cycle, later refusals, Off chosen by the person meanwhile, a crash and restart.
usage: d5.py <part> <parts>  (cwd = tree, PYTHONPATH=tests:tests/hastub:<folder of rig.py>)"""
import asyncio, sys, rig
from datetime import timedelta
from harness import FakeEntry
from rig import OR, P, dt, T0
from heatpump_optimizer import pump_arbiter as PA
from heatpump_optimizer.const import MODE_OFF, MODE_AUTO
K="switch.hp"; part, parts = int(sys.argv[1]), int(sys.argv[2])
def W(*rules): return lambda m,e,s,d: next((h for a,b,h in rules if e==K and a<=m<b), None)
def mode(v): return lambda c,h,p: c.async_set_mode(v, refresh=False)
def probe(out):
    async def after(c,h,entry,go,put):
        t=getattr(PA.state_for(c),"supply_told",None)
        return dict(asked=getattr(t,"asked","-"), under_way=getattr(t,"under_way","-"), armed=OR.diagnostics(entry)["armed"], mode=c._mode)
    return after
def restart(minutes, then=None):
    async def after(c,h,entry,go,put):
        before=h.states.get(K).state; rig.TICKS.clear(); h.state_listeners=[]; h.timers=[]
        e=FakeEntry(data=dict(entry.data), entry_id=entry.entry_id); n=P._r11ar_coord(h,e)
        async def nothing(): return None
        n._update_current_state=n._fetch_solar_forecast=n._async_learn_price_shape=nothing
        n.async_run_optimization=nothing
        n._mode,n._optimization_result,n._current_action=c._mode,c._optimization_result,dict(c._current_action or {})
        seen=[[0,before]]; base=dt.utcnow(); await OR.async_setup(h,e,n.effective_config)
        for m in range(1,minutes+1):
            dt.freeze(base+timedelta(minutes=m))
            if m in (1,32): go(n.async_refresh())
            if then and m==then[0]: go(n.async_set_mode(then[1],refresh=False))
            for row in list(rig.TICKS): go(row[0](dt.now()))
            await rig.spin(120)
            s=h.states.get(K).state
            if seen[-1][1]!=s: seen.append([m,s])
        t=getattr(PA.state_for(n),"supply_told",None)
        return dict(after_restart=seen, mode=n._mode, err=repr(n.last_exception)[:120], ok=n.last_update_success, asked=getattr(t,"asked","-"), under_way=getattr(t,"under_way","-"), armed=OR.diagnostics(e)["armed"])
    return after
R=[]
def row(n,**k): k.setdefault("after",probe(None)); R.append((n,k))
row("OFF 30 hangs, nothing else", hours=4, behave=W((30,31,"hang")))
row("ON 180 hangs, nothing else", hours=5, behave=W((180,181,"hang")))
row("null: ON 180-184 refused, no hang before", hours=4, behave=W((180,185,"raise")))
row("OFF 30 hangs, ON 180-184 refused", hours=4, behave=W((30,31,"hang"),(180,185,"raise")))
row("null: ON 180-184 refused, OFF 30 answers after 8 min", hours=4, behave=W((30,31,("slow",8)),(180,185,"raise")))
for h,n in (("hang","hangs"),(("slowraise",8),"raises after 8 min"),("raise","refused")):
    row(f"OFF 30 {n}, person picks Off 35", hours=4, behave=W((30,31,h)), actions={35:[mode(MODE_OFF)]})
    row(f"ON 180 {n}, person picks Off 185", hours=6, behave=W((180,181,h)), actions={185:[mode(MODE_OFF)]})
    row(f"ON 180 {n}, person picks Off 185, Auto 230", hours=7, behave=W((180,181,h)), actions={185:[mode(MODE_OFF)],230:[mode(MODE_AUTO)]})
    row(f"ON 180 {n}, person turns pump off 185", hours=6, behave=W((180,181,h)), actions={185:[lambda c,x,p:p(K,"off","u")]})
row("every call from 180 hangs, person picks Off 185", hours=6, behave=W((180,999,"hang")), actions={185:[mode(MODE_OFF)]})
row("OFF 30 hangs, crash at 41", hours=-20/60, behave=W((30,31,"hang")), after=restart(60))
row("ON 180 hangs, crash at 185", hours=124/60, behave=W((180,181,"hang")), after=restart(60))
row("ON 180 hangs, crash at 185, Off 5 min later", hours=124/60, behave=W((180,181,"hang")), after=restart(60,(5,MODE_OFF)))
row("ON 180 hangs, Off 183, crash at 185", hours=124/60, behave=W((180,181,"hang")), actions={183:[mode(MODE_OFF)]}, after=restart(60))
row("OFF 30 hangs, Off 35, crash at 41", hours=-20/60, behave=W((30,31,"hang")), actions={35:[mode(MODE_OFF)]}, after=restart(60))
row("every call from 180 hangs, Off 183, crash at 185", hours=124/60, behave=W((180,185,"hang")), actions={183:[mode(MODE_OFF)]}, after=restart(60))
row("OFF 30 hangs, Off 35, crash at 95", hours=34/60, behave=W((30,31,"hang")), actions={35:[mode(MODE_OFF)]}, after=restart(60))
row("null: OFF 30 refused, Off 35, crash at 41", hours=-20/60, behave=W((30,31,"raise")), actions={35:[mode(MODE_OFF)]}, after=restart(60))
row("null: ON 180 lands, crash at 185", hours=124/60, after=restart(60))
for i,(n,kw) in enumerate(R):
    if i%parts!=part: continue
    try: r=asyncio.run(rig.run(duty="off",**kw))
    except Exception as e: print(f"{i:03d} {n} ERR {e!r}"[:400],flush=True); continue
    print(f"{i:03d} {n:58} {r['switch']} stuck={r['stuck']} {r['after']} calls {[(l[0],l[1].split('.')[1][5:]+l[3][2:]) for l in r['log'] if l[2]==K]}",flush=True)
