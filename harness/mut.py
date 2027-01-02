"""The delta's own mutants, each against one test script, stopped at its first failed check. usage: mut.py <tree> <part> <parts> <script>"""
import os, pathlib, subprocess, sys, time
tree, part, parts, script = pathlib.Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; P = tree/"custom_components/heatpump_optimizer"
M=[("null",None,"",""),
("supply-not-owed","off_restore.py","    if await write is not Sent.OWED:\n        told.asked = None","    await write\n    told.asked = None"),
("pump-owed-lost","coordinator.py","_space_facts(self, now)) is Sent.OWED or owed","_space_facts(self, now)) is Sent.OWED"),
("supply-not-watched","off_restore.py","    watch_switch(hass, entry, entity_id, lambda: told)\n    if await","    if await"),
("already-dropped","write_door.py","if arrived() and not already:","if arrived():"),
("raise-never-landed","write_door.py","if arrived() and not already:","if False:"),
("person-ends-nothing","write_record.py","(person or _near(after, tolerance, self.asked[0]))","_near(after, tolerance, self.asked[0])"),
("arrival-ends-nothing","write_record.py","(person or _near(after, tolerance, self.asked[0]))","person"),
("valve-asked-kept","mixing_valve.py","                self.standing.asked = None\n",""),
("pump-asked-kept","circulation.py","        told.asked = None\n",""),
("cut-late-off","early_cutoff.py",'run < dt_util.as_utc(now) - held.cut_at:','False:'),
("tick-keeps-asked","pump_arbiter.py","        held.supply_told.asked = None  # unless","        pass  # unless"),
("tick-dead-asked","pump_arbiter.py","        held.supply_told.asked = None\n        return","        return")]
env=dict(os.environ,PYTHONPATH="tests:tests/hastub",PYTHONUNBUFFERED="1",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
for n,(name,file,a,b) in enumerate(M):
    if n%parts!=part: continue
    if file:
        src=(P/file).read_text()
        if src.count(a)!=1: print(name,"NOT APPLIED",src.count(a),flush=True); continue
        (P/file).write_text(src.replace(a,b))
    t=time.time(); bad=None; last=""
    try:
        r=subprocess.Popen([sys.executable,f"tests/{script}.py"],cwd=tree,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        for l in r.stdout:
            if l.strip(): last=l.strip()[:120]
            if l.strip().startswith("FAIL"): bad=l.strip()[:170]; r.kill(); break
        r.wait()
    finally:
        if file: (P/file).write_text(src)
    print(name,"KILLED" if bad else f"CRASHED rc {r.returncode}" if r.returncode else "SURVIVED",round(time.time()-t),"s",bad or last,flush=True)
