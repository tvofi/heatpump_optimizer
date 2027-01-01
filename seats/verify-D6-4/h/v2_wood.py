"""V2/V3 for D6-s10-03 (and the same sentence in s8-01, s9-01, s10-01). Own metric: cells (combi kind x probes, hot-water probe
reading, throttling valve) where a real coordinator's _update_current_state with a hot wood tank (70/60), outlet 55 and the stove on
ends with free_heat_kw == 0 and an all-zero _external_heat_forecast; plus what the promised credit is worth in the forecast (kWh).
Run from the tree: PYTHONPATH=tests/hastub:tests:custom_components python3 <this> [--perturb]   Expected: exact counts."""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
import sys,asyncio,time
from datetime import datetime,timedelta,timezone
from harness import FakeHass,FakeEntry,FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as cm, tank_memory
P='--perturb' in sys.argv
if P:
    real=tank_memory.tank_levels
    def tl(combi,*a,**k):
        r=real(combi,*a,**k); return r._replace(buffer=r.dhw) if combi and r.buffer is None else r
    cm.tank_levels=tl
T0=datetime(2026,1,15,6,tzinfo=timezone.utc)
def run(kind,dhw,buf,valve='manual',room=20.0):
    cfg={"tibber_token":"x","weather_entity":"weather.home","indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor",
     "buffer_tank_volume":500.0,"dhw_tank_volume":200.0,"dhw_enabled":True,"mixing_valve_mode":valve,"wood_furnace_enabled":True,"external_heat_detection_enabled":True,
     "external_heat_entity":"input_boolean.stove","wood_tank_top_entity":"sensor.wt","wood_tank_bottom_entity":"sensor.wb","valve_outlet_temp_entity":"sensor.out","wood_tank_volume":1000.0}
    if kind!='separate': cfg.update(combi_store=kind,dhw_combi_tank_enabled=True)
    if dhw is not None: cfg["dhw_temp_entity"]="sensor.tank"
    if buf is not None: cfg["buffer_tank_temp_entity"]="sensor.buf"
    c=cm.HeatPumpOptimizerCoordinator(FakeHass(),FakeEntry(data=cfg)); c._snapshots_loaded=True
    for k in range(3):
        now=T0+timedelta(minutes=30*k); dt_util.freeze(now)
        for e,v in (("indoor",room),("outdoor",-5.0),("wt",70.0),("wb",60.0),("out",55.0),("tank",dhw),("buf",buf)):
            if v is not None: c.hass.states.set("sensor."+e,FakeState(str(v),last_updated=now,unit="°C"))
        c.hass.states.set("input_boolean.stove",FakeState("on",last_updated=now))
        asyncio.run(c._update_current_state())
    st=c._external_heat.state; tp=getattr(c,"_ctx",c)._thermal_params
    f=c._external_heat_forecast(96)
    return tp.one_store,bool(st.active),float(st.free_heat_kw),0.0 if f is None else float(sum(f)*getattr(c,"_ctx",c)._opt_config.time_step_minutes/60)
zero=n=0
for valve in ('manual','none'):
  for kind in ('layered','uniform','tank_in_tank','unasked','separate'):
    for dhw,buf in ((50.0,None),(50.0,40.0),(None,40.0)):
        try: one,act,kw,kwh=run(kind,dhw,buf,valve)
        except Exception as e: print('ERR',valve,kind,dhw,buf,repr(e)[:200]); continue
        print(f"valve={valve} {kind:12s} dhw={dhw} buf={buf} one_store={one} active={act} free_heat_kw={kw:.3f} forecast_kwh={kwh:.2f}")
        if valve=='manual' and kind in('layered','uniform','tank_in_tank') and dhw is not None:
            n+=1; zero+=(kw==0 and kwh==0)
t=time
print(f"RESULT combi_cells_without_credit={zero} of {n}\nRESULT load1={os.getloadavg()[0]}\nRESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}")
