"""Reviewer's harness. Closed loop: a model house follows the plan's power; v12 (or head) lives, then the update. Run in a tree root.
<in.json|-> <out.json> <reading|none> <start_h> <cycles>; the plant's own state travels in the json under _plant."""
import os,sys,json
from pathlib import Path
sys.path.insert(0,os.path.expanduser("~/finder/seats/D17-s2"))
ARGS=sys.argv[1:]; sys.argv=sys.argv[:1]
from flow_cells import *
from heatpump_optimizer.thermal_model import ThermalModel,ThermalState
src,dst=ARGS[:2]; rd=None if ARGS[2]=="none" else float(ARGS[2]); sh,n=float(ARGS[3]),int(ARGS[4])
held=json.loads(Path(src).read_text()) if src!="-" else {}
pl=held.pop("_plant",None) or dict(room_temperature=21.0,upper_floor_temperature=21.0,lower_floor_temperature=20.0,slab_temperature=22.0,upper_slab_temperature=22.0,outdoor_temperature=-3.0)
real=ThermalState(**pl)
def t0(i): return THU+timedelta(hours=sh+i/2)
h=new(now=t0(0))
if rd is not None: h.set("sensor.fr",rd,**TC)
e=setup(h,"quick",user_sensors={"floor_return_temp_entity":"sensor.fr"} if rd is not None else {},quick_setup={"lower_floor_emitter":"radiators","upper_floor_emitter":"floor","two_zone":True})
e.entry_id="rev"; storage._DISK.update(held)
c=coord(h,e); plant=None
for i in range(n):
    h.indoor=round(real.upper_floor_temperature,2); d=cycle(h,c,t0(i)); s=c._current_state; p=c._thermal_model.params
    if plant is None:
        from dataclasses import replace
        plant=ThermalModel(replace(p,house_heat_loss_scale=1.0))
    kw=float(d["current_action"]["power"])
    if i%2==0 or i<4: print("t=%5.1f plan=%6.2f power=%.2f room=%.2f realslab=%.2f model=%.2f scale=%.3f"%(sh+i/2,E(d),kw,real.upper_floor_temperature,real.upper_slab_temperature,s.upper_slab_temperature,p.house_heat_loss_scale),flush=True)
    for _ in range(2): real=plant.simulate_step(real,kw,-3.0,0.25)
run(c.async_shutdown()); settle()
out=dict(storage._DISK); out["_plant"]={k:float(getattr(real,k)) for k in pl}
Path(dst).write_text(json.dumps(out,default=repr))
