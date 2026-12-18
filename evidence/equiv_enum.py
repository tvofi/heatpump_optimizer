import itertools, sys
sys.path[:0]=["tests/hastub","."]
from custom_components.heatpump_optimizer import topology as t
bad=0; n=0
for tz,wd,coil,dhw,combi in itertools.product([0,1],repeat=5):
    e=t.layout_edges("two_tank_4way",two_zone=bool(tz),wood=bool(wd),dhw_coil=bool(coil),dhw=bool(dhw),combi=bool(combi)); n+=1
    tanks={s for s,d in e if "tank" in s}
    for tk in tanks:
        outs=[d for s,d in e if s==tk]
        if "mixing_valve" not in outs and outs!=["dhw_tank"]:
            bad+=1; print("NOT-FEEDING",tz,wd,coil,dhw,combi,tk,outs)
print("combos",n,"tank sources (excluding the wood->dhw coil edge) not feeding mixing_valve:",bad)
e=t.layout_edges("no_valve",two_zone=True,wood=False)
print("null control no_valve tank sources not feeding mixing_valve:",[s for s,d in e if "tank" in s and d!="mixing_valve"])
