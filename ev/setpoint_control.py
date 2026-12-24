"""Reviewer's probe: a set-point-only install with a writable range, with no plan (comfort, boost) and, as the positive control, with a plan result."""
import sys, asyncio, io, contextlib, inspect
sys.path.insert(0, sys.argv[1])
import findings as f
c=f.c
from types import SimpleNamespace
for kind in ("space_setpoint","both"):
  for mode in (c.MODE_COMFORT,c.MODE_BOOST,c.MODE_AUTO):
    cfg={c.CONF_SPACE_SETPOINT_ENTITY:"number.sp"}; st={"number.sp":"20"}
    if kind=="both": cfg[c.CONF_HEAT_PUMP_SWITCH_ENTITY]="switch.hp"; st["switch.hp"]="off"
    with f.clock():
        hass,entry,coord=f.seed(cfg,st)
        old=hass.states.get("number.sp")
        try: old.attributes.update({"min":10,"max":30,"step":0.5,"unit_of_measurement":"°C"})
        except Exception as e: print("attrs",repr(e))
        calls=f.record(hass); coord._mode=mode
        async def nosolve(): return "no"
        coord.async_run_optimization=nosolve
        with contextlib.redirect_stdout(io.StringIO()): d=asyncio.run(coord._async_update_data())
    print(kind,mode,"attrs",dict(hass.states.get("number.sp").attributes),"action",(d.get("current_action") or d.get("heat_pump_action")),"writes",[x for x in calls if x[0]!="weather"])
