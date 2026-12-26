"""Spike: are a house's settings read? (a) every stored key is one the product declares, (b) the solved house equals the one the stored settings give,
(c) every mapped entity is asked for. Controls: a wrapped house, a house whose tank volume is lost, an entity nobody reads."""
import sys,json,asyncio
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent)); import house as H,gen
from collections import Counter
C,M,cm=H.C,H.M,H.cm; KNOWN={v for k,v in vars(C).items() if k.startswith("CONF_") and isinstance(v,str)}|{"name"}
RUNTIME={"dhw_inlet_current","defrost_derate","ambient_humidity","dhw_hourly_draw_pattern","buffer_room_current"}
def proof(stored,given,climate="winter_cold",price="winter_typical"):
    unknown=sorted(set(stored)-KNOWN); seen=[]; real=cm._run_in_process
    cm._run_in_process=lambda fn,args,cancelled=None:(seen.append((fn.__name__,args)),fn(*args))[1]
    try:
        hass,coord=H.make(given,climate,price); asked=set(); get=hass.states.get
        hass.states.get=lambda e:(asked.add(e),get(e))[1]
        async def go():
            for k in range(3):
                H.dt_util.freeze(H.NOW+H.timedelta(minutes=30*k)); await coord._async_update_data()
        asyncio.run(go())
    finally: cm._run_in_process=real; H.dt_util.freeze(None)
    opt=next(a[0] for n,a in seen if n=="optimize_in_process"); par=next(getattr(opt,n).params for n in ("model","thermal_model","_model") if hasattr(opt,n))
    want=H.ThermalParameters.from_config(stored); diff=sorted(f for f in want.__dataclass_fields__ if not f.startswith("_") and f not in RUNTIME and repr(getattr(par,f))!=repr(getattr(want,f)))
    ents={k:e for k,e in stored.items() if isinstance(e,str) and "matrix" in e}; return unknown,diff,sorted(k for k,e in ents.items() if e not in asked)
rows=json.load(open(sys.argv[1]))["every accepted plant whole"]; _,_,spec=M.load_population(); un=Counter(); n=0
for i in (0,1,4,9,21,29):
    r=rows[i]; c=H.special(gen.config(r,spec),r["day"]); u,d,e=proof(c,c,r["climate"],r["price_shape"]); un.update(e); n+=1; print(i,"unknown",u,"differs",d,"entities never asked",len(e))
print("never asked in how many of",n,dict(un))
c=gen.config(rows[1],spec); print("control wrapped:",proof({"config":c},{"config":c})[0]); lost={k:v for k,v in c.items() if k!=C.CONF_DHW_TANK_VOLUME}; print("control, volume lost on the way:",proof(c,lost)[1])
