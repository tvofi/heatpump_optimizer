#!/usr/bin/env python3
"""D1-s3 external_payloads (D1.M6): hostile outside replies through the REAL update cycle.

Metric, per payload over 3 consecutive cycles: escapes (cycle raised something other than
UpdateFailed), warn = WARNING+ records of the integration beyond the healthy arm's, nonfinite =
NaN/inf numbers in the published dict, usable = healthy sibling rows still read when ONE row is bad.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/external_payloads.py --source {tibber,weather,entity,pv,ecl110,openmeteo,states}
Perturbation: --only healthy (the well-formed reply) must give escapes=0 warn=0 nonfinite=0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux cloud container, 4 cpu.
"""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k,"1")
import argparse, asyncio, copy, json, logging, math, sys, time, types
from datetime import datetime, timedelta, timezone
sys.path[:0]=["tests","custom_components","tests/hastub"]
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from homeassistant.helpers.update_coordinator import UpdateFailed
from heatpump_optimizer import const, coordinator as cm, open_meteo
ap=argparse.ArgumentParser(); ap.add_argument("--source",required=True); ap.add_argument("--only",default=""); ap.add_argument("--real-solve",action="store_true"); ap.add_argument("--part",default="0/1"); ap.add_argument("--v",action="store_true"); a=ap.parse_args()
class Cap(logging.Handler):
    def __init__(s): super().__init__(); s.r=[]
    def emit(s,r):
        if r.name.startswith(("custom_components","heatpump_optimizer")): s.r.append((r.levelno,f"{r.module}.{r.funcName}:{r.lineno}",r.getMessage()[:140]))
cap=Cap(); logging.getLogger().addHandler(cap); logging.getLogger().setLevel(logging.DEBUG)
T0=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
nan,inf=float("nan"),float("inf"); BIG=10**400
def deep(n):
    x=[]
    for _ in range(n): x=[x]
    return x
def bad_docs(good):
    """Whole-reply mutants."""
    return {"healthy":good,"none":None,"list":[],"str":"x","int":7,"empty":{},"deep":deep(5000)}
class Resp:
    def __init__(s,doc,status=200): s.doc,s.status=doc,status
    async def __aenter__(s): return s
    async def __aexit__(s,*x): return False
    async def json(s,**k):
        if isinstance(s.doc,Exception): raise s.doc
        return copy.deepcopy(s.doc) if not callable(s.doc) else s.doc()
    async def text(s): return "x"
class Session:
    def __init__(s,doc,status=200): s.doc,s.status=doc,status
    def post(s,*x,**k): return Resp(s.doc,s.status)
    get=post
def hours(n=48): return [T0.replace(hour=0)+timedelta(hours=h) for h in range(n)]
def tib_rows(): return [{"total":0.5+0.01*(h%24),"energy":0.4,"tax":0.1,"startsAt":t.isoformat(),"level":"NORMAL","currency":"SEK"} for h,t in enumerate(hours())]
def tib(rows): return {"data":{"viewer":{"homes":[{"currentSubscription":{"priceInfo":{"current":rows[0] if rows and isinstance(rows,list) else None,"today":rows[:24] if isinstance(rows,list) else rows,"tomorrow":rows[24:] if isinstance(rows,list) else rows}}}]}}}
def wx_rows(): return [{"datetime":t.isoformat(),"temperature":-4.0+(h%24)/8,"wind_speed":3.0,"precipitation":0.0,"humidity":80} for h,t in enumerate(hours(60))]
def row_mutants(rows,keys):
    out={}
    vals={"nan":nan,"inf":inf,"neg":-1e9,"huge":1e308,"bigint":BIG,"str":"abc","none":None,"list":[1],"dict":{"a":1},"bool":True}
    for k in keys:
        for n,v in vals.items():
            r=copy.deepcopy(rows); r[8][k]=v; out[f"one:{k}={n}"]=r
            r=copy.deepcopy(rows)
            for x in r: x[k]=v
            out[f"all:{k}={n}"]=r
        r=copy.deepcopy(rows); del r[8][k]; out[f"one:{k} missing"]=r
    for n,v in {"none":None,"str":"x","list":[],"int":3}.items():
        r=copy.deepcopy(rows); r[8]=v; out[f"one:row={n}"]=r
    out["reversed"]=rows[::-1]; out["dup"]=[x for x in rows for _ in (0,1)]; out["oversized"]=rows+[dict(rows[-1])]*40000
    return out
