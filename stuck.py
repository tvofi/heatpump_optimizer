import sys
sys.path[:0]=['tests','tests/hastub','custom_components',__file__.rpartition('/')[0] or '.']
import io,contextlib
import numpy as np
from datetime import datetime,timedelta,timezone
import harness, room_plant as P
from heatpump_optimizer import bare_valves as bv
NOW=datetime(2027,1,12,6,40,tzinfo=timezone.utc); good={NOW.date()-timedelta(days=i):True for i in range(1,8)}
def V(n,k,at=100.,acc=True):
    v=bv.Valve(f"valve.{n}","r",k,at); return v._replace(accepted=bv.acceptance(v)) if acc else v
def proof(v):
    b=NOW-timedelta(days=3); low=0. if v.kind=="switch" else 25.
    s=lambda b,c:bv.Silence(b,low,b+timedelta(hours=1),100.,False,True,c)
    return v._replace(on_battery=False,proof=bv.Proof(v.entity_id,v.registry_id,True,s(b-timedelta(hours=4),False),s(b,True)))
def R(*vs,over=2.,flow=1.,**k): return bv.BareRoom(tuple(vs),flow,21.+over,.5,21.,18.,**k)
def go(name,rooms,c,other=0,orad=0):
    O=bv.judge(bv.House(NOW,c,other,orad,good),rooms); n=len(rooms)+other
    low=[o.opening_pct is not None and min(o.opening_pct)<100 for o in O]
    st=[a or (v.opening_pct is None or v.opening_pct<73) for a,v in zip(low,[r.valves[0] for r in rooms])]
    print(f"{name:66s} {c}: told down {sum(low)}, standing down {sum(st)} of {n}; flow open {sum(r.flow_share for r,s in zip(rooms,st) if not s):.1f}", [(o.reason, o.opening_pct and min(o.opening_pct)) for o in O])
    return O
loops=lambda at,acc=True,**k:R(*(V(f"l{i}","switch",at,acc) for i in range(4)),over=-1.,**k)   # a floor of four loops
pos=lambda i,sure=True:R((proof if sure else (lambda v:v))(V(f"p{i}","position")),over=2.+i/10)
for at,t in ((100.,"null: the loops stand open"),(0.,"four loops stand shut, told to open"),(None,"four loops silent after shutting")):
    for c in (-20.,8.):
        go(t+"; 3 proven position rooms",[loops(at,is_lowered=at!=100.),*map(pos,range(3))],c)
go("four loops shut by hand; 3 proven position rooms",[loops(0.,by_hand=True),*map(pos,range(3))],-20.)
go("four loops shut, never accepted; 3 proven shut rooms",[loops(0.,acc=False),*(R(proof(V(f"s{i}","switch")),over=2.+i/10) for i in range(3))],-20.)
go("the same, unproven positions",[loops(0.,acc=False),*(pos(i,False) for i in range(3))],-20.)
go("one switch silent of one+2 pos.",[R(V("x","switch",None),over=-1.,is_lowered=True),pos(0),pos(1)],-20.)
for n,p in (("3 proven shut, 1 shut",[0]*4),("half shut",[0,0,100,100]),("3 at 25 %, 1 shut",[25,25,25,0]),("half: 1 at 25, 1 shut",[25,0,100,100])):
    t=P.stopped(p,[-20.]*336); print(f"coldest at -20 C, {n}: 12 h {t[11]:.1f}, 7 d {t[167]:.1f}")
