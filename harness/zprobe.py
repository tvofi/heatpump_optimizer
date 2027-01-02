"""Reviewer's harness, independent of the builder's: own zone plant (explicit Euler RC at 1 min for direct zones), own weather, prices and faults.
Run from the root of the tree under test. --arm own: group 2.. get a sensor_entity by hand. Prints one CELL per run and, with --starts, what the plan started each zone at."""
import argparse, asyncio, hashlib, json, logging, math, os, sys, time
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(k,"1")
sys.path[:0]=["tests/hastub","tests","custom_components"]
from dataclasses import replace
from datetime import datetime, timedelta, UTC
import numpy as np
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.helpers import storage
from homeassistant.util import dt as dt_util
from heatpump_optimizer import config_flow, coordinator as cm
from heatpump_optimizer.thermal_model import ThermalModel
from heatpump_optimizer.zone_groups import zone_temperatures, with_zone_temperatures
import copy
logging.disable(logging.CRITICAL)
T0=datetime(2027,2,8,6,0,tzinfo=UTC)
ND={"dhw_enabled":False,"dhw_tank_volume":0.0}; BUF={"buffer_tank_volume":400.0,"buffer_tank_temp_entity":"sensor.buf"}
DHW={"dhw_enabled":True,"dhw_tank_volume":180.0,"dhw_temp_entity":"sensor.dhw"}; V={"mixing_valve_mode":"manual",**BUF}
H={"one":((),ND),"floors":((),{**ND,"two_zone_mode":"on"}),"two":(("direct",)*2,ND),"three":(("direct","direct","slab"),ND),
   "valve":(("direct","direct"),{**ND,**V}),"tanks":(("direct",)*2,{**DHW,**V}),"combi":(("direct",)*2,{**DHW,**V,"combi_store":"layered"}),
   "cool":(("direct",)*2,{**ND,"heat_pump_mode_entity":"select.mode"})}
async def form(em,base,bare,arm,pair):
    d={"tibber_token":"x","weather_entity":"weather.home","indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.out",**base}
    if not em: return d
    f=config_flow.HeatPumpOptimizerConfigFlow(); f.hass=FakeHass(); f._data=d
    async def done(user_input=None): return {"type":"end"}
    f.async_step_dhw=done
    names=[[f"sensor.r{i}"]+([f"climate.r{i}b"] if pair and i==2 else []) for i in range(1,len(em)+1)]
    lst=[n for z in names for n in z] if not bare else []
    await f.async_step_zone_groups(None)
    for i,e in enumerate(em):
        r=await f.async_step_zone_groups({"room_temperature_entities":lst,"zone_pick":"add"}); assert r.get("step_id")=="zone_group",r
        r=await f.async_step_zone_group({"zone_label":f"Zone {i+1}","zone_rooms":[] if bare else names[i],"zone_emitter":e,"zone_area_m2":45.0-10*(i>0),"zone_loss_factor":1.0})
        assert not r.get("errors"),r
    assert (await f.async_step_zone_groups({"room_temperature_entities":lst,"zone_pick":"done"}))["type"]=="end"
    if arm=="own":
        for i,g in enumerate(f._data["zone_groups"][1:],2): g["sensor_entity"]=f"sensor.r{i}"
    return f._data
