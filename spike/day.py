"""Spike: one house followed for a day through the coordinator, in a plant that is not the model. Feasibility and cost only: no verdict on the product."""
import sys,json,asyncio,subprocess,time,concurrent.futures as cf
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent)); import house as H,gen
import numpy as np
from heatpump_optimizer import thermal_model as TM,valve_store
C,M,cm=H.C,H.M,H.cm; SHA="853350e6f2b362047bb14d9a3379c612daa2a6e6"
code=subprocess.run(["git","show",f"{SHA}:proto/loop.py"],capture_output=True,text=True,check=True).stdout; a=code.index("class Plant:"); ns=dict(np=np,TM=TM,valve_store=valve_store); exec(code[a:code.index("def measured(")],ns)
READS={"indoor_temp_entity":lambda s:np.mean(s.T) if not s.two else s.T[0],"lower_floor_temp_entity":lambda s:s.T[-1],"buffer_tank_temp_entity":lambda s:np.mean(s.S[0]),"dhw_temp_entity":lambda s:s.S[0][0] if s.combi else s.dhw,"wood_tank_top_entity":lambda s:s.S[-1][0],"wood_tank_bottom_entity":lambda s:s.S[-1][1]}
def follow(job):
    i,row,cfg,every=job; cfg={**cfg,C.CONF_INDOOR_TEMP_ENTITY:"sensor.matrix_indoor_temp",C.CONF_HEAT_PUMP_SWITCH_ENTITY:"switch.matrix_pump"}; t0=time.process_time(); real=cm._run_in_process; got=[]
    cm._run_in_process=lambda fn,args,cancelled=None:(lambda r:(got.append((fn.__name__,r)),r)[1])(fn(*args))
    try:
        hass,coord=H.make(cfg,"winter_cold","winter_typical"); p=TM.ThermalParameters.from_config(cfg); s=ns["Plant"](cfg,p,p.topology_layout=="two_tank_4way",False,1,45.0); wx=H.weather("winter_cold",H.datetime(2026,1,15)); ot,so=np.asarray(wx[0],float),np.asarray(wx[3],float)
        bill=starts=under=0.0; was=False; odd=[]; n=0
        async def go():
            nonlocal bill,starts,under,was,n
            for q in range(96):
                now=H.NOW+H.timedelta(minutes=15*q); step=24+q
                if q%(every//15)==0:
                    H.dt_util.freeze(now)
                    for k,f in READS.items():
                        if cfg.get(k): hass.states.set(cfg[k],H.FakeState(f"{float(f(s)):.2f}",unit="°C"))
                    hass.states.set(cfg[C.CONF_OUTDOOR_TEMP_ENTITY] if cfg.get(C.CONF_OUTDOOR_TEMP_ENTITY) else "sensor.none",H.FakeState(f"{ot[step%len(ot)]:.1f}",unit="°C"))
                    m=len(hass.services.calls); got.clear(); await coord._async_update_data(); n+=1
                    res=[r for k,r in got if k=="optimize_in_process"]; r=res[-1][0] if isinstance(res[-1],tuple) else res[-1]; r=getattr(r,"result",r)
                    sp=np.asarray(r.power_schedule,float); hw=np.asarray(r.dhw_power_schedule if len(r.dhw_power_schedule or ()) else np.zeros(len(sp)),float); go.k=0
                    sw=[b for a,b,c in hass.services.calls[m:] if a=="switch" and (c or {}).get("entity_id")=="switch.matrix_pump"]; want=sp[0]+hw[0]>0.05
                    if sw: hass.states.set("switch.matrix_pump",H.FakeState("on" if sw[-1]=="turn_on" else "off"))
                    st=hass.states.get("switch.matrix_pump").state=="on"
                    if st!=want: odd.append((q,want,st))
                k=go.k; go.k+=1; e,d=sp[k],hw[k]
                for mn in range(15):
                    on=e+d>0.05; starts+=on and not was; was=on; h=((step/4)%24)+mn/60; s.step(True,e+(d if s.combi else 0),0 if s.combi else d,float(ot[step%len(ot)]),float(so[step%len(so)]),h,p.mixing_valve_target or 21.5,1/60)
                bill+=(e+d)/4; under+=max(0,float(cfg.get("min_temp",19))-min(s.T))/4
        asyncio.run(go())
        return dict(i=i,plant=[row[k] for k in ("layout","mixing_valve_mode","two_zone_mode","hot_water","buffer")],every=every,cycles=n,cpu=round(time.process_time()-t0,1),kwh=round(bill,2),starts=int(starts),under=round(under,2),room=round(min(s.T),1),dhw=round(s.dhw,1),switch_unlike_plan=len(odd),first=odd[:2])
    except Exception as e: return dict(i=i,every=every,error=f"{type(e).__name__}: {e}"[:220])
    finally: cm._run_in_process=real; H.dt_util.freeze(None)
if __name__=="__main__":
    rows=json.load(open(sys.argv[1]))["every accepted plant whole"]; _,_,spec=M.load_population(); pick=[int(x) for x in sys.argv[2].split(",")]
    with cf.ProcessPoolExecutor(4) as ex:
        for o in ex.map(follow,[(i,rows[i],gen.config(rows[i],spec),e) for i in pick for e in (30,120)]): print(json.dumps(o,default=str),flush=True)
