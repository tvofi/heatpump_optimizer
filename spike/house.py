"""Spike: one house of the matrix through the real coordinator, one cycle. Prints seconds, what was solved, what was written."""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
import sys,asyncio,time,json,warnings,logging,traceback,concurrent.futures as cf
from datetime import datetime,timedelta,timezone
from pathlib import Path
ROOT=Path.cwd(); sys.path[:0]=[str(ROOT/"tests"),str(ROOT/"tests/hastub"),str(ROOT/"custom_components")]
warnings.simplefilter("ignore"); logging.disable(logging.CRITICAL)
import numpy as np
import generality_matrix as M
from harness import FakeEntry,FakeHass,FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as cm,const as C
from heatpump_optimizer.thermal_model import ThermalParameters
from profiles import prices,weather
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
def value(key):
    k=key.lower()
    for word,val in (("indoor_humidity","40"),("humidity","85"),("lower_floor","21"),("indoor","21"),("outdoor","-3"),("supply","38"),("return","32"),("buffer","42"),("dhw_temp","50"),("wood_tank_top","60"),("wood_tank_bottom","40"),("mode_entity","Heating+DHW"),("temp","35"),("power","0.0"),("energy","1000"),("flow","12"),("freq","0"),("price","1.0"),("fault","off"),("switch","on"),("presence","home"),("calendar","off")):
        if word in k: return val
    return "off"
def unit(key):
    k=key.lower()
    return {"temp":"°C","power":"kW","energy":"kWh","flow":"L/min","freq":"Hz","humidity":"%"}.get(next((w for w in ("temp","power","energy","flow","freq","humidity") if w in k),""),None)
def make(cfg,climate="winter_cold",price="winter_typical"):
    dt_util.freeze(NOW); hass=FakeHass()
    ot,wi,ra,so=(np.asarray(x,float) for x in weather(climate,datetime(2026,1,15))); px=np.asarray(prices(price,datetime(2026,1,15)),float)
    for key,ent in cfg.items():
        if key.endswith(("_entity","_entities","_sensor")) or (isinstance(ent,str) and "." in ent and ent.split(".")[0] in ("sensor","switch","number","person","calendar")):
            for e in ([ent] if isinstance(ent,str) else ent or []):
                hass.states.set(e,FakeState(value(key) if "outdoor" not in key else f"{ot[24]:.1f}",unit=unit(key) or None))
    coord=cm.HeatPumpOptimizerCoordinator(hass,FakeEntry(data=cfg))
    h=NOW-timedelta(hours=6)
    coord._prices=[{"total":float(px[(i*4)%len(px)]),"level":"NORMAL","starts_at":(h+timedelta(hours=i)).isoformat()} for i in range(48)]
    coord._weather_forecast=[{"datetime":(h+timedelta(hours=i)).isoformat(),"temperature":float(ot[(i*4)%len(ot)]),"wind_speed":3.0,"precipitation":0.0,"humidity":85.0} for i in range(56)]
    async def nf(*a,**k): return None
    coord._fetch_tibber_prices=coord._fetch_weather_forecast=coord._fetch_solar_forecast=nf
    return hass,coord

from heatpump_optimizer import away
def special(cfg,day):
    return {**cfg,**{"ordinary":{},"pump held off":{},"away":{C.CONF_AWAY_ENABLED:True,C.CONF_AWAY_TEMPERATURE:17.0},"quiet hours":{C.CONF_QUIET_OFF_WINDOWS:"22:00-06:00"},
        "power tariff":{C.CONF_PEAK_TARIFF_ENABLED:True,C.CONF_PEAK_TARIFF_PRICE:60.0},"own solar":{C.CONF_PV_ENABLED:True,C.CONF_PV_PEAK_KW:5.0,C.CONF_PV_EXPORT_PRICE:0.3}}[day]}
def one(job):
    i,row,cfg=job; out={"i":i,"day":row["day"],"hw":row["hot_water"],"buf":row["buffer"],"layout":row["layout"]}; seen=[]; real=cm._run_in_process
    def inline(fn,args,cancelled=None):
        t=time.process_time(); r=fn(*args); seen.append((getattr(fn,"__name__","?"),time.process_time()-t,args,r)); return r
    cm._run_in_process=inline
    try:
        cfg=special(cfg,row["day"]); hass,coord=make(cfg,row["climate"],row["price_shape"]); marks=[]
        async def go():
            await asyncio.gather(*getattr(hass,"_tasks",[])); d=None
            for k in range(3):
                dt_util.freeze(NOW+timedelta(minutes=30*k)); n=len(seen); m=len(hass.services.calls); t=time.process_time()
                d=await coord._async_update_data()
                for _ in range(5): await asyncio.sleep(0)
                marks.append((round(time.process_time()-t,2),len(seen)-n,sorted({(a+"."+b,str((c or {}).get("entity_id"))) for a,b,c in hass.services.calls[m:]})))
            return d
        d=asyncio.run(go()); out["cycles"]=marks; out["status"]=d.get("optimization_status"); 
        solves=[s for s in seen if s[0]=="optimize_in_process"]; out["solve_s"]=[round(s[1],2) for s in solves]
        if solves:
            r=solves[-1][3]; r=getattr(r,"result",r); r=r[0] if isinstance(r,tuple) else r
            p=getattr(r,"power_schedule",None); out["kwh"]=None if p is None else round(float(np.nansum(p))/4,4); q=getattr(r,"dhw_power_schedule",None); out["dhw_kwh"]=None if q is None else round(float(np.nansum(q))/4,4); out["finite"]=None if p is None else bool(np.all(np.isfinite(p)))
            opt=solves[0][2][0]; par=next((getattr(getattr(opt,n),"params") for n in ("model","thermal_model","_model") if hasattr(opt,n)),None); want=ThermalParameters.from_config(cfg)
            out["unread"]=[f for f in want.__dataclass_fields__ if not f.startswith("_") and repr(getattr(par,f))!=repr(getattr(want,f))]
        if i==0: out["keys"]=sorted(k for k in d if "schedule" in k or "series" in k or "plan" in k or "status" in k)[:60]
    except Exception as e: out["error"]=f"{type(e).__name__}: {e}"[:200]; out["tb"]=traceback.format_exc()[-400:]
    finally: cm._run_in_process=real; dt_util.freeze(None)
    return out
if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).parent)); import gen
    rows=json.load(open(sys.argv[1]))["every accepted plant whole"]; _,_,spec=M.load_population()
    jobs=[(i,r,gen.config(r,spec)) for i,r in enumerate(rows)]; every=int(sys.argv[3]); t=time.time()
    with cf.ProcessPoolExecutor(4) as ex, open(sys.argv[2],"w") as f:
        for o in ex.map(one,jobs[::every]): f.write(json.dumps(o,default=str)+"\n"); f.flush()
    print("houses",len(jobs[::every]),"wall",round(time.time()-t,1))
