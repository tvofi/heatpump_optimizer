"""layered.py TREE [plants] [setups] [days]: closed loop. Truth: a two-zone (or whole-charged, or mixed) combi store with a
coil through both zones; planners: today's one node and the same store entered as two tanks. One JSON line per run.
D12_ROWS: combi.json of d12_no_worse at 91d79c7303, absolute. EVERY: quarters between two plans (24).
layered.py TREE x all 1 x "PLANT/SETUP/ARM ..." runs a list. TREE is main: the split is entered as two tanks through from_config."""
import os, sys, json, time, dataclasses, warnings
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
warnings.simplefilter("ignore")
os.chdir(sys.argv[1]); sys.path[:0]=["tests","tests/hastub","custom_components"]
from datetime import datetime, timedelta
from multiprocessing import Pool
import numpy as np
from profiles import prices as price_day, solve_inputs, weather
from heatpump_optimizer import optimizer as O, thermal_model as TM
START=datetime(2026,1,15); INLET=10.; CW=1.163e-3
TYPES={"internal_coil":(.85,30.),"tank_in_tank":(.95,150.),"external_station":(.75,0.)}
BASE={"target_temperature":21.,"min_temperature":20.,"max_temperature":23.,"heat_pump_max_power":3.5,"heat_pump_min_power":1.,
 "dhw_setpoint":45.,"dhw_min_temperature":40.,"dhw_daily_consumption":160.,"dhw_windows":"06:00-08:30, 17:00-22:00",
 "buffer_tank_volume":572.,"window_area":18.,"topology_layout":"single_tank_valve","mixing_valve_mode":"smart_write","dhw_enabled":True,
 "dhw_combi_tank_enabled":True,"dhw_combi_tank_type":"internal_coil","dhw_legionella_enabled":False}
SETUPS={"twozone":{"two_zone_mode":"on"},"wood":{"wood_furnace_enabled":True,"wood_tank_top_entity":"sensor.w"},"solar":{"_solar":3.},"wood4":{"wood_furnace_enabled":True,"wood_tank_top_entity":"sensor.w","topology_layout":"two_tank_4way"},"direct":{"two_zone_mode":"on","topology_layout":"valve_upper_direct_slab","_climate":"winter_cold"},"direct_mild":{"two_zone_mode":"on","topology_layout":"valve_upper_direct_slab"},
 "field":{"heat_pump_min_power":3.0}, "field_nowin":{"heat_pump_min_power":3.0,"dhw_schedule_enabled":False}, "mod":{}, "nested":{"dhw_combi_tank_type":"tank_in_tank"}, "station":{"dhw_combi_tank_type":"external_station"},
 "small":{"buffer_tank_volume":300.}, "large":{"buffer_tank_volume":900.}, "novalve":{"mixing_valve_mode":"none","topology_layout":"no_valve"},
 "manual":{"mixing_valve_mode":"manual"}, "cold":{"_climate":"winter_cold"}, "april":{"_climate":"shoulder"}, "summer":{"_climate":"summer_warm"}, "outlet55":{"heat_pump_max_outlet_temp":55.}}
INSTALLS=[r for r in json.load(open(os.environ["D12_ROWS"])) if r[0]=="install"]
def cfg_for(setup):
    if setup.startswith("d12-"):
        w=INSTALLS[int(setup[4:])][2]; c=dict(w["config"]); eps,pot=TYPES.get(c.get("dhw_combi_tank_type"),(c.get("combi_dhw_effectiveness",.85),c.get("combi_potable_volume_l",30.)))
        c["combi_dhw_effectiveness"]=eps; c["combi_potable_volume_l"]=pot; return c,w["climate"],eps,pot
    c=dict(BASE); c.update(SETUPS[setup]); c.pop("_solar",None); climate=c.pop("_climate","winter_mild"); eps,pot=TYPES[c["dhw_combi_tank_type"]]
    c["combi_dhw_effectiveness"]=eps; c["combi_potable_volume_l"]=pot
    return c,climate,eps,pot
