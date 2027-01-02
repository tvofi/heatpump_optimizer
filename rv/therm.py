import sys, pathlib
R=pathlib.Path(sys.argv[1]); sys.path[:0]=[str(R/p) for p in ("tests/hastub","custom_components","tests")]
from datetime import datetime,timedelta
import room_plant as rp, harness
from harness import FakeHass,FakeState
import inspect
from heatpump_optimizer import inputs as I
opt,_=rp.chosen((21.,)); g=opt.model.params.zone_groups[0]; e=g.rooms[0]
print(inspect.signature(FakeState.__init__))
def st(at,**k):
    s=FakeState("heat",attributes=k)
    for n in ("last_updated","last_reported","last_changed"): setattr(s,n,at)
    return s
U=harness.UTC; now=datetime.now(U)
for name,s in (("fresh",st(now,temperature=21.,current_temperature=20.)),("last report 3 days ago",st(now-timedelta(days=3),temperature=21.,current_temperature=24.)),
  ("no temperature",st(now,temperature=21.)),("sensor fault 85",st(now,temperature=21.,current_temperature=85.)),("unavailable",FakeState("unavailable"))):
    r=I.InputReader(FakeHass({e:s}),{}); print(f"{name:24s}",I.read_setpoints(r,[g])[0],"| room reading:",I.read_room(r,e).temperature_c if hasattr(I.read_room(r,e),"temperature_c") else I.read_room(r,e))
