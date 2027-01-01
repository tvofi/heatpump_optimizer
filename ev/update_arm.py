"""Reviewer's harness (not the finder's). Run in a tree root.  live <in.json|-> <out.json> <reading|none> <start_h> <cycles> [indoor]
Real wizard house (radiators below, floor above, two zones); each cycle 30 min; prints planned kWh, slab, and dumps the disk."""
import os,sys,json
from pathlib import Path
sys.path.insert(0,os.path.expanduser("~/finder/seats/D17-s2"))
ARGS=sys.argv[1:]; sys.argv=sys.argv[:1]
from flow_cells import *
a=ARGS
src,dst,rd,sh,n=a[0],a[1],None if a[2]=="none" else float(a[2]),float(a[3]),int(a[4])
lo,up=(a[5].split("/") if len(a)>5 else ("radiators","floor"))
h=new(now=THU+timedelta(hours=sh))
if rd is not None: h.set("sensor.fr",rd,**TC)
e=setup(h,"quick",user_sensors={"floor_return_temp_entity":"sensor.fr"} if rd is not None else {},quick_setup={"lower_floor_emitter":lo,"upper_floor_emitter":up,"two_zone":True})
e.entry_id="rev"
if src!="-": storage._DISK.update(json.loads(Path(src).read_text()))
c=coord(h,e)
for i in range(n):
    d=cycle(h,c,THU+timedelta(hours=sh+i/2)); s=c._current_state
    print("t=%5.1f plan=%6.2f upper=%.3f slab=%.3f"%(sh+i/2,E(d),s.upper_slab_temperature or -1,s.slab_temperature),flush=True)
run(c.async_shutdown()) if hasattr(c,"async_shutdown") else None; settle()
Path(dst).write_text(json.dumps(storage._DISK,default=repr))
print("keys",sorted(storage._DISK))
print("slab_state",[v for k,v in storage._DISK.items() if k.endswith("slab_state")])
