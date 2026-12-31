"""D17-s2 numeric/boolean setup fields: does the documented effect of each appear in the published plan, and survive a restart?

Metric: per field, the oracle's published quantity in arm A and arm B (the field changed on the real wizard page), and in arm B
after a restart (new coordinator, same entry, same Store disk). `holds` = the documented direction, in the live and restart arms.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2/cells.py   (~1 min, 3 processes)
Expected: RESULT cells_failing =0, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4 vCPU.
Perturbation: --stub swaps ThermalParameters/OptimizationConfig loading for the defaults, so the cells fail, but for thermal.optimization_interval, thermal.comfort_weight
(also read outside those loaders) and building_describe.upper_floor_emitter (its oracle is equality).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import *
from multiprocessing import Pool
def H(d,k): return [x for x in d["horizon"][k][:96]]
def hrs(d): return [datetime.fromisoformat(t).hour for t in d["horizon"]["t"][:96]]
def E(d): return sum(H(d,"space_power"))*.25
def drop(d): r=H(d,"room"); return r[0]-r[7]
def sel(d,k,f): return [v for v,h in zip(H(d,k),hrs(d)) if f(h)]
day=lambda h:7<=h<22
night=lambda h:not day(h)
late=lambda h:h>=2 and h<7
mean=lambda x:sum(x)/len(x)
def paid(d): p=H(d,"price");s=H(d,"space_power");return sum(a*b for a,b in zip(p,s))/max(sum(s),1e-9)
def dev(d): return mean([abs(v-(21 if day(h) else 19.5)) for v,h in zip(H(d,"room"),hrs(d))])
def lowpos(d):
    v=[x for x in H(d,"space_power") if x>0.05]; return min(v) if v else 0
def dhwE(d): return sum(x or 0 for x in d["horizon"].get("dhw_power") or [])*.25
def at(d,k,h): return [v for v,x in zip(H(d,k),hrs(d)) if x==h][0]
W={"dhw":{"dhw_enabled":True}}
def dh(**k): return {"dhw":{"dhw_enabled":True,**k}}
TZ=lambda **k:{"zones":{"two_zone":True,**k}}
SUN={"user_sensors":{"solar_radiation_entity":"sensor.sun"}}
def sun(h): h.set("sensor.sun",500,unit_of_measurement="W/m²",device_class="irradiance")
def mg(*ds):
    o={}
    for d in ds:
        for k,v in d.items(): o[k]={**o.get(k,{}),**v}
    return o
def T(step,a,b,**kw): return dict(A={step:a},B={step:b},**kw)
COLD=dict(outdoor=-15.0,fc_out=-15.0)
up=lambda a,b:b>a+1e-6; dn=lambda a,b:b<a-1e-6
CELLS={
"thermal.house_thermal_mass":(T("thermal",{"house_thermal_mass":5},{"house_thermal_mass":40}),drop,dn),
"thermal.house_heat_loss_coefficient":(T("thermal",{"house_heat_loss_coefficient":.1},{"house_heat_loss_coefficient":.3}),E,up),
"thermal.slab_thermal_mass":(T("thermal",{"slab_thermal_mass":1},{"slab_thermal_mass":20}),lambda d:sum(c["usable_capacity_kwh"] for c in d["battery"]["components"] if c["name"]=="slab"),up),
"thermal.slab_heat_transfer":(T("thermal",{"slab_heat_transfer":.2},{"slab_heat_transfer":3}),lambda d:mean(H(d,"room")),lambda a,b:abs(a-b)>1e-3),
"thermal.heat_pump_cop_nominal":(T("thermal",{"heat_pump_cop_nominal":2.5},{"heat_pump_cop_nominal":5}),E,dn),
"thermal.heat_pump_max_power":(T("thermal",{"heat_pump_max_power":2},{"heat_pump_max_power":8}),lambda d:max(H(d,"space_power")),up),
"thermal.heat_pump_min_power":(T("thermal",{"heat_pump_min_power":.2},{"heat_pump_min_power":2.5}),lambda d:d["pump_max_power"]["planned_min_kw"],up),
"thermal.optimization_interval":(T("thermal",{"optimization_interval":20},{"optimization_interval":90}),lambda d:(d["next_optimization"]-d["last_optimization"]).total_seconds()/60,up),
"thermal.price_weight":(T("thermal",{"price_weight":.1},{"price_weight":8}),paid,dn),
"thermal.comfort_weight":(T("thermal",{"comfort_weight":.5},{"comfort_weight":20}),dev,dn),
"thermal.buffer_tank_volume":(T("thermal",{"buffer_tank_volume":35},{"buffer_tank_volume":800}),lambda d:d["buffer_cooling_rate"],dn),
"building_extras.heat_pump_cop_nominal":(dict(path="describe",A={"building_extras":{"heat_pump_cop_nominal":2.5}},B={"building_extras":{"heat_pump_cop_nominal":5}}),E,dn),
"building_extras.heat_pump_max_power":(dict(path="describe",A={"building_extras":{"heat_pump_max_power":2}},B={"building_extras":{"heat_pump_max_power":8}}),lambda d:max(H(d,"space_power")),up),
"building_extras.heat_pump_min_power":(dict(path="describe",A={"building_extras":{"heat_pump_min_power":.2}},B={"building_extras":{"heat_pump_min_power":2.5}}),lambda d:d["pump_max_power"]["planned_min_kw"],up),
"building_describe.building_structure":(dict(path="describe",A={"building_describe":{"building_structure":"timber_crawlspace"}},B={"building_describe":{"building_structure":"masonry"}}),drop,dn),
"building_describe.building_era":(dict(path="describe",A={"building_describe":{"building_era":"low_energy"}},B={"building_describe":{"building_era":"pre_1960"}}),E,up),
"building_describe.building_foundation":(dict(path="describe",A={"building_describe":{"building_foundation":"none"}},B={"building_describe":{"building_foundation":"crawlspace"}}),E,up),
"building_describe.heated_area_m2":(dict(path="describe",A={"building_describe":{"heated_area_m2":80}},B={"building_describe":{"heated_area_m2":160}}),E,up),
"building_describe.lower_floor_emitter":(dict(path="describe",A={"building_describe":{"lower_floor_emitter":"radiators"}},B={"building_describe":{"lower_floor_emitter":"floor"}}),lambda d:sum(c["usable_capacity_kwh"] for c in d["battery"]["components"] if c["name"]=="slab"),up),
"building_describe.upper_floor_emitter":(dict(path="describe",A={"building_describe":{"upper_floor_emitter":"radiators"}},B={"building_describe":{"upper_floor_emitter":"floor"}}),E,lambda a,b:abs(a-b)<.2),
"zones.two_zone":(dict(A={"zones":{"two_zone":False}},B={"zones":{"two_zone":True}}),lambda d:float(d["two_zone_enabled"]),up),
"zones.upper_floor_thermal_mass":(dict(A=TZ(upper_floor_thermal_mass=1),B=TZ(upper_floor_thermal_mass=15)),lambda d:H(d,"upper")[0]-H(d,"upper")[7],dn),
"zones.lower_floor_thermal_mass":(dict(A=TZ(lower_floor_thermal_mass=1),B=TZ(lower_floor_thermal_mass=40)),lambda d:max(H(d,"lower"))-min(H(d,"lower")),dn),
"zones.upper_floor_heat_loss":(dict(A=TZ(upper_floor_heat_loss=.03),B=TZ(upper_floor_heat_loss=.2)),E,up),
"zones.lower_floor_heat_loss":(dict(A=TZ(lower_floor_heat_loss=.03),B=TZ(lower_floor_heat_loss=.2)),E,up),
"zones.inter_zone_heat_transfer":(dict(A=TZ(inter_zone_heat_transfer=.02),B=TZ(inter_zone_heat_transfer=3)),lambda d:mean([abs(a-b) for a,b in zip(H(d,"upper"),H(d,"lower"))]),dn),
"zones.radiator_power_fraction":(dict(A=TZ(radiator_power_fraction=.1),B=TZ(radiator_power_fraction=.9)),lambda d:mean([a-b for a,b in zip(H(d,"upper"),H(d,"lower"))]),up),
"zones.upper_floor_area_ratio":(dict(A=mg(TZ(upper_floor_area_ratio=.2),SUN),B=mg(TZ(upper_floor_area_ratio=.8),SUN),prep=sun),lambda d:mean(H(d,"room")),lambda a,b:abs(a-b)>1e-6),
"zones.window_area":(dict(A=mg({"zones":{"window_area":2}},SUN),B=mg({"zones":{"window_area":30}},SUN),prep=sun),lambda d:d["solar_heat_gain"],up),
"zones.solar_orientation_factor":(dict(A=mg({"zones":{"solar_orientation_factor":.2}},SUN),B=mg({"zones":{"solar_orientation_factor":1.}},SUN),prep=sun),lambda d:d["solar_heat_gain"],up),
"zones.solar_heat_gain_coefficient":(dict(A=mg({"zones":{"solar_heat_gain_coefficient":.2}},SUN),B=mg({"zones":{"solar_heat_gain_coefficient":1.}},SUN),prep=sun),lambda d:d["solar_heat_gain"],up),
"weather_sensitivity.wind_sensitivity_factor":(T("weather_sensitivity",{"wind_sensitivity_factor":0},{"wind_sensitivity_factor":.2},house=dict(wind=12)),E,up),
"weather_sensitivity.rain_heat_loss_multiplier":(T("weather_sensitivity",{"rain_heat_loss_multiplier":1},{"rain_heat_loss_multiplier":1.5},house=dict(rain=3,cond="rainy")),E,up),
"temperature.comfort_temp_day":(T("temperature",{"comfort_temp_day":20},{"comfort_temp_day":22.5}),lambda d:mean(sel(d,"room",day)),up),
"temperature.comfort_temp_night":(T("temperature",{"comfort_temp_night":19},{"comfort_temp_night":21},),lambda d:mean(sel(d,"room",late)),up),
"temperature.min_temperature":(dict(A={"temperature":{"min_temperature":17},"thermal":{"price_weight":10,"comfort_weight":.1}},B={"temperature":{"min_temperature":20},"thermal":{"price_weight":10,"comfort_weight":.1}},house=COLD),lambda d:min(sel(d,"room",lambda h:7<=h<21)),up),
"temperature.night_min_offset":(dict(A={"temperature":{"night_min_offset":0,"comfort_temp_night":19},"thermal":{"price_weight":10,"comfort_weight":.1}},B={"temperature":{"night_min_offset":3,"comfort_temp_night":19},"thermal":{"price_weight":10,"comfort_weight":.1}},house=dict(indoor=20.0,outdoor=2.0,fc_out=2.0)),lambda d:min(H(d,"room")[88:]),dn),
"temperature.max_temperature":(dict(A={"temperature":{"max_temperature":21.5},"thermal":{"price_weight":10,"comfort_weight":.1,"heat_pump_max_power":15}},B={"temperature":{"max_temperature":26},"thermal":{"price_weight":10,"comfort_weight":.1,"heat_pump_max_power":15}},house=dict(COLD,indoor=21.4)),lambda d:max(H(d,"room")),up),
"temperature.day_start_hour":(T("temperature",{"day_start_hour":5},{"day_start_hour":10}),lambda d:at(d,"room",6),dn),
"temperature.day_end_hour":(T("temperature",{"day_end_hour":18},{"day_end_hour":23}),lambda d:at(d,"room",21),up),
"dhw.dhw_enabled":(dict(A={"dhw":{"dhw_enabled":False}},B=W),dhwE,up),
"dhw.dhw_tank_volume":(dict(A=dh(dhw_tank_volume=80),B=dh(dhw_tank_volume=500)),lambda d:max(b-a for a,b in zip(H(d,"dhw_temp"),H(d,"dhw_temp")[1:])),dn),
"dhw.dhw_setpoint":(dict(A=dh(dhw_setpoint=50,dhw_legionella_enabled=False),B=dh(dhw_setpoint=62,dhw_legionella_enabled=False),need=lambda a,b:a<=50.6 and b<=62.6),lambda d:max(H(d,"dhw_temp")),up),
"dhw.dhw_min_temperature":(dict(A=dh(dhw_min_temperature=38,dhw_legionella_enabled=False),B=dh(dhw_min_temperature=50,dhw_legionella_enabled=False)),lambda d:min(sel(d,"dhw_temp",lambda h:h in(6,7,17,18,19,20))),up),
"dhw.dhw_daily_consumption":(dict(A=dh(dhw_daily_consumption=60),B=dh(dhw_daily_consumption=350)),dhwE,up),
"dhw.dhw_cooling_rate":(dict(A=dh(dhw_cooling_rate=.1),B=dh(dhw_cooling_rate=2)),lambda d:H(d,"dhw_temp")[0]-H(d,"dhw_temp")[1],up),
"dhw.dhw_schedule_enabled":(dict(A=dh(dhw_schedule_enabled=True,dhw_legionella_enabled=False),B=dh(dhw_schedule_enabled=False,dhw_legionella_enabled=False)),lambda d:min(sel(d,"dhw_temp",lambda h:9<=h<17)),up),
"dhw.dhw_windows":(dict(A=dh(dhw_windows="06:00-08:30",dhw_legionella_enabled=False),B=dh(dhw_windows="12:00-14:00",dhw_legionella_enabled=False)),lambda d:mean(sel(d,"dhw_temp",lambda h:12<=h<14)),up),
"dhw.dhw_idle_min_temperature":(dict(A=dh(dhw_idle_min_temperature=15,dhw_windows="20:00-21:00",dhw_legionella_enabled=False,dhw_cooling_rate=3,dhw_daily_consumption=400),B=dh(dhw_idle_min_temperature=42,dhw_windows="20:00-21:00",dhw_legionella_enabled=False,dhw_cooling_rate=3,dhw_daily_consumption=400)),lambda d:min(sel(d,"dhw_temp",lambda h:2<=h<19)),up),
"dhw.dhw_legionella_enabled":(dict(A=dh(dhw_legionella_enabled=False),B=dh(dhw_legionella_enabled=True)),lambda d:float(d["dhw_legionella_cycle_active"]),up),
"dhw.dhw_legionella_temperature":(dict(A=dh(dhw_legionella_temperature=56,dhw_legionella_interval_days=1),B=dh(dhw_legionella_temperature=68,dhw_legionella_interval_days=1),at=12),lambda d:max(H(d,"dhw_temp")),up),
"dhw.dhw_legionella_interval_days":(dict(A=dh(dhw_legionella_interval_days=2),B=dh(dhw_legionella_interval_days=9),at=30),lambda d:max(H(d,"dhw_temp")),dn),
}
def one(a):
    n,stub=a
    if stub:
        from heatpump_optimizer import thermal_model as TM,optimizer as OP
        f=TM.ThermalParameters.from_config.__func__; TM.ThermalParameters.from_config=classmethod(lambda cls,cfg,*x,**k:f(cls,{"dhw_enabled":True},*x,**k))
        g=OP.OptimizationConfig.from_mapping.__func__; OP.OptimizationConfig.from_mapping=classmethod(lambda cls,cfg,*x,**k:g(cls,{},*x,**k))
    sp,m,ok=CELLS[n]; v=[]
    try:
        for arm in "AB":
            fresh_disk(); h=House(**sp.get("house",{})); (sp.get("prep") or (lambda h:0))(h)
            e=setup(h,sp.get("path","thermal"),**sp[arm]); k=coord(h,e); d=cycle(h,k); t=sp.get("at",0)
            if t: d=cycle(h,k,THU+timedelta(hours=t))
            v.append(m(d))
        h.tick(THU+timedelta(hours=t,minutes=5)); v.append(m(cycle(h,coord(h,e))))
        need=sp.get("need",lambda a,b:True)
        return n,v,bool(ok(v[0],v[1]) and need(v[0],v[1])),bool(ok(v[0],v[2])),""
    except Exception as x: return n,v,False,False,repr(x)[:260]
if __name__=="__main__":
    stub="--stub" in sys.argv; names=[a for a in sys.argv[1:] if not a.startswith("--")] or list(CELLS)
    with Pool(3) as p: R=p.map(one,[(n,stub) for n in names],chunksize=1)
    for n,v,l,r,err in R: print("CELL",n,[round(x,4) for x in v],"live",l,"restart",r,err)
    print("RESULT cells=%d count"%len(R)); print("RESULT cells_failing=%d count"%sum(not(l and r) for _,_,l,r,_ in R)); footer()
