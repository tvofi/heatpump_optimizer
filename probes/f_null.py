"""Null control in houses the builder did not run: whole cycles with entities present, 4 quarters; writes, payload, notices and stores compared leaf by leaf."""
import os, sys, json, asyncio, logging
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
os.environ.setdefault("OPENBLAS_CORETYPE","Haswell")
root=sys.argv[1]; out=sys.argv[2]; part=int(sys.argv[3]); parts=int(sys.argv[4])
os.chdir(root); sys.path.insert(0,os.path.join(root,"tests/hastub")); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lvbase import *
from homeassistant.helpers import storage
U={"unit_of_measurement":"°C","min":5,"max":65,"step":0.5}
TANK={"dhw_enabled":True,"dhw_tank_volume":200.0,"dhw_temp_entity":"sensor.tank","dhw_windows":"06:00-08:30, 17:00-22:00"}
CTRL={"pump_duty_mode":"control","space_setpoint_entity":"number.space","dhw_setpoint_entity":"number.dhw","heat_pump_mode_entity":"select.mode"}
H={
 "radiators, tank, control":{**TANK,**CTRL,"emitter_type":"radiators"},
 "tank without sensor, control":{**{k:v for k,v in TANK.items() if k!="dhw_temp_entity"},**CTRL},
 "two zones, silent nights, control":{**TANK,**CTRL,"two_zone_mode":"on","upper_floor_thermal_mass":3.0,"lower_floor_thermal_mass":8.0,"upper_floor_heat_loss":0.08,"lower_floor_heat_loss":0.07,"heat_pump_capacity_limited_entity":"switch.silent","quiet_silent_windows":"22:00-06:00"},
 "metered, fuse, peak guard":{**TANK,"house_power_entity":"sensor.house","heat_pump_power_entity":"sensor.p","heat_pump_thermal_power_entity":"sensor.q","main_fuse_amps":16,"peak_guard_enabled":True},
 "disinfection switch, fault entity":{**TANK,**CTRL,"dhw_disinfection_entity":"switch.dis","dhw_disinfection_mode":"control","heat_pump_fault_entity":"binary_sensor.f","fault_hold":True,"dhw_legionella_enabled":True},
 "slab with return sensor":{**TANK,"floor_return_temp_entity":"sensor.ret","buffer_tank_volume":300.0,"buffer_tank_temp_entity":"sensor.buf"},
 "no hot water, control":{"dhw_enabled":False,**{k:v for k,v in CTRL.items() if "dhw" not in k}},
 "optimizer off":{**TANK,**CTRL,"_mode":"off"},
}
def flat(v,p=""):
    if isinstance(v,dict): return {k2:x for k,s in v.items() for k2,x in flat(s,f"{p}/{k}").items()}
    if isinstance(v,(list,tuple)): return {k2:x for i,s in enumerate(v) for k2,x in flat(s,f"{p}/{i}").items()}
    return {p: v.hex() if isinstance(v,float) else repr(v)}
SKIP=("solve_time","solve_ms","duration_ms","worker","elapsed_ms")
async def one(name,cfg):
    cfg=dict(cfg); mode=cfg.pop("_mode",None)
    storage._reset_store_disk(); REG.issues.clear(); dt_util.freeze(T0)
    hass=new_hass(); calls=[]
    orig=hass.services.async_call
    async def call(d,s,data=None,**k):
        calls.append([d,s,dict(data or {})])
        e=(data or {}).get("entity_id")
        if s=="set_value": hass.states.set(e,FakeState(str(data["value"]),attributes=U))
        if s=="select_option": hass.states.set(e,FakeState(data["option"],attributes={"options":["heat","dhw","heat+dhw","off"]}))
        if s in("turn_on","turn_off"): hass.states.set(e,FakeState(s[5:]))
    hass.services.async_call=call
    hass.bus.async_fire=lambda ev,d=None,**k: calls.append(["event",ev,dict(d or {})])
    for s,v,a in (("sensor.tank","44",U),("number.space","35",U),("number.dhw","50",U),("select.mode","heat+dhw",{"options":["heat","dhw","heat+dhw","off"]}),("switch.silent","off",{}),("sensor.house","2.0",{"unit_of_measurement":"kW"}),("sensor.p","1.0",{"unit_of_measurement":"kW"}),("sensor.q","3.5",{"unit_of_measurement":"kW"}),("switch.dis","off",{}),("binary_sensor.f","off",{}),("sensor.ret","27",U),("sensor.buf","38",U)):
        hass.states.set(s,FakeState(v,attributes=a))
    e=FakeEntry(data=house(**{**{"dhw_tank_volume":200.0},**cfg}),entry_id="01HOUSE"); hass.config_entries.entries+=[e]
    c=await setup(hass,e)
    if mode: c._mode=mode
    res={}
    for q in range(3):
        dt_util.freeze(T0+timedelta(minutes=30*q)); d=await whole_cycle(c); await hass.settle()
        res[f"payload{q}"]=dict(d)
    res["calls"]=calls; res["notices"]={i.replace("_01HOUSE",""):[t] for i,t in REG.shown().items()}
    await ha_unload_entry(integration,hass,e); await hass.settle()
    res["disk"]={k:v for k,v in getattr(storage,"_DISK",getattr(storage,"_STORE_DISK",{})).items()}
    return {k:v for k,v in flat(res).items() if not any(s in k for s in SKIP)}
async def main():
    rows={}
    for i,(n,cfg) in enumerate(H.items()):
        if i%parts==part:
            try: rows[n]=await one(n,cfg)
            except Exception as err:
                import traceback; rows[n]={"ERROR":traceback.format_exc()[-700:]}
    json.dump(rows,open(out,"w"))
asyncio.run(main())
