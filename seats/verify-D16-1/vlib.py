"""Shared rig of the verifier's own harnesses (imports nothing of the finders'). Run everything from the finder's worktree:
PYTHONPATH=tests/hastub python3 $HOME/verify-D16-1/<harness>.py   Counts, not timings."""
import os, sys, time, tempfile
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
sys.path[:0] = ["tests","custom_components"]
import asyncio, logging, itertools
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from unittest import mock
logging.disable(logging.CRITICAL)
import harness as H
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
import solve_state  # noqa: F401
from heatpump_optimizer import pump_arbiter as PA, pump_mode, inputs, duty_ledger, heat_curve, off_restore, circulation
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
T0 = datetime(2026,1,15,0,0,tzinfo=timezone.utc); _n = itertools.count()
TUYA=("Heating","DHW (Hot Water)","Heating + DHW"); MODBUS=("Off","Cool + DHW","Heat + DHW"); SPLIT=("Heating","DHW (Hot Water)")
_c0, _t0 = time.process_time(), time.thread_time()

def out(name, value, unit="count"): print(f"RESULT {name}={value} {unit}", flush=True)
def foot():
    out("thread_factor", round((time.process_time()-_c0)/max(1e-9,time.thread_time()-_t0),2), "ratio"); out("load1", round(os.getloadavg()[0],2), "load")

def plan(space, dhw, setp=None, step=15, room=None):
    n=len(space)
    return NS(timestamps=[T0+timedelta(minutes=step*i) for i in range(n)], power_schedule=list(space), dhw_power_schedule=list(dhw),
              optimal_setpoints=list(setp or [21.0]*n), room_temp_trajectory=list(room or [20.8]*n), dhw_temp_trajectory=[45.0]*n,
              duty_floor_kw=1.0, solve_band={"planned_min_kw":1.0,"planned_max_kw":4.0})

def coord(p, options=TUYA, mode="Heating + DHW", switch=None, unit="flow", tank=45.0, room=20.8, outdoor=5, water=(20,60,0.5), dhw=(20,65,1), extra=None, ents=None):
    st={"sensor.indoor":FakeState(str(room),unit="°C"),"sensor.outdoor":FakeState(str(outdoor),unit="°C"),"sensor.tank":FakeState(str(tank),unit="°C"),
        "select.mode":FakeState(mode,attributes={"options":list(options)}),
        "number.dhw":FakeState("50",attributes=dict(zip(("min","max","step"),dhw)),unit="°C"),
        "number.water":FakeState("20" if unit=="indoor" else "35",attributes=dict(zip(("min","max","step"),water)),unit="°C")}
    cfg={"indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor","dhw_temp_entity":"sensor.tank","dhw_enabled":True,"dhw_setpoint":50.0,
         "heat_pump_max_power":4.0,"heat_pump_min_power":1.0,"pump_duty_mode":"control","heat_pump_mode_entity":"select.mode","dhw_setpoint_entity":"number.dhw",
         "space_setpoint_entity":"number.water","space_setpoint_unit":unit,"staleness_watchdog_enabled":False,**(extra or {})}
    if switch: st["switch.hp"]=FakeState(switch); cfg["heat_pump_switch_entity"]="switch.hp"
    st.update(ents or {})
    h=FakeHass(st); e=FakeEntry(data=cfg,entry_id=f"v{next(_n)}"); c=Coord(h,e); e.runtime_data=c; c._mode="auto"
    c._optimization_result=p; c._plan_is_stale=lambda *a,**k:False
    c._current_action={"mode":"eco","heat_pump_on":True,"displace_value":0.0}
    return c

def deliver(c, since):
    """What Home Assistant does with the calls: an unavailable entity is skipped, any other takes the value."""
    got=[]
    for _d,s,data in c.hass.services.calls[since:]:
        e=data.get("entity_id"); st=c.hass.states.get(e) if e else None
        v=data.get("option",data.get("value",s)); got.append((e,v))
        if st is None or st.state=="unavailable": continue
        st.state = s[5:] if s in("turn_on","turn_off") else str(v)
    return got

def apply(c, now):
    n=len(c.hass.services.calls); dt_util.freeze(now)
    async def go(): await c._update_current_state(); await PA.apply(c, now)
    asyncio.run(go()); return deliver(c,n)
def st(c,e): return c.hass.states.get(e).state
def serves(opt): t=opt.lower(); return "heat" in t, "dhw" in t
