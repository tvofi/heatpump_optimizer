"""Delta reviewer's own rows, on the final reviewer's rig.py. One line per house: the switch's history and the calls to it.
usage: d1.py <part> <parts>  (cwd = tree, PYTHONPATH=tests:tests/hastub:<folder of rig.py>)"""
import asyncio, sys, rig
from rig import OR
from heatpump_optimizer import boost
part, parts = int(sys.argv[1]), int(sys.argv[2])
def st(e,v,user=None): return lambda c,h,put: put(e,v,user)
def on(k): return "heat" if k.startswith("climate") else "on"
def win(e,*rules):
    def f(m,ent,s,d):
        if ent!=e: return None
        for a,b,how in rules:
            if a<=m<b: return how
    return f
bst=lambda on_=True: (lambda c,h,p: boost.set_channel(c,"space",on_))
def reload_(c,h,p):
    async def go():
        async def restore(): await OR.async_unload(h,c.entry,c.effective_config,final=False)
        await c.async_shutdown(restore)
    return go()
R=[]
def row(n,**k): R.append((n,k))
for k in ("switch.hp","climate.hp","input_boolean.hp"):
    o=on(k)
    for who,u in (("person","u"),("button",None)):
        row(f"{k} OFF raises+arrives 30-40, {who} on 33",kind=k,hours=3,behave=win(k,(30,41,"raise+arrive")),actions={33:[st(k,o,u)]})
        row(f"{k} ON raises+arrives 180-190, {who} off 183",kind=k,hours=4,behave=win(k,(180,191,"raise+arrive")),actions={183:[st(k,"off",u)]})
        row(f"{k} boost 45 ON raises+arrives 45-49, {who} off 47",kind=k,hours=3,behave=win(k,(45,50,"raise+arrive")),actions={45:[bst()],47:[st(k,"off",u)]})
        row(f"{k} OFF raises 30-40, shows off only at 32, {who} on 34",kind=k,hours=3,behave=win(k,(30,40,"raise")),actions={32:[st(k,"off")],34:[st(k,o,u)]})
        row(f"{k} OFF answers after 4 min, {who} on at 35",kind=k,hours=3,behave=win(k,(30,31,("slow",4))),actions={35:[st(k,o,u)]})
        row(f"{k} OFF returns, shows 4 min late, {who} on 36",kind=k,hours=3,behave=win(k,(30,31,("late",4))),actions={36:[st(k,o,u)]})
        row(f"{k} OFF raises, {who} off 32 and on 34",kind=k,hours=3,behave=win(k,(30,40,"raise")),actions={32:[st(k,"off",u)],34:[st(k,o,u)]})
k="switch.hp"; W=lambda *r: win(k,*r)
row("OFF refused 30-34",hours=3,behave=W((30,35,"raise")))
row("ON refused 180-184",hours=4,behave=W((180,185,"raise")))
row("OFF refused all",hours=5,behave=W((30,400,"raise")))
row("OFF dropped without error at 30",hours=3,behave=W((30,31,"lose")))
row("OFF raises after 3 min, 30-40",hours=3,behave=W((30,40,("slowraise",3))))
row("OFF hangs at 30",hours=3,behave=W((30,31,"hang")))
row("ON hangs at 180",hours=5,behave=W((180,181,"hang")))
row("away 29-34",hours=3,actions={29:[st(k,"unavailable")],34:[st(k,"on")]})
row("two writers: OFF slow 5 at 30, boost ON 32",hours=3,behave=W((30,31,("slow",5))),actions={32:[bst()]})
row("two writers: OFF raises 30-36, boost ON 33",hours=3,behave=W((30,37,"raise")),actions={33:[bst()]})
row("two writers: boost ON slow 5 at 45, boost off 47",hours=3,behave=W((45,46,("slow",5))),actions={45:[bst()],47:[bst(False)]})
row("two writers: boost ON slow+raise 5 at 45, boost off 47",hours=3,behave=W((45,46,("slowraise",5))),actions={45:[bst()],47:[bst(False)]})
row("two writers: boost at 60 with the cycle",hours=3,behave=W((58,64,"raise")),actions={60:[bst()]})
for w in ("raise","raise+arrive",("slow",4),"hang"):
    row(f"reload at 32, OFF {w}",hours=2,behave=W((30,32,w)),actions={32:[reload_]})
    row(f"reload at 182, ON {w}",hours=4,behave=W((180,182,w)),actions={182:[reload_]})
V="switch.vvc"
def both(c,h): h.states.set("switch.circ",rig.FakeState("on"))
CF={"space_circulation_pump_entity":"switch.circ"}
for a,b,h in ((105,108,"raise"),(105,108,"raise+arrive"),(105,106,("slow",3)),(105,106,"hang")):
    row(f"both pumps, hot-water pump {h} {a}-{b}",hours=3,tune=both,cfg=CF,behave=win(V,(a,b,h)),kind="switch.hp")
    row(f"both pumps, hot-water pump {h} {a}-{b}, person undoes 107",hours=3,tune=both,cfg=CF,behave=win(V,(a,b,h)),
        actions={107:[lambda c,h_,p:p(V,"off" if h_.states.get(V).state=="on" else "on","u")]})
for i,(n,kw) in enumerate(R):
    if i%parts!=part: continue
    for duty in ("off","control"):
        try: r=asyncio.run(rig.run(duty=duty,**kw))
        except Exception as e: print(f"{i:03d} {duty} {n} ERR {e!r}"[:300],flush=True); continue
        e=kw.get("kind","switch.hp"); ents=(V,"switch.circ") if "both" in n else (e,)
        h=r["switch"] if "both" not in n else [r["every"][x] for x in ents]
        print(f"{i:03d} {duty:7} {n:62} {h} calls {[(l[0],l[1].split('.')[1][5:]+l[3][2:]) for l in r['log'] if l[2] in ents]}",flush=True)