def nonfinite(x,p="",d=0):
    if isinstance(x,float): return [] if math.isfinite(x) else [p]
    if d>12: return []
    if isinstance(x,dict): return [q for k,v in x.items() for q in nonfinite(v,f"{p}.{k}",d+1)]
    if isinstance(x,(list,tuple)): return [q for i,v in enumerate(x) for q in nonfinite(v,f"{p}[{i}]",d+1)]
    return []
def cases():
    s=a.source
    if s=="tibber":
        c={k:(v,) for k,v in bad_docs(tib(tib_rows())).items()}
        c.update({k:(tib(v),) for k,v in row_mutants(tib_rows(),["total","startsAt","level"]).items()})
        c["homes none"]=({"data":{"viewer":{"homes":None}}},); c["homes [None]"]=({"data":{"viewer":{"homes":[None]}}},); c["errors"]=({"errors":"x","data":None},); c["rows none"]=(tib(None),)
        c["json error"]=(ValueError("bad json"),); c["http500"]=({},500)
        return c
    if s=="weather":
        c={k:(v,) for k,v in bad_docs({"weather.home":{"forecast":wx_rows()}}).items()}
        c.update({k:({"weather.home":{"forecast":v}},) for k,v in row_mutants(wx_rows(),["datetime","temperature","wind_speed","precipitation","humidity"]).items()})
        c["forecast none"]=({"weather.home":{"forecast":None}},); c["entity none"]=({"weather.home":None},)
        return c
    if s=="entity":
        good=[{"start":t.isoformat(),"end":(t+timedelta(hours=1)).isoformat(),"value":0.5+0.01*(h%24)} for h,t in enumerate(hours())]
        c={"healthy":({"raw_today":good[:24],"raw_tomorrow":good[24:],"unit_of_measurement":"SEK/kWh"},)}
        for k,v in row_mutants(good,["start","value"]).items(): c[k]=({"raw_today":v[:24],"raw_tomorrow":v[24:],"unit_of_measurement":"SEK/kWh"},)
        for n,v in {"none":None,"str":"x","dict":{},"deep":deep(3000)}.items(): c["raw="+n]=({"raw_today":v,"raw_tomorrow":v},)
        return c
    if s=="pv":
        good=[{"period_start":t.isoformat(),"pv_estimate":max(0.0,3-abs(12-t.hour)/2)} for t in hours()]
        c={"healthy":({"detailedForecast":good},)}
        for k,v in row_mutants(good,["period_start","pv_estimate"]).items(): c[k]=({"detailedForecast":v},)
        for n,v in {"none":None,"str":"x","dict":{},"deep":deep(3000)}.items(): c["det="+n]=({"detailedForecast":v},)
        return c
    if s=="states":
        return {"healthy":("40",),**{f"state={v[:12]}":(v,) for v in ("nan","inf","-inf","1e999","unknown","unavailable","","abc","1,5","９９","0x10","1_000","-1e9","9"*5000)}}
    if s=="ecl110":
        V=['{"displace": 3}','3','{"displace": NaN}','NaN','Infinity','{"displace": 1e999}','','null','[]','{"displace": null}','{"displace": "x"}','{"displace": {}}','['*100000,'{"displace":'+'9'*5000+'}','\ud800','{"displace": -999}',b'\xff\xfe',None,'x'*10**6]
        return {("healthy" if i==0 else f"p{i}:{str(v)[:22]!r}"):(v,) for i,v in enumerate(V)}
    if s=="openmeteo":
        def doc(rad): return {"hourly":{"time":[t.strftime("%Y-%m-%dT%H:%M") for t in hours(72)],"shortwave_radiation":rad,"global_tilted_irradiance":rad,"direct_radiation":rad,"diffuse_radiation":rad,"direct_normal_irradiance":rad},"hourly_units":{},"utc_offset_seconds":0,"timezone":"GMT"}
        g=[max(0.0,200-20*abs(12-t.hour)) for t in hours(72)]
        c={k:(v,) for k,v in bad_docs(doc(g)).items()}
        for n,v in {"nan":nan,"inf":inf,"neg":-1e9,"huge":1e308,"bigint":BIG,"str":"a","none":None,"list":[1]}.items():
            r=list(g); r[12]=v; c["one="+n]=(doc(r),); c["all="+n]=(doc([v]*72),)
        c["short"]=(doc(g[:10]),); c["rad none"]=(doc(None),); c["rad str"]=(doc("x"),)
        d=doc(g); d["hourly"]["time"][5]="zz"; c["time bad"]=(d,); d=doc(g); d["hourly"]["time"]=None; c["time none"]=(d,); d=doc(g); d["hourly"]=[]; c["hourly list"]=(d,)
        d=doc(g); d["utc_offset_seconds"]=BIG; c["offset big"]=(d,); c["http500"]=({},500); c["json error"]=(ValueError("x"),)
        return c
