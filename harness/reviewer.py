"""Reviewer's own month: the prototype's saving_house.settled + the real MonthlyLedger + build_savings_row, beside a twin house.
Run from the prototype tree: python3 rev.py ARMSET   (own weather, prices and house; nothing of the design's harness but kinds.build)"""
import os, sys, math, logging
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
logging.disable(50)
sys.path[:0]=["tests/hastub","tests","custom_components",os.environ.get("KINDS","")]
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np

CLIM={"jan":(-3.,3.,2.5,120.,1.1,.8,1),"apr":(6.,6.,2.5,600.,.9,.6,4),"jul":(18.,6.,2.5,750.,.5,.4,7)}  # mean, half-swing, day sd, sun, price, swing, month
def sky(season,days,seed):
    m,a,sd,s,pr,sw,_=CLIM[season]; g=np.random.default_rng(seed); off=0.; O=[];U=[];P=[]
    for d in range(days):
        off=.7*off+g.normal(0,sd); cl=g.uniform(.15,1.); lvl=pr*g.uniform(.7,1.3)
        for q in range(48):
            h=q/2; O.append(m+off+a*math.sin((h-9)/24*2*math.pi)); U.append(s*cl*max(0.,math.sin((h-5)/15*math.pi)) if 5<h<20 else 0.)
            P.append(max(.05,lvl+pr*sw*(.55*math.exp(-((h-8)/2)**2)+.75*math.exp(-((h-18.5)/2.5)**2)-.5*math.exp(-((h-3)/3)**2))))
    return map(np.array,(O,U,P))

class Mine:
    """Own house: air, slab and a deep wall the model does not have, people, windows with hysteresis."""
    def __init__(s,loss,opens,cop,model,kw=.7): s.T,s.B,s.W=21.,23.,20.5; s.k,s.o,s.c,s.m,s.open=loss,opens,cop,model,False; s.kw=kw
    def run(s,kw,o,u,h,wind):
        q=kw*s.m.compute_cop(o)*s.c
        for i in range(30):
            dt=1/60; hh=(h+i/60)%24; ppl=.55 if 17<=hh<23 else .2
            if s.o: s.open = s.T>s.o or (s.open and s.T>s.o-.7)
            vent=(.5*max(0.,s.T-o)) if s.open else 0.
            a=.9*(s.B-s.T); w=s.kw*(s.W-s.T)
            s.T+=dt*(a+w+ppl+.0095*u-.11*s.k*(s.T-o)-vent)/3.5; s.B+=dt*(q-a)/5.5; s.W+=dt*(-w-.04*s.k*(s.W-o))/8.
    def state(s,o):
        from heatpump_optimizer.thermal_model import ThermalState
        return ThermalState(room_temperature=s.T,slab_temperature=s.B,upper_floor_temperature=s.T,lower_floor_temperature=s.T,outdoor_temperature=o,buffer_tank_temperature=35.)

class Exact:
    """The model itself, with what the plan really commands: a valve target, a gas source."""
    def __init__(s,opt,start): s.opt,s.s=opt,start
    def run(s,kw,o,u,h,wind,vt=None,src=None):
        gas=0.
        for _ in range(2):
            s.s=s.opt.model.simulate_step(s.s,kw,o,wind,0.,u,.25,valve_target=vt,source=src); gas+=s.opt.model._step_source_kw/2
        return gas
    def state(s,o): return replace(s.s,outdoor_temperature=o)

