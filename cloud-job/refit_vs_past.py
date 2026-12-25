"""Heat loss: the program's own heat_loss_refit beside the past-days test, on the same ten days of the same ten houses with the same wrong entered values.
Quantity: the scale on the house's heat loss (one figure for one- and two-zone houses). Truth scale 1; the entered model carries scale W.
Truth as in pasttest2: hot-water use and sun change by the day, outdoor sensor off by the day, mass, windows and use differ, efficiency differs by COP.
refit: predictions half an hour ahead (the program's default interval) from the sensors with the entered model and the MEASURED power, then the program's
own function with its own limits. Kinder to the refit than life: it normally sees planned power, and runs only after the drift alarm.
refit x3: the same, applied three times on the same days. Both take the floor slab's temperature from the return sensor; the program itself has only its own estimate, so both look better here than in life.
RULE, written 2026-12-25 22:30 CET before the result: the past-days test is "clearly better" only if it is within 25 % in at least 10 percentage points more
runs than the refit (one step; no answer counts as a miss), over the six wrong-value rows together, and has no more picks over 1.5x off. Otherwise heat loss stays with the refit.
past: best of seven factors on W, room error over 12 h stretches."""
src=open("pasttest2.py").read(); exec(src[:src.index("for hn,cfg in H.items():")])
# two zones: the indoor sensor stands on the upper floor, which is what the program fits from
sub("room=min(s.upper_floor_temperature,s.lower_floor_temperature)","room=s.upper_floor_temperature"); exec(src,ns)
import json; from datetime import timezone
from heatpump_optimizer.accuracy import heat_loss_refit,AccuracySample
from heatpump_optimizer.fabric_learning import HOUSE_LOSS_MIN_DELTA,HOUSE_LOSS_MAX_RESIDUAL
from heatpump_optimizer.coordinator import _house_loss_terms
def sim(p,R,clim,seg):
    m=ThermalModel(p); W=weather(clim,START); n=len(R["indoor"]); out=[]; buf=38.
    for a in range(0,n-seg+1,seg):
        b=a+seg; i=lambda k:float(R[k][a]); room=i("indoor") if seg<48 else float(np.mean(R["indoor"][max(0,a-1):a+2]))
        s=ThermalState(room_temperature=room,slab_temperature=i("return"),outdoor_temperature=i("outdoor"),upper_floor_temperature=room,lower_floor_temperature=room,dhw_temperature=i("tank"),buffer_tank_temperature=buf,wood_tank_temperature=40. if p.wood_tank_configured else None,dhw_hours_since_legionella=20.)
        w=WeatherSeries(outdoor_temps=R["outdoor"][a:b],wind_speeds=np.tile(W[1],11)[a:b],precipitation=np.tile(W[2],11)[a:b],solar_radiation=np.tile(W[3],11)[a:b]); d=R["dhwmode"][a:b]>0; ps=np.where(d,0,R["elec"][a:b]); pd=np.where(d,R["elec"][a:b],0)
        if p.dhw_enabled: r=m.simulate_trajectory_with_dhw(initial_state=s,space_power_schedule=ps,dhw_power_schedule=pd,weather=w,step_hours=(np.arange(a,b)%96)/4.,dt_hours=.25)
        else: r=m.simulate_trajectory(initial_state=s,power_schedule=ps,weather=w,dt_hours=.25)
        q=[np.asarray(x)[-seg:] for x in r[:6 if p.dhw_enabled else 5]]; rm=q[2] if p.two_zone_enabled else q[0]; buf=float(q[5 if p.dhw_enabled else 4][-1])
        out.append((a,rm,R["indoor"][a:b],float(np.mean(R["outdoor"][a:b])),float(np.mean(np.tile(W[3],11)[a:b]))))
    return out
def refit(p,sc,R,clim):
    q=dataclasses.replace(p,house_heat_loss_scale=sc); u,cap=_house_loss_terms(q); t0=START.replace(tzinfo=timezone.utc)
    # the end of one interval is the sensor reading at the start of the next
    x=sim(q,R,clim,2); S=[AccuracySample(when=t0+timedelta(minutes=30*(n+1)),predicted_temp=float(a[1][-1]),actual_temp=float(b[2][0]),outdoor_temp=a[3],solar_radiation=a[4]) for n,(a,b) in enumerate(zip(x,x[1:]))]
    return heat_loss_refit(S,current_scale=sc,base_u=u,capacity=cap,dt_hours=.5,min_delta=HOUSE_LOSS_MIN_DELTA,max_residual=HOUSE_LOSS_MAX_RESIDUAL,settle=timedelta(0),since=None)
def past(p,sc,R,clim):
    e=[float(np.sqrt(np.mean([np.mean((a-b)**2) for _,a,b,_,_ in sim(dataclasses.replace(p,house_heat_loss_scale=sc*f),R,clim,48)]))) for f in F]
    return sc*F[int(np.argmin(e))]
if __name__=="__main__":
    ok=lambda x:x is not None and .79<=x<=1.26; far=lambda x:x is not None and (x>1.5 or x<1/1.5)
    for cop in (.92,.75,1.25):
        runs=[]
        for hn,cfg in H.items():
            p,o=mk(cfg); g=lambda k:cfg.get(k,getattr(p,ATTR.get(k,k),None))
            for seed,cl in enumerate(("winter_cold","winter_mild","shoulder")):
                rng=np.random.default_rng(50+seed); tr=dict(cfg)
                for k in ("house_thermal_mass","window_area","dhw_daily_consumption","dhw_cooling_rate"):
                    if not("house" in k and p.two_zone_enabled) and g(k) is not None: tr[k]=g(k)*rng.uniform(.85,1.18)
                tr["heat_pump_cop_nominal"]=g("heat_pump_cop_nominal")*cop; assert mk(tr)[0].two_zone_enabled==p.two_zone_enabled
                runs.append((hn.split()[0],p,ns["series"](tr,cl,days=10,seed=seed),cl))
        for w in (1.,.65,1.55):
            V=defaultdict(list)
            for no,p,R,cl in runs:
                a=refit(p,w,R,cl); s=w
                for _ in range(3): s=refit(p,s,R,cl)["scale"] or s
                b=past(p,w,R,cl); V["refit"].append(a["scale"]); V["refit x3"].append(None if a["scale"] is None else s); V["past days"].append(b)
                print(json.dumps(dict(house=no,zones=2 if p.two_zone_enabled else 1,clim=cl,cop=cop,entered=w,refit=a["scale"],pairs=a["pairs"],refit3=V["refit x3"][-1],past=round(b,3))),flush=True)
            for k,v in V.items(): print(f"# efficiency x{cop} entered x{w} {k:10} of {len(v)}: no answer {sum(x is None for x in v)}, within 25 % {sum(map(ok,v))}, more than 1.5x off {sum(map(far,v))}",flush=True)
