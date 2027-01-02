"""Third design review of R13-SAVING-HOUSE. The designer's houses.py on the prototype, unchanged, with what each interval lost unseen written down beside it, and three houses of my own.
Run from the prototype's tree: KINDS=<the note's harness> python3 rev3.py SET ...   SEK; "off" is shown less true.
net: rule 7 as designed (limit 15 %). gross: only the intervals that lost, so that sun and people do not hide them. apart: the same, only while the real house was the warmer one, at most the heat it was
warmer by: the heat of which the step cannot know which house lost it. signed: the same, intervals with an opened window (rule 4) left out. All shares of the heat given."""
import os, sys, math
sys.path[:0]=[os.environ["KINDS"]]
import houses as HH
import numpy as np
from concurrent.futures import ProcessPoolExecutor
class Mine(HH.One):
    """air, slab, deep wall, with sun, leak by wind, ventilation by the hour, windows by warmth only while someone is home"""
    def run(s,kw,out,u,h,wind,cold):
        o=s.o; q=kw*s.m.compute_cop(out); wall,cw,sun,sl=o.get("wall",.7),o.get("cw",8.),o.get("sun",.0095),o.get("slab",5.5)
        for i in range(round(120*o.get("H",.5))):
            dt=1/120; t=(h+i/120)%24; v=0.; g=.55 if 17<=t<23 else .2
            for a,b,x in o.get("vent",()):  v+=x if (a<=t<b if a<b else t>=a or t<b) else 0.
            for a,b,x in o.get("gain",()):  g+=x if a<=t<b else 0.
            w=o.get("warm")
            if w: s.open=(w[1]<=t<w[2]) and (s.T>w[0] or (s.open and s.T>w[0]-.7)); v+=w[3] if s.open else 0.
            e=.9*(s.B-s.T); f=wall*(s.W-s.T)
            s.T+=dt*(e+f+g+sun*u-(.11*s.k+v)*(s.T-out))/s.cr; s.B+=dt*(q-e)/sl; s.W+=dt*(-f-.04*s.k*(s.W-out))/cw
def one(job):
    from heatpump_optimizer import saving_house as SH, ledger as L
    name,season,ctl,o=job; note=[]; step,own,told=SH.step,SH._quicker,SH._told
    if o.get("mine"): HH.One=Unread if o.get("unread") else Mine
    if o.get("sp"): slab_pace()
    if os.environ.get("PAIR"): pair(name)
    def kept(opt,gap,opening,closing,plan,hours,target,**k):
        r=step(opt,gap,opening,closing,plan,hours,target,**k)
        if SH._FOLLOWS_WARMTH==.25 and SH._quicker is own:
            heat=opt._stored_thermal_energy; rooms=SH._rooms(opt)
            lead=heat(opening)-heat(SH.beside(opening,{n:v for n,v in gap.items() if n in rooms})) if gap else 0.
            note.append((r.unseen_kwh,lead,(plan["electrical_power"]*opt.model.compute_cop(plan["outdoor_temp"]))*hours))
        return r
    SH.step=kept
    row=HH.one(job); SH.step=step
    n=np.array(note[-round(o.get("days",30)*24/o.get("H",.5)):]); lost,lead,given=n.T; G=given.sum()
    gross=np.maximum(lost,0.); apart=np.minimum(gross,np.maximum(lead,0.))
    return f"{row} || net {lost.sum()/G:+.3f} gross {gross.sum()/G:.3f} apart {apart.sum()/G:.3f}"
def j(n,s,**o): return (n,s,"shift",{"mine":1,"seed":31,**o})
Y={"up":2.,"low":21.}; Z={"up":1.,"low":21.}; N={"up":2.}
STONE=dict(wall=1.1,cw=25.,sun=.022,vent=((22.,6.5,.12),)); TIMBER=dict(cr=2.2,wall=.4,cw=4.,slab=3.,vent=((17.5,18.5,.25),(6.5,7.,.25)),gain=((17.,21.,.8),)); HOME=dict(warm=(22.,16.,23.,.35),gain=((18.,22.,1.),),sun=.014)
S=HH.SETS
S["mine"]=[j(f"{h}, {m}, +{k['up']:g}/-1, night {k.get('low',19.5)}",m,**d,**k) for h,d in(("stone, bedroom ajar at night",STONE),("timber, cooks and bathes",TIMBER),("opens when warm, if home",HOME)) for m in("jan","mar") for k in(Y,N,Z)]
S["minenull"]=[(f"{h}, jan, plain","jan","plain",{"mine":1,"seed":31,**d}) for h,d in(("stone",STONE),("timber",TIMBER),("home",HOME))]
class Unread(Mine):
    """the same, its slab without a thermometer: the product sees the model's own"""
    def run(s,kw,out,u,h,wind,cold):
        st=s.state(out); s.est=s.m.simulate_step(st,kw,out,wind,0.,u,s.o.get("H",.5)).slab_temperature; super().run(kw,out,u,h,wind,cold)
    def state(s,out):
        from dataclasses import replace
        return replace(super().state(out),slab_temperature=s.__dict__.get("est",s.B))