# One REAL solve per process; later solves return a copy of its result, after every array the
# hostile reply shaped (the solve's inputs) was checked for NaN/inf. --real-solve disables this.
_REAL=cm._await_optimize; _KEPT={}; SOLVE_NF=[]
def _input_nf(x,p="inputs",d=0):
    import numpy as np, dataclasses
    if isinstance(x,np.ndarray): return [p] if x.dtype.kind=="f" and not np.isfinite(x).all() else []
    if dataclasses.is_dataclass(x) and d<4: return [q for f in dataclasses.fields(x) for q in _input_nf(getattr(x,f.name,None),f"{p}.{f.name}",d+1)]
    if isinstance(x,float): return [p] if math.isnan(x) else []
    if isinstance(x,(list,tuple)) and d<5: return [p] if any(_input_nf(v,p,d+1) for v in x) else []
    return []
async def _cached(hass,optimizer,inputs,*x,**k):
    SOLVE_NF.extend(_input_nf(inputs))
    if a.real_solve or "r" not in _KEPT: _KEPT["r"]=await _REAL(hass,optimizer,inputs,*x,**k)
    return copy.deepcopy(_KEPT["r"])
cm._await_optimize=_cached
async def run(name,case):
    hass=FakeHass(); cfg={const.CONF_INDOOR_TEMP_ENTITY:"sensor.indoor",const.CONF_OUTDOOR_TEMP_ENTITY:"sensor.outdoor",const.CONF_WEATHER_ENTITY:"weather.home",const.CONF_TIBBER_TOKEN:"t"}
    good_w={"weather.home":{"forecast":wx_rows()}}; s=a.source
    session=Session(tib(tib_rows()))
    if s=="tibber": session=Session(*case)
    if s=="weather": good_w=case[0]
    if s=="entity": cfg.update({"price_source":"entity","price_entity":"sensor.price"})
    if s=="pv": cfg.update({"pv_forecast_entities":["sensor.pvf"],"pv_enabled":True,"pv_peak_kw":5.0})
    if s=="ecl110": cfg.update({"ecl110_state_topic":"ecl/state","ecl110_displace_set_topic":"ecl/set"})
    if s=="openmeteo": cfg.update({"solar_forecast_source":"open_meteo","pv_enabled":True}); hass.config.latitude,hass.config.longitude=59.0,18.0
    if s=="states": cfg.update({c:"sensor.sig_"+c for c in ("dhw_temp_entity","heat_pump_power_entity","heat_pump_supply_temp_entity","heat_pump_return_temp_entity","heat_pump_mode_entity","heat_pump_defrost_entity","heat_pump_duty_entity","heat_pump_online_entity","heat_pump_fault_entity","compressor_freq_entity","heat_pump_energy_entity","house_power_entity","indoor_humidity_entity","buffer_tank_temp_entity","dhw_inlet_entity")})
    async def call(d,sv,data=None,**k):
        if (d,sv)==("weather","get_forecasts"): return copy.deepcopy(good_w) if name!="deep" else good_w
        return {}
    hass.services.async_call=call
    cm.async_get_clientsession=lambda h:session
    if s=="openmeteo":
        om=Session(*case); open_meteo.async_get_clientsession=lambda h:om
        real_get=session
        class Both:
            post=lambda self,*x,**k: real_get.post()
            get=lambda self,*x,**k: om.get()
        cm.async_get_clientsession=lambda h:Both()
    dt_util.freeze(T0); entry=FakeEntry(data=cfg); coord=cm.HeatPumpOptimizerCoordinator(hass,entry); entry.runtime_data=coord
    cap.r.clear(); SOLVE_NF.clear(); esc=[]; nf=[]; uf=0; t=time.time(); rows=0
    # The solver is not the subject: one cheap mode, inputs + publish only.
    for c in range(3):
        now=T0+timedelta(minutes=30*c); dt_util.freeze(now)
        for e,v in {"sensor.indoor":"21.0","sensor.outdoor":"-3.0"}.items(): hass.states.set(e,FakeState(v,last_updated=now))
        hass.states.set("weather.home",FakeState("cloudy",attributes={"temperature":-3.0,"temperature_unit":"°C","wind_speed_unit":"m/s"},last_updated=now))
        if s=="entity": hass.states.set("sensor.price",FakeState("0.5",attributes=case[0],last_updated=now))
        if s=="pv": hass.states.set("sensor.pvf",FakeState("0",attributes=case[0],last_updated=now))
        if s=="states":
            for k,e in cfg.items():
                if isinstance(e,str) and e.startswith("sensor.sig_"): hass.states.set(e,FakeState(case[0],last_updated=now))
        if s=="ecl110":
            try: coord._async_handle_ecl110_state_message(types.SimpleNamespace(topic="ecl/state",payload=case[0],qos=0,retain=False))
            except Exception as e: esc.append(f"handler {type(e).__name__}: {e}"[:110])
        try: coord.data=await coord._async_update_data(); nf+=nonfinite(coord.data); 
        except UpdateFailed as e: uf+=1; ufm=str(e)[:80]
        except Exception as e: esc.append(f"{type(e).__name__}: {e}"[:110])
    W=[r for r in cap.r if r[0]>=30]
    src={"tibber":len(coord._prices or []),"entity":len(coord._prices or []),"weather":len(coord._weather_forecast or []),"pv":len(getattr(coord,"_solar_radiation_forecast",[]))}.get(s,0)
    return dict(name=name,esc=esc,warn=W,nf=sorted((set(nf)-{".peak_threshold_kw"})|set(SOLVE_NF)),uf=uf,rows=src,t=time.time()-t,ecl=getattr(coord,"_ecl110_state_displace",None))
