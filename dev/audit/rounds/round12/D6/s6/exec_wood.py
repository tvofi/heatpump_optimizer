import sys as _s; _s.path.insert(0, __file__.rsplit('/', 1)[0]); import checkenv  # noqa: F401  thread pin and closing RESULT lines
import os, sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ[v]="1"
sys.path[:0]=["custom_components","tests","tests/hastub"]
import asyncio, logging
from datetime import datetime, timedelta, timezone
logging.disable(logging.CRITICAL) if not os.environ.get("DBG") else logging.basicConfig(level=logging.WARNING)
from homeassistant.util import dt as dt_util
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import coordinator as cm, const as K, config_flow

T0=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
CLOCK=[T0]
dt_util.utcnow=lambda: CLOCK[0]
dt_util.now=lambda *a,**k: CLOCK[0]

captured=[]
async def inline(hass, optimizer, inputs):
    res=cm.optimize_in_process(optimizer, inputs)
    captured.append((inputs,res,optimizer))
    return res
cm._await_optimize=inline

def run(mode, fire):
    cfg={K.CONF_INDOOR_TEMP_ENTITY:"sensor.indoor", K.CONF_OUTDOOR_TEMP_ENTITY:"sensor.out",
         K.CONF_WOOD_FURNACE_ENABLED:True, K.CONF_EXTERNAL_HEAT_ENABLED:True,
         K.CONF_MIXING_VALVE_MODE:mode, K.CONF_DHW_ENABLED:False,
         K.CONF_BUFFER_TANK_TEMP_ENTITY:"sensor.buffer",
         K.CONF_WOOD_TANK_TOP_ENTITY:"sensor.wtop", K.CONF_VALVE_OUTLET_TEMP_ENTITY:"sensor.outlet"}
    hass=FakeHass(); coord=cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    coord._prices=[{"starts_at":(T0.replace(hour=0)+timedelta(hours=h)).isoformat(),"total":0.5+1.0*((h%24) in range(7,20))} for h in range(72)]
    coord._weather_forecast=[{"datetime":(T0.replace(hour=0)+timedelta(hours=h)).isoformat(),"temperature":-8.0} for h in range(72)]
    async def go():
        for i in range(4):
            CLOCK[0]=T0+timedelta(minutes=15*i)
            vals={"sensor.indoor":21.0,"sensor.out":-8.0,"sensor.buffer":35.0+(3.0*i if fire else 0.0)}
            if fire: vals.update({"sensor.wtop":75.0,"sensor.outlet":65.0})
            for k,v in vals.items():
                hass.states.set(k, FakeState(str(v), last_updated=CLOCK[0], unit="°C"))
            await coord._update_current_state()
        captured.clear()
        reason=await coord.async_run_optimization()
        return reason
    reason=asyncio.run(go())
    if not captured: print("reason",reason, coord._mode, coord._last_error if hasattr(coord,"_last_error") else "")
    inp,res,opt=captured[-1]
    ext=inp.forecast.external_heat_kw
    dt=opt.config.dt_hours
    st=coord._external_heat.state
    kwh=sum(res.power_schedule)*dt
    nz=[] if ext is None else [round(float(x),3) for x in ext if x>0]
    print(f"RESULT mode={mode} fire={fire} solve={reason} status={res.status} throttling={cm.mixing_valve.is_throttling(coord._thermal_params.mixing_valve_mode) if hasattr(cm,'mixing_valve') else 'n/a'} two_tank={coord._thermal_params.two_tank_modelled} active={st.active} free_heat_kw_now={st.free_heat_kw:.3f} "
          f"series={'None' if ext is None else str(nz)} series_kwh={0 if ext is None else sum(ext)*dt:.3f} planned_space_kwh_elec={kwh:.3f} first2h_kwh={sum(res.power_schedule[:8])*dt:.3f}")
    if fire:
        from dataclasses import replace
        cut=cm.optimize_in_process(opt, replace(inp, forecast=replace(inp.forecast, external_heat_kw=None)))
        cut=cut[0] if isinstance(cut,tuple) else cut
        print(f"RESULT mode={mode} same inputs, series removed: planned_space_kwh_elec={sum(cut.power_schedule)*dt:.3f} first2h_kwh={sum(cut.power_schedule[:8])*dt:.3f} (with series: {kwh:.3f} / {sum(res.power_schedule[:8])*dt:.3f})")

for mode in ("none","manual"):
    for fire in (True,False):
        run(mode,fire)
