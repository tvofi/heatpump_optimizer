import json,warnings; warnings.simplefilter("ignore")
from population import problem
R=json.load(open("BOX/dw/rows.json")); out=[];seen=set()
for r in R:
    if r[0]=="table": continue
    p=problem(r[0],r[2])[0]
    if p.slab_fed_direct and p.two_zone_enabled and p.mixing_valve_mode!="none" and not p.combi_tank_active:
        out.append(r)
print(len(out),"active direct slab, not combi"); [print(" ",r[1][:110], problem(r[0],r[2])[0].mixing_valve_mode, problem(r[0],r[2])[0].mixing_valve_target) for r in out]
json.dump(out,open("BOX/dw/b.json","w"))
