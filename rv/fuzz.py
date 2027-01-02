"""Does the product's reading of the thermostats raise on any state a climate entity may carry? argv: repo."""
import sys, pathlib, itertools
R=pathlib.Path(sys.argv[1]); sys.path[:0]=[str(R/p) for p in ("tests/hastub","custom_components","tests")]
import room_plant as rp; from dataclasses import replace
from harness import FakeHass, FakeState
from heatpump_optimizer import inputs as I
g=rp.chosen((21.,))[0].model.params.zone_groups[0]; g=replace(g,rooms=("climate.a",),actuation_slot=replace(g.actuation_slot,climate_entities=("climate.a",)))
V=[None,"",'x',"21,5",True,[],{},(1,2),float("nan"),float("inf"),-1e300,10**400,"1e999",b"2",21.0]; bad=n=0; seen=set()
for mode,t,c,a in itertools.product(["heat","off","unknown","unavailable","",None,"heat_cool"],V,V,[None,"heating",3,[]]):
    n+=1
    try: r=I.read_setpoints(I.InputReader(FakeHass({"climate.a":FakeState(mode,attributes=dict(temperature=t,current_temperature=c,hvac_action=a))}),{}),[g])[0]
    except Exception as e: bad+=1; seen.add((type(e).__name__,str(e)[:60],repr(t)[:12],repr(c)[:12]))
print(n,"states, raised on",bad,sorted(seen)[:6])
