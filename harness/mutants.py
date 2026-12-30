"""One mutant per repair: the repaired tree with that repair alone taken back; the new checks must fail."""
import subprocess, os, shutil, sys
H=os.environ["HOME"]; T=f"{H}/w/tests"; Z="custom_components/heatpump_optimizer/zone_physics.py"
B="        out.buffer_tank_temperature = float(_stood(plant.params, float(state.buffer_tank_temperature), dt_hours))\n"
M={"tank, batch":("    stood = _stood(p, buffer, dt)\n","    stood = buffer\n"),
 "tank, lone step":(B,""),
 "second circuit":("driven = [x0, x1, *q_list] if plant.slabs_t else [x0, *q_list]","driven = [x0, x1, q_list[0]] if plant.slabs_t else [x0, q_list[0]]"),
 "second zone's weather":("for j in range(plant.k)) for i in range(2))","for j in range(1)) for i in range(2))"),
 "slab by mass":("mass = plant.zones.c_slab ","mass = np.array(plant.area_share_t) * plant.zones.is_slab "),
 "own copy of the parameters":("copy.copy(p), emitter_factor","p, emitter_factor"),
 "slab opens at the upper one":("start.slab_temperature if fl[1] is not None else run.slab[0, 0, 0]","start.slab_temperature"),
 "null: nothing taken back":("",None)}
src=open(f"{T}/{Z}").read()
for i,(n,(a,b)) in enumerate(M.items()):
    d=f"{H}/w/m{i}"; shutil.copytree(T,d,ignore=shutil.ignore_patterns(".git","docs","dev","__pycache__")) 
    if b is not None: assert src.count(a)==1,(n,src.count(a)); open(f"{d}/{Z}","w").write(src.replace(a,b))
for lot in (list(enumerate(M))[:5],list(enumerate(M))[5:]):
    ps=[(n,i,subprocess.Popen(["bash",f"{H}/w/run/new.sh",f"{H}/w/m{i}",f"m{i}"],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)) for i,n in lot]
    for n,i,p in ps:
        o=p.communicate()[0]; f=[l.split("  FAIL ")[1][:88] for l in o.splitlines() if "  FAIL " in l]; print(f"{n}: {len(f)} fail",flush=True); [print("     ",x) for x in f]; shutil.rmtree(f"{H}/w/m{i}")