def price(t): h=t.hour+t.minute/60; return round(1.0+.45*math.sin((h-5)/12*math.pi)+.6*(7<=h<10)+.7*(17<=h<21),4)
def out(t,b): h=t.hour+t.minute/60; return round(b+2.5*math.cos((h-14)/12*math.pi),2)
class Plant:
    def __init__(s,c,o):
        s.p=copy.deepcopy(c._ctx._thermal_params); s.m=ThermalModel(s.p); s.o=o
        s.st=replace(c._ctx._current_state,room_temperature=21.,upper_floor_temperature=21.,lower_floor_temperature=21.,slab_temperature=24.)
        a,sl=(x.copy() for x in zone_temperatures(s.p,s.st))
        if len(a)>1: a[1]=o.start2
        s.st=with_zone_temperatures(s.p,s.st,a,sl)
        s.rc=s.p.nzone_active and all(g.emitter_kind=="direct" for g in s.p.zone_groups) and "buffer_tank_temp_entity" not in H[o.house][1]
    def air(s): return zone_temperatures(s.p,s.st)[0]
    def step(s,t,kw,dkw):
        o=s.o; To=out(t,o.out); h=t.hour+t.minute/60
        gain=o.sun*(10<=h<15)
        if s.rc:
            a,sl=(x.copy() for x in zone_temperatures(s.p,s.st)); cop=float(s.m.cop(To)) if hasattr(s.m,"cop") else 3.0
            sh=np.array([g.emitter_share for g in s.p.zone_groups]); sh=sh/sh.sum(); U=np.array(s.p.zone_heat_losses); C=np.array([z.thermal_mass_kwh_per_k for z in s.p.zones])
            q=sh*kw*cop*(-1 if o.house=="cool" else 1)
            for _ in range(15):
                e=.10*(a[::-1]-a) if len(a)==2 else 0
                a=a+(q+e-U*(a-To)+np.array([.15]*len(a))+np.eye(len(a))[1]*gain)/C/60
            s.st=with_zone_temperatures(s.p,s.st,a,sl)
        else:
            s.st=s.m.simulate_step(s.st,kw,To,3.,0.,0.,humidity=85.,hour_of_day=h)
            if s.p.dhw_enabled:
                n=2.8*dkw-.05-float(s.m.dhw_draw_rates(np.array([h]))[0]); s.st=replace(s.st,dhw_temperature=float(np.clip(s.st.dhw_temperature+.25*n/(s.p.dhw_tank_volume*1.163e-3),8,65)))
            if gain and s.p.nzone_active:
                a,sl=(x.copy() for x in zone_temperatures(s.p,s.st)); a[1]+=gain*.25/s.p.zones[1].thermal_mass_kwh_per_k; s.st=with_zone_temperatures(s.p,s.st,a,sl)