def split(c,f,eps,pot,low=None):
    """The candidate: two ordinary tanks, one volume between them, one shell's cooling rate."""
    V=c["buffer_tank_volume"]+pot; up=lambda t: INLET+(t-INLET)/eps; use=1.
    if low is not None:  # the coil in series: preheated in the lower zone at `low`, finished in the upper one
        eu,pre=1-(1-eps)**f,INLET+(1-(1-eps)**(1-f))*max(0.,low-INLET); up=lambda t: pre+max(0.,t-pre)/eu; use=max(0.,c["dhw_setpoint"]-pre)/(c["dhw_setpoint"]-INLET)
    d={k:v for k,v in c.items() if "combi" not in k}
    d.update(buffer_tank_volume=(1-f)*V,dhw_tank_volume=f*V,dhw_setpoint=up(c["dhw_setpoint"]),dhw_min_temperature=up(c["dhw_min_temperature"]),
             dhw_daily_consumption=use*c["dhw_daily_consumption"]*(c["dhw_setpoint"]-INLET)/(up(c["dhw_setpoint"])-INLET))
    p=TM.ThermalParameters.from_config(d); r=TM.default_buffer_cooling_rate(V)
    return dataclasses.replace(p,dhw_cooling_rate=r,buffer_cooling_rate=r),d