def slab_pace():
    """a trial, rule 5 for the slab too: its surprise's slope on its modelled change, by the prototype's own sums"""
    from heatpump_optimizer import saving_house as SH
    base=SH._unshared; kept={}
    def un(rooms,moved,walked,taught,hours):
        out,sums=base(rooms,moved,walked,taught,hours); key=(SH._FOLLOWS_WARMTH,SH._quicker is OWN)
        mod,was,shut,ow,oth=(np.array([x.slab_temperature]) for x in walked); b=kept.get(key,np.zeros((9,1))); ch=mod-was
        kept[key]=SH._told(b,was,ch,shut-mod,np.array([False]),hours); q=OWN(b)*(oth-ow-ch)
        return {**out,"slab_temperature":out["slab_temperature"]+float(q[0])},sums
    OWN=SH._quicker; SH._unshared=un
def sol(n,s,d=30,**o): return (f"solver {d} days: {n}, {s}",s,"solver",{"mine":1,"seed":31,"days":d,**o})
for m in("jan","mar"): S["sol_"+m]=[sol(h+t,m,**d,**f) for h,d in(("timber, cooks and bathes",TIMBER),("opens when warm, if home",HOME)) for t,f in(("",{}),(", never under 21",{"floor":21.}))]
S["why"]=[sol("timber, "+n,"jan",**{**TIMBER,**d}) for n,d in(("no cooking or bath air",{"vent":()}),("half the kitchen and bath air",{"vent":((17.5,18.5,.125),(6.5,7.,.125))}),("room of 3.5 kWh/K",{"cr":3.5}),("room of 3.5, half the air",{"cr":3.5,"vent":((17.5,18.5,.125),(6.5,7.,.125))}))]
def dsol(n,s,**o): return (f"solver 30 days: designer's house, {n}, {s}",s,"solver",{"seed":31,**o})
S["sol_d"]=[dsol("no window","jan"),dsol("airing 2","jan",air=(7.,21.)),dsol("airing 2","mar",air=(7.,21.)),dsol("open every night, never under 21","jan",night=21.,floor=21.)]
Q={"vent":(),"cr":3.5}
S["firm"]=[sol("timber, room 3.5, no window, "+n,"jan",**{**TIMBER,**Q,**d}) for n,d in(("other weather",{"seed":7}),("no evening gain",{"gain":()}),("slab as the designer's",{"slab":5.5}),("wall as the designer's",{"wall":.7,"cw":8.}))]
S["slab"]=[sol(n,"jan",**{**TIMBER,**d}) for n,d in(("timber, no window, slab unread",{**Q,"unread":1}),("timber, cooks and bathes, slab unread",{"unread":1}),("timber, no window, pace for the slab too",{**Q,"sp":1}),("timber, cooks and bathes, pace for the slab too",{"sp":1}))]
S["slabrest"]=[(n,z,c,{**o,"sp":1}) for a in("null","airing","stove","jnight","mine","opens","tank") for n,z,c,o in S[a] if not (o.get("conf") or {}).get("two_zone")]
S["slabsol"]=[(n,z,c,{**o,"sp":1}) for n,z,c,o in S["sol_d"][:3]+[S["sol_mar"][0]]]
S["same"]=[sol("timber, room 3.5, no window","jan",**{**TIMBER,**Q}),sol("timber, no window, pace for the slab too","jan",**{**TIMBER,"vent":(),"sp":1})]
def pair(name):
    """PAIR=1: 'before' reads as the gap closing by every surprise that closes it (own), 'alone' as no rule at all (shared)"""
    from heatpump_optimizer import saving_house as SH
    own,base=SH._quicker,SH._unshared
    def un(rooms,moved,walked,taught,hours):
        if SH._FOLLOWS_WARMTH==.25 and SH._quicker is own: return base(rooms,moved,walked,taught,hours)
        if SH._FOLLOWS_WARMTH!=-1.: return moved,taught
        mod,was,shut,ow,oth=(np.hstack([np.asarray(vars(s)[n],dtype=float) for n in rooms]) for s in walked)
        su,ap=shut-mod,oth-mod; keep=np.where(su*ap>0,np.sign(ap)*np.minimum(abs(su),abs(ap)),0.); left=iter((ap-keep).tolist())
        return {**moved,**{n:[next(left) for _ in moved[n]] if isinstance(moved[n],list) else next(left) for n in rooms}},taught
    SH._unshared=un; HH.RULES=("this","before","alone")
if __name__=="__main__":
    jobs=[x for a in sys.argv[1:] for x in S[a]]
    with ProcessPoolExecutor(int(os.environ.get("JOBS","4")),max_tasks_per_child=1) as ex:
        for r in ex.map(one,jobs): print(r,flush=True)