def one(job):
    import copy
    name,season,kind,ctl,o_=job; o={"loss":1.,"opens":None,"cop":1.,"up":1.,"down":1.,"days":30,"seed":11,"night":19.5,"fix":False,**o_}
    from heatpump_optimizer import saving_house as SH, ledger as L
    from heatpump_optimizer.optimizer import HeatPumpOptimizer
    from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries, ThermalState
    from heatpump_optimizer.valve_store import SecondSource
    import kinds
    from profiles import solve_inputs
    conf={"two_zone":False,"dhw":False,"buffer_tank_volume":0.,**o.get("conf",{})}
    opt,_c,gas_on=kinds.build(conf,{}); WATER,wind=.2,2.
    if o.get("mass"): opt.model=ThermalModel(replace(opt.model.params,room_thermal_mass=o["mass"],slab_thermal_mass=5.5,slab_heat_transfer=.9))
    days,lead=o["days"],3
    O,U,P=sky(season,days+lead+2,o["seed"]); mon=CLIM[season][6]
    t0=datetime(2026,mon,1,tzinfo=timezone.utc)-timedelta(days=lead)
    hr=np.arange(48)/2; want=np.where((hr>=22)|(hr<6.5),o["night"],21.)
    s0=ThermalState(room_temperature=21.,slab_temperature=22.,upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=35.)
    mk=(lambda:Mine(o["loss"],o["opens"],o["cop"],opt.model,o.get("kw",.7))) if kind=="mine" else (lambda:Exact(opt,s0))
    a,b=mk(),mk(); led=L.MonthlyLedger(); heat=opt._stored_thermal_energy
    SRC=SecondSource(capacity_kw=np.full(48,8.),design_spread_k=5.) if gas_on else None; GP=o.get("gas",.5)
    ser=lambda x,y:WeatherSeries(outdoor_temps=np.full(2,x),wind_speeds=np.full(2,wind),precipitation=np.zeros(2),solar_radiation=np.full(2,y))
    tot=dict.fromkeys("paid kwh twin dh today th fuel gaskwh".split(),0.); cops=[]; res=None; lows=[];vts=[]; house=None
    for k in range((days+lead)*48):
        q=k%48; x,y,pr=float(O[k]),float(U[k]),float(P[k]); when=t0+timedelta(minutes=30*k); book=k>=lead*48
        s,t=a.state(x),b.state(x); vt=src=None
        if ctl=="solver":
            if k%8==0:
                w=slice(k,k+48)
                res=opt.optimize(inputs=solve_inputs(initial_state=s,prices=P[w],outdoor_temps=O[w],wind_speeds=np.full(48,wind),precipitation=np.zeros(48),solar_radiation=U[w],start_time=when.replace(tzinfo=None),second_source=SRC,source_cost=np.full(48,GP) if gas_on else None))
            kw=float(res.power_schedule[k%8]); 
            if len(res.valve_target_schedule): vt=float(res.valve_target_schedule[k%8]); vts.append(vt)
            if SRC: src=SRC.at(0)
            goal=21.
        else:
            goal=float(want[q]); day=P[k-q:k-q+48]; r=np.argsort(np.argsort(day,kind="stable"),kind="stable")[q]
            aim=goal+(0. if ctl=="plain" else o["up"] if r<16 else -o["down"] if r>=32 else 0.)
            kw=float(np.mean(opt._compute_baseline_power(ser(x,y),s,.25,np.full(2,aim),start=s)[0]))
            if o.get("vt"): vt=aim; kw=kw if r>=16 else min(opt.model.params.max_electrical_power,kw*1.5+.5)
            if SRC and (r>=24 or ctl=="plain"): src=SRC.at(0); kw*=.5
        tkw=float(np.mean(opt._compute_baseline_power(ser(x,y),t,.25,np.full(2,goal),start=t)[0]))
        held=float(np.mean(opt._compute_baseline_power(ser(x,y),s,.25,np.full(2,goal))[0]))
        pred=s
        for _ in range(2): pred=opt.model.simulate_step(pred,kw,x,wind,0.,y,.25,valve_target=vt,source=src)
        gas=a.run(kw,x,y,q/2,wind,*([] if kind=="mine" else [vt,src])) or 0.; b.run(tkw,x,y,q/2,wind)
        nx=float(O[k+1]); e,f=a.state(nx),b.state(nx); cop=opt.model.compute_cop(x)
        pend={"when":when,"diag":{"rain":0.,"state":s,"planned":{"electrical_power":kw,"outdoor_temp":x,"wind_speed":wind,"precipitation":0.,"solar_radiation":y,"external_heat_kw":0.,"humidity":None}},
              "reference_target":goal,"reference_dhw_kw":WATER,"comfort_kw":0.,"steady_cop":cop,"power":kw+WATER,"spot_price":pr,"grid_fee":0.,"wood_heated":None,"valve_target":vt}
        so=opt
        if o.get("fuel") and gas>0: pend["fuel"]={"hybrid":[gas,GP]}
        if o["fix"]:  # the same step told what was really commanded
            so=copy.copy(opt); so.model=copy.copy(opt.model); sim=type(opt.model).simulate_step
            so.model.simulate_step=lambda *A,_m=so.model,**K:sim(_m,*A,**K,**({"valve_target":vt,"source":src} if "external_heat_kw" in K else {}))
        done=SH.settled(house if not book else led.reference_house,so,pend,e,.5,2.,(None,False) if o.get('unread') and gas_on and k%48<o['unread'] else (src,True))
        house=done["reference_house"]
        if not book:
            led.reference_house=house; continue
        if gas_on: done={**done,"hybrid_basis":True,**({"fuel":{"hybrid":[gas,GP]}} if gas>0 else {})}
        led.observe_spot_and_settle_savings(when,pr,done,(kw+WATER)*.5,.5)
        E=.5*pr; tot["paid"]+=(kw+WATER)*E; tot["kwh"]+=(kw+WATER)*.5; tot["twin"]+=(tkw+WATER)*E; tot["today"]+=(held+WATER)*E
        tot["dh"]+=heat(e)-heat(s)-heat(f)+heat(t); tot["th"]+=heat(pred)-heat(s); tot["fuel"]+=gas*.5*GP; tot["gaskwh"]+=gas*.5; cops.append(cop); lows.append((s.room_temperature,t.room_temperature))
    each=tot["paid"]/tot["kwh"]/np.mean(cops); key=f"2026-{mon:02d}"
    row=L.build_savings_row(led,key,datetime(2026,mon+2,1,tzinfo=timezone.utc),hybrid_configured=bool(gas_on))
    idle=row['savings_sek'] is None and row['heat_unseen']  # the month states none; what it would have said stands here
    if row['savings_sek'] is None: row={**row,'savings_sek':row['baseline_sek']-row['actual_sek']-(tot['fuel'] if gas_on else 0.)}
    truth=tot["twin"]-tot["paid"]+tot["dh"]*each-tot["fuel"]; today=tot["today"]-tot["paid"]+tot["th"]*each-tot["fuel"]; R=np.array(lows)
    return f"{name:34s} bill {tot['paid']:7.1f} fuel {tot['fuel']:6.1f} true {truth:7.1f} | shown {row['savings_sek']:7.1f} off {row['savings_sek']-truth:+7.1f}{' NONE STATED' if idle else ''} ({100*(row['savings_sek']-truth)/tot['paid']:+5.1f}% of bill) | today off {today-truth:+7.1f} | room {R[:,0].mean():.1f} twin {R[:,1].mean():.1f} gap {led.reference_house['gap']['room_temperature']:+.1f} gas {tot['gaskwh']:.0f} vt {min(vts or [0]):.0f}..{max(vts or [0]):.0f}"