async def run(o):
    em,base=H[o.house]; kept=json.load(open(o.load)) if o.load else None
    storage._reset_store_disk(); t=T0
    if kept: storage._DISK.update(kept["disk"]); storage._VERSIONS.update(kept["ver"]); t=datetime.fromisoformat(kept["at"])
    dt_util.freeze(t); cfg=kept["cfg"] if kept else await form(em,base,o.bare,o.arm,o.pair)
    class LH(FakeHass):
        def async_create_task(s,c,name=None,eager_start=True): x=asyncio.get_running_loop().create_task(c); s._tasks.append(x); return x
    hass=(LH if kept else FakeHass)(); c=cm.HeatPumpOptimizerCoordinator(hass,FakeEntry(data=cfg))
    async def no(): return None
    c._fetch_tibber_prices=c._fetch_weather_forecast=c._fetch_solar_forecast=no
    await asyncio.gather(*getattr(hass,"_tasks",[]))
    P=Plant(c,o)
    if kept:
        P.st=with_zone_temperatures(P.p,replace(P.st,buffer_tank_temperature=kept["buf"],dhw_temperature=kept["dhw"]),np.array(kept["air"]),np.array(kept["slab"]))
    A=[];K=[];cost=0.;dig=[];starts=[]
    for cyc in range(int(o.hours*2)):
        dt_util.freeze(t); a=P.air(); e=cyc/2
        R={"sensor.indoor":a[0],"sensor.out":out(t,o.out),"sensor.buf":P.st.buffer_tank_temperature,"sensor.dhw":P.st.dhw_temperature}
        for i,x in enumerate(a,1): R[f"sensor.r{i}"]=x
        for k,v in R.items():
            if k=="sensor.r2" and e>=o.silent>=0:
                if o.how=="gone": hass.states.set(k,FakeState("unavailable"))
                continue   # "stale": the state and its time stay as they last were
            hass.states.set(k,FakeState(f"{v:.1f}",unit="°C",last_updated=t))
        if o.pair: hass.states.set("climate.r2b",FakeState("heat",attributes={"current_temperature":round(float(a[1])+.4,1),"temperature":21.},last_updated=t))
        hass.states.set("select.mode",FakeState("Cooling",attributes={"options":["Heating","Cooling","Off"]},last_updated=t))
        h0=t.replace(minute=0)
        c._prices=[{"total":price(h0+timedelta(hours=j)),"level":"NORMAL","starts_at":(h0+timedelta(hours=j)).isoformat()} for j in range(-2,50)]
        c._weather_forecast=[{"datetime":(h0+timedelta(hours=j)).isoformat(),"temperature":out(h0+timedelta(hours=j),o.out),"wind_speed":3.,"precipitation":0.,"humidity":85.} for j in range(-1,50)]
        await c._async_update_data(); r=c._optimization_result
        z=c._ctx._current_state.zone_temperatures
        starts.append((round(e,1),[round(float(x),2) for x in a],None if z is None else [round(float(x),2) for x in z]))
        for q in (0,15):
            at=t+timedelta(minutes=q); i=min(range(len(r.power_schedule)),key=lambda j:abs((r.timestamps[j]-at).total_seconds()))
            s=float(r.power_schedule[i]); d=float((getattr(r,"dhw_power_schedule",None) or [0.]*(i+1))[i]); P.step(at,s,d)
            K.append(s+d); cost+=.25*(s+d)*price(at); A.append([float(x) for x in P.air()]); dig.append((repr(s),repr(d),[repr(x) for x in A[-1]]))
        dig.append([repr(float(x)) for x in z or ()]+[repr(c._learned.house_heat_loss_scale)]); t+=timedelta(minutes=30)
    if o.save:
        await c.async_shutdown(); a,sl=zone_temperatures(P.p,P.st)
        json.dump({"cfg":cfg,"at":t.isoformat(),"disk":storage._DISK,"ver":storage._VERSIONS,"air":a.tolist(),"slab":sl.tolist(),"buf":P.st.buffer_tank_temperature,"dhw":P.st.dhw_temperature},open(o.save,"w"),default=str)
    A=np.array(A); on=[k>.05 for k in K]
    err=[abs(s[1][1]-s[2][1]) for s in starts if s[2] and len(s[1])>1]
    print(f"CELL {o.tag} {o.house} sun={o.sun} out={o.out} arm={o.arm} bare={o.bare} plant={'rc' if P.rc else 'model'} kwh={.25*sum(K):.2f} cost={cost:.2f} starts={sum(b and not a for a,b in zip([False]+on,on))} "
      f"maxkw={max(K):.2f} mean={np.round(A.mean(0),2).tolist()} min={np.round(A.min(0),2).tolist()} max={np.round(A.max(0),2).tolist()} h<19={(.25*(A<18.95).sum(0)).tolist()} h<20={(.25*(A<20).sum(0)).tolist()} "
      f"planerr2={np.mean(err) if err else 0:.2f} scale={c._learned.house_heat_loss_scale:.4f} sha={hashlib.sha256(json.dumps(dig).encode()).hexdigest()[:12]}",flush=True)
    if o.show:
        for s in starts: print("  ",o.tag,*s)
a=argparse.ArgumentParser()
for n,d in (("house","two"),("arm","rooms"),("tag","x"),("how","gone"),("save",""),("load","")): a.add_argument("--"+n,default=d)
for n,d in (("hours",6.),("sun",0.),("out",-3.),("start2",21.),("silent",-1.)): a.add_argument("--"+n,type=float,default=d)
for n in ("bare","pair","show"): a.add_argument("--"+n,action="store_true")
o=a.parse_args(); t_=time.time(); asyncio.run(run(o)); print(f"  secs {time.time()-t_:.0f}",file=sys.stderr)
