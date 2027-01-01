"""Reviewer's live probe (cwd=tree): the finder's installs through setup, a STORE carried from a no-plan time, N cycles, diagnostics, services."""
import os,sys,json,asyncio,collections
sys.path[:0]=["dev/audit/rounds/round13/D12/s2",os.path.expanduser("~")]
import plantlib as p, emitters_multi as E
import importlib
from heatpump_optimizer import coordinator as cmod
p.cmod._run_in_process=lambda fn,args,_cancelled=None: fn(*args)
NM=["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY","CONF_LOWER_FLOOR_TEMP_ENTITY","CONF_BUFFER_TANK_TEMP_ENTITY","CONF_POWER_ENTITY","CONF_THERMAL_POWER_ENTITY","CONF_SPACE_SETPOINT_ENTITY","CONF_HEAT_CURVE_DISPLACE_ENTITY","CONF_HEAT_PUMP_SWITCH_ENTITY","CONF_MIXING_VALVE_WRITE_ENTITY","CONF_VALVE_OUTLET_TEMP_ENTITY","CONF_HOUSE_FLOW_METER_ENTITY","CONF_HOUSE_SUPPLY_TEMP_ENTITY","CONF_HOUSE_RETURN_TEMP_ENTITY"]
def go(up,low,valve,mode,steps=6):
    from harness import FakeHass
    calls=[]
    cfg=E.cfg_of(up,low,True,valve)
    orig=p.make_hass
    def mh(*a,**k):
        h=orig(*a,**k); real=h.services.async_call
        async def call(domain,service,data=None,*aa,**kk):
            if domain!="weather": calls.append((str(p.dt_util.utcnow())[11:16],domain,service,{x:y for x,y in (data or {}).items()}))
            return await real(domain,service,data,*aa,**kk)
        h.services.async_call=call; return h
    p.make_hass=mh
    try: o=p.run(cfg,NM,climate="winter_cold",shape="winter_typical",mode=mode,steps=steps)
    finally: p.make_hass=orig
    r=o.get("result"); c=o.get("coord"); diag=None
    try:
        d=importlib.import_module("heatpump_optimizer.diagnostics"); diag=asyncio.run(d.async_get_config_entry_diagnostics(o["hass"],o["entry"])); diag="ok %d keys"%len(diag)
    except Exception as e: diag="ERR "+repr(e)[:200]
    errs=collections.Counter(f"{l[0]}:{l[1]}:{l[2][:140]}" for l in o["logs"])
    th={k:(round(v,4) if isinstance(v,float) else v) for k,v in vars(c._thermal_params if hasattr(c,"_thermal_params") else c._thermal_model.params).items() if k in ("heat_loss_coefficient","upper_floor_heat_loss","lower_floor_heat_loss","emitter_evidence","emitter_output","internal_gains","cop_nominal")} if c else None
    print(f"== {up}|{low} {valve} mode={mode}: planned={r is not None} cost={None if r is None else round(r.predicted_cost,3)} entities={o.get('entities')} entity_errors={o.get('entity_errors')} exc={o.get('exc')}")
    print("   diag",diag,"issues",o["issues"]); print("   learned",th)
    print("   calls",len(calls),calls[:10])
    for k,v in list(errs.items())[:6]: print("   log",v,k)
    if r is not None: print("   plan",[round(float(x),2) for x in r.power_schedule][:16])
    return o
if __name__=="__main__":
    F,R,G="floor","radiators","fan_convectors"
    from heatpump_optimizer import const
    modes=[getattr(const,k) for k in dir(const) if k.startswith("MODE_")]; print("modes",modes)
    sel=sys.argv[1:]
    H=(((G,R),(F,R)),((R,),(F,)),((R,),(F,R))); u,l=H[int(sel[0])]; go(u,l,sel[1],"auto",steps=3)