W={"opens":23.}
SETS={
"solved":[("jan, the solver's own plan","jan","mine","solver",{"days":8}),("jan, solver, model as house (null)","jan","exact","solver",{"days":8}),("apr, solver, opens 23","apr","mine","solver",{"days":8,"opens":23.}),("jan, solver, seed 5","jan","mine","solver",{"days":8,"seed":5})],
"fuel":[(f"{1+z}z gas, its kW in the fuel entry","jan","exact","shift",{"fuel":1,"conf":{**{"buffer_tank_volume":500.,"mixing_valve_mode":"manual","gas":True},"two_zone":z}}) for z in(False,True)]+[("apr +1/-1 opens 23, 2nd seed","apr","mine","shift",{"opens":23.,"seed":5}),("apr +2/-1 opens 23, 2nd seed","apr","mine","shift",{"opens":23.,"up":2.,"seed":5}),("jul shift 2nd seed","jul","mine","shift",{"opens":23.,"seed":5}),("jul shift +2 opens 23","jul","mine","shift",{"opens":23.,"up":2.})],
"fast":[(f"{n}{' told' if f else ''}","jan","exact","shift",{"fix":f,"conf":{**c,"two_zone":z},**e}) for z in(False,True) for n,c,e in((f"{1+z}z written valve",{"buffer_tank_volume":500.,"mixing_valve_mode":"smart_write","mixing_valve_write_entity":"number.v"},{"vt":1}),(f"{1+z}z gas",{"buffer_tank_volume":500.,"mixing_valve_mode":"manual","gas":True},{})) for f in(False,True)],
"fit":[(f"jan shift, model room mass {m}","jan","mine","shift",{"mass":m}) for m in(3.5,5.,7.,9.,11.5)]+[("jan shift 21 flat, mass 7","jan","mine","shift",{"mass":7.,"night":21.}),("apr +2/-1 opens 23, mass 7","apr","mine","shift",{"mass":7.,"up":2.,"opens":23.}),("apr +1/-1 opens 23 21 flat mass 7","apr","mine","shift",{"mass":7.,"night":21.,"opens":23.})],
"why":[("jan shift, model itself as house (null)","jan","exact","shift",{})]+[(f"jan shift, wall conductance {w}","jan","mine","shift",{"kw":w}) for w in(0.,.35,.7,1.5,3.)]+[("jan shift, as model +2/-2 (null)","jan","exact","shift",{"up":2.,"down":2.}),("apr shift +2/-1, model (null)","apr","exact","shift",{"up":2.})],
"split":[(f"jan shift 19.5: {n}","jan","mine","shift",c) for n,c in(("windows at 23",{"opens":23.}),("windows never",{}),("windows at 24.5",{"opens":24.5}),("windows at 22",{"opens":22.}),("no window, +2/-1",{"up":2.}),("windows 23, +1/0",{"opens":23.,"down":0.}),("no window seed 5",{"seed":5}),("windows 23 seed 5",{"opens":23.,"seed":5}))],
"two":[(f"{s} {c} night {n}",s,"mine",c,{**W,"night":n}) for s in("jan","jul") for c in("plain","shift") for n in(19.5,21.)],
"hunt":[("jan shift pump +25% heat","jan","mine","shift",{**W,"cop":1.25}),("jan shift pump -20% heat","jan","mine","shift",{**W,"cop":.8}),("jan plain pump +25%","jan","mine","plain",{**W,"cop":1.25}),
 ("jan shift +2/-1 loss x0.8","jan","mine","shift",{**W,"up":2.,"loss":.8}),("jan shift +2/-1 loss x1.25","jan","mine","shift",{**W,"up":2.,"loss":1.25})]+
 [(f"apr shift +{u:g}/-1 opens {w}","apr","mine","shift",{"opens":w,"up":u}) for u in(1.,2.) for w in(None,23.,22.)]+[("apr plain opens 22","apr","mine","plain",{"opens":22.})],
"gas":[(f"{1+z}z gas{n}","jan",h,"shift",{"conf":{"buffer_tank_volume":500.,"mixing_valve_mode":"manual","gas":True,"two_zone":z},**e}) for z in(False,True) for h in("exact",) for n,e in(("",{}),(", unread 6 h a day",{"unread":12}))],
"valve":[(f"{1+z}z written valve","jan","exact","shift",{"vt":1,"conf":{"buffer_tank_volume":500.,"mixing_valve_mode":"smart_write","mixing_valve_write_entity":"number.v","two_zone":z}}) for z in(False,True)],
"setnew":[(f"{1+z}z {n}","jan","exact","solver",{"days":8,"conf":{"two_zone":z,"buffer_tank_volume":500.,**c}}) for z in(False,True) for n,c in(("set valve",{"mixing_valve_mode":"smart_write","mixing_valve_write_entity":"number.v"}),("gas",{"mixing_valve_mode":"manual","gas":True}))],
"set":[(f"{n}{' told' if f else ''}","jan","exact","solver",{"days":8,"fix":f,"conf":c}) for n,c in(
   ("1z 500 l set valve",{"buffer_tank_volume":500.,"mixing_valve_mode":"smart_write","mixing_valve_write_entity":"number.v"}),
   ("2z 500 l set valve",{"two_zone":True,"buffer_tank_volume":500.,"mixing_valve_mode":"smart_write","mixing_valve_write_entity":"number.v"}),
   ("1z 500 l gas",{"buffer_tank_volume":500.,"mixing_valve_mode":"manual","gas":True}),
   ("2z 500 l gas",{"two_zone":True,"buffer_tank_volume":500.,"mixing_valve_mode":"manual","gas":True}),
   ("1z 500 l manual (null)",{"buffer_tank_volume":500.,"mixing_valve_mode":"manual"})) for f in(False,True) if not(f and "null" in n)],
}
if __name__=="__main__":
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "4"))) as ex:
        for r in ex.map(one,[j for a in sys.argv[1:] for j in SETS[a]]): print(r,flush=True)