async def main():
    C=cases(); C={k:v for k,v in C.items() if not a.only or k==a.only}
    i,n=map(int,a.part.split("/")); ks=list(C); C={k:C[k] for j,k in enumerate(ks) if j%n==i or k=="healthy"}
    tot=dict(esc=0,rep=0,nf=0,uf=0)
    for k,v in C.items():
        r=await run(k,v); msgs={}
        for l,site,m in r["warn"]: msgs[site]=msgs.get(site,0)+1
        rep={k2:n for k2,n in msgs.items() if n>1}
        tot["esc"]+=bool(r["esc"]); tot["rep"]+=bool(rep); tot["nf"]+=bool(r["nf"]); tot["uf"]+=bool(r["uf"])
        flag="!!" if r["esc"] or rep or r["nf"] else "  "
        print(f"{flag} {k:28.28} rows={r['rows']} uf={r['uf']} warn={msgs} esc={r['esc'][:1]} nf={r['nf'][:4]} {r['t']:.1f}s",flush=True)
    for k,v in tot.items(): print(f"RESULT {a.source}_{k}={v} of {len(C)} payloads")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    import time as _t, resource as _r
    print(f"RESULT thread_factor={_t.process_time()/max(_t.thread_time(),1e-9):.3f}"); print(f"RESULT swapins={_r.getrusage(_r.RUSAGE_SELF).ru_nswap}")
asyncio.run(main())