def run(job):
    plant,setup,arm,days=job; share=float(arm.split("@")[1]) if "@" in arm else .5; name,arm=arm,arm.split("@")[0]; c,climate,eps,pot=cfg_for(setup); ftrue={"lay35":.35,"lay50":.5,"lay65":.65}.get(plant,.5)
    tp,_=split(c,ftrue,eps,pot); truth=TM.ThermalModel(tp)
    if arm.startswith("today"): p,d=TM.ThermalParameters.from_config(c),c
    elif arm.startswith("stat"): p,d=split(c,.5,eps,pot,20.)
    elif arm=="own": p,d=split({**c,"buffer_tank_volume":505.,"combi":0},380/505.,eps,0.)
    else: p,d=split(c,.5,eps,pot)
    oc=dataclasses.replace(O.OptimizationConfig.from_mapping(d),horizon_hours=24,time_step_minutes=15)
    n=96; w=[np.tile(np.asarray(x,float)[:n],days+2) for x in weather(climate,START)][:4]; px=np.tile(np.asarray(price_day(INSTALLS[int(setup[4:])][2]["price"] if setup.startswith("d12-") else "winter_moderate",START),float)[:n],days+2)
    st=TM.ThermalState(room_temperature=21.,slab_temperature=23.,outdoor_temperature=float(w[0][0]),dhw_temperature=50.,dhw_hours_since_legionella=20.,
        upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=27.,wood_tank_temperature=45. if tp.wood_tank_configured else None)
    eu=1-(1-eps)**ftrue; el=1-(1-eps)**(1-ftrue); cu,cl=tp.dhw_tank_thermal_mass,tp.buffer_tank_thermal_mass
    draws=truth.dhw_draw_rates(np.arange(n)/4%24); est=st.buffer_tank_temperature; every=int(os.environ.get("EVERY","24")); sun=SETUPS.get(setup,{}).get("_solar",0.)
    kwh=cost=miss=cold=need=room_low=cpu=0.; tr=[]; starts=0; on=False
    for k in range(days*n):
        if k%every==0:
            seen_top,seen_low=st.dhw_temperature,st.buffer_tank_temperature
            lv={"today1":(seen_top,seen_top),"todaymean":((seen_top+seen_low)/2,)*2,"split1":(seen_top,est),"split2":(seen_top,seen_low),"own":(seen_top,seen_low),"stat1":(seen_top,est),"statsame":(seen_top,seen_top),"lawsame":(seen_top,seen_top),"law1":(seen_top,est),"law2":(seen_top,seen_low)}[arm]
            if arm.startswith("law"): p,d=split(c,share,eps,pot,lv[1]); oc=dataclasses.replace(O.OptimizationConfig.from_mapping(d),horizon_hours=24,time_step_minutes=15)
            s0=dataclasses.replace(st,dhw_temperature=lv[0],buffer_tank_temperature=lv[1]); t=time.process_time()
            r=O.HeatPumpOptimizer(TM.ThermalModel(p),oc).optimize(inputs=solve_inputs(initial_state=s0,prices=px[k:k+n],outdoor_temps=w[0][k:k+n],wind_speeds=w[1][k:k+n],
                precipitation=w[2][k:k+n],solar_radiation=w[3][k:k+n],start_time=START+timedelta(minutes=15*k)))
            cpu+=time.process_time()-t; sp=np.asarray(r.power_schedule,float); hw=np.asarray(r.dhw_power_schedule,float) if len(r.dhw_power_schedule or ()) else np.zeros(n)
            vt=r.valve_target_schedule; bt=r.buffer_temp_trajectory
        i=k%every; q=float(draws[k%n]); Tu,Tl=st.dhw_temperature,st.buffer_tank_temperature
        pre=INLET+el*max(0,Tl-INLET); tap=max(pre+eu*(Tu-pre),INLET); serve=q*TM.dhw_draw_scale(tap,INLET)
        low=serve*min(1.,max(0.,(pre-INLET)/max(tap-INLET,1e-6))); need+=q*.25; miss+=(q-serve)*.25; cold+=q*.25*(tap<c["dhw_min_temperature"]-1.)
        lev=sp[i]+hw[i]; qh=TM.dhw_charge_kw(truth,Tu,hw[i],w[0][k],None,lev) if hw[i]>0 else 0.
        stop={'60':60.,'plan':min(60.,p.dhw_setpoint),'tap':min(60.,c['dhw_setpoint'])}[os.environ.get('STOP','60')]
        room_up=max(0.,stop-Tu)*cu/.25+(max(0.,stop-Tl)*cl/.25 if plant in("whole","mixed") else 0.)   # the pump's own stop at 60 C
        ran=1. if qh<=room_up else room_up/qh; qh*=ran; lev=sp[i]+hw[i]*ran
        ex=.2e-3*max(0,Tu-Tl)
        if os.environ.get('TRACE') and (q-serve)*.25>.004: print(name,setup,plant,'h%.2f'%(k/4%24),'day',k//n,'top %.1f plan %.1f low %.1f tap %.1f miss %.3f need %.2f'%(Tu,float(r.dhw_temp_trajectory[i]),Tl,tap,(q-serve)*.25,q*.25),'setp %.1f min %.1f'%(p.dhw_setpoint,p.dhw_min_temp),'hw_asked_kw %.2f took %.2f'%(float(hw[:i+1].sum()),ran),file=sys.stderr,flush=True)
        toup,tolow=qh,0.
        if plant=="whole" and qh>0:   # no diverter port: the charge draws from the bottom, the cold water is lifted first
            tolow=min(qh,max(0.,Tu-Tl)*cl/.25); toup=qh-tolow
        st2=truth.simulate_step(st,sp[i],w[0][k],w[1][k],w[2][k],w[3][k],.25,0.,None if vt is None or not len(vt) else float(vt[i]),None,None,buffer_exo_kw=ex-low+tolow+(sun if 40<=k%n<56 else 0.),level_kw=lev)
        nu=Tu+(toup-(serve-low)-ex-tp.dhw_tank_heat_loss_coefficient*(Tu-20.))*.25/cu; nl=st2.buffer_tank_temperature
        if nl>nu or plant=="mixed": nu=nl=(nu*cu+nl*cl)/(cu+cl)   # warm water never stays under cold
        st=dataclasses.replace(st2,dhw_temperature=nu,buffer_tank_temperature=nl); est=float(bt[i+1]) if bt is not None and len(bt) else nl
        kwh+=lev*.25; cost+=lev*.25*px[k]; room_low+=max(0.,20.-st.room_temperature)*.25; now=lev>.05; starts+=now and not on; on=now; tr.append((round(nu,1),round(nl,1),round(st.room_temperature,2)))
    held=cu*st.dhw_temperature+cl*st.buffer_tank_temperature+tp.slab_thermal_mass*st.slab_temperature+tp.room_thermal_mass*st.room_temperature
    a=np.array(tr); return dict(plant=plant,setup=setup,arm=name,every=every,layout=str(tp.topology_layout),wood=bool(tp.two_tank_modelled),kwh=round(kwh,1),cost=round(cost,2),held=round(held,2),net=round(cost-held*float(np.mean(px))/3.,2),miss=round(miss,2),cold=round(cold,2),need=round(need,1),
        room_low=round(room_low,2),room=round(float(a[:,2].mean()),2),top=[round(float(x),1) for x in np.percentile(a[:,0],(0,50,100))],low=[round(float(x),1) for x in np.percentile(a[:,1],(0,50,100))],starts=int(starts),cpu=round(cpu/(days*n/every),2),status=str(r.status)[:40])
if __name__=="__main__":
    plants=sys.argv[2].split(","); setups=sys.argv[3].split(",") if sys.argv[3]!="all" else list(SETUPS); days=int(sys.argv[4])
    arms=(sys.argv[5] if len(sys.argv)>5 else "today1,todaymean,split1,split2").split(",")
    with Pool(4) as pool:
        jobs=[tuple(j.split("/"))+(days,) for j in sys.argv[6].split()] if len(sys.argv)>6 else [(a,b,x,days) for a in plants for b in setups for x in arms]
        for r in pool.imap_unordered(run,jobs,chunksize=1): print(json.dumps(r),flush=True)
