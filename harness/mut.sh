# the eleven pinned sites as text mutants on a copy each, killed by the step-speed pins alone; then the whole guard_pins at head
cd ~/rv; python3 - <<'P'
import pathlib, subprocess, sys, shutil, json, concurrent.futures as cf
H=pathlib.Path.home(); src=H/"wt/head"; rel="custom_components/heatpump_optimizer/zone_physics.py"; base=(src/rel).read_text()
led=src/"tests/mutation_ledger/killed_by/zone_physics.py"; import re
names=subprocess.run(["git","diff","--name-only","--diff-filter=AR","origin/main...HEAD","--","tests/mutation_ledger"],cwd=src,capture_output=True,text=True).stdout.split()
drv=H/"rv/pins.py"; drv.write_text("import sys;r=sys.argv[1];sys.path[:0]=[r+'/tests',r+'/tests/hastub',r+'/custom_components']\nimport guard_pins as g\nd=g._step_speed_prepared_plant_pins();print([k for k,v in d.items() if not v])\n")
def one(i):
    d=H/f"rv/mut{i}"; shutil.rmtree(d,ignore_errors=True); (d).mkdir()
    for x in ("tests","custom_components"): shutil.copytree(src/x,d/x,ignore=shutil.ignore_patterns("golden","mutation_ledger","closures_recorded","__pycache__"))
    if i<0: s=base; tag="null"
    else:
        j=json.loads((src/names[i]).read_text()); m=re.search(r"\(`(.*?)`\) took",j["reason"]).group(1); old=j["old"]; ind=old[:len(old)-len(old.lstrip())]
        lines=base.split("\n"); at=[k for k,l in enumerate(lines) if l==old]; k=at[1] if "~2" in names[i] else at[0]
        if "_editable" in names[i] and "RETURN" in names[i]: k=[x for x in at if any("def _editable" in lines[y] for y in range(max(0,x-6),x))][0]
        if "~2" in names[i]:  # second 'return cached' of _prepared_plant
            st=[q for q,l in enumerate(lines) if l.startswith("def _prepared_plant")][0]; k=[x for x in at if x>st][1]
        lines[k]=ind+m; s="\n".join(lines); tag=pathlib.Path(names[i]).stem
    (d/rel).write_text(s); r=subprocess.run([sys.executable,str(drv),str(d)],capture_output=True,text=True,cwd=d); shutil.rmtree(d)
    o=(r.stdout.strip().splitlines() or [""])[-1] if r.returncode==0 else "crash "+r.stderr.strip().splitlines()[-1]
    return f"{tag}: {'survived' if o=='[]' else 'killed'} {o[:170]}"
with cf.ThreadPoolExecutor(4) as ex: print(*ex.map(one,range(-1,len(names))),sep="\n")
P
