import subprocess,sys,pathlib
muts=[
 ("M1-resume-field-dropped","tools/audit/seat/roster_queue.py",'        if p[0] == "set-stage" or (p[0] == "set-resume" and "--field" in p[3]','        if p[0] == "set-stage" or (False and "--field" in p[3]',["roster_queue","cloud_dispatch"]),
 ("M2-done-ignored","tools/audit/seat/roster_queue.py","        if key in done or not p or p[1] != group:","        if not p or p[1] != group:",["roster_queue","cloud_dispatch"]),
 ("M3-finished-any-role","tools/audit/seat/cloud_dispatch.py",'    if role == "fixer" and stage in roster_lib.FINISHED_STAGES:','    if stage in roster_lib.FINISHED_STAGES:',["cloud_dispatch"]),
 ("M4-group-filter-dropped","tools/audit/seat/roster_queue.py","        if key in done or not p or p[1] != group:","        if key in done or not p:",["roster_queue","cloud_dispatch"]),
 ("M5-tree_gate-why-skip","tools/audit/seat/roster_lib.py","    if not isinstance(value, str) or not TREE_GATE_RE.match(value):","    if not isinstance(value, str):",["roster_lib","roster_edit"]),
]
for name,f,old,new,tests in muts:
    p=pathlib.Path(f); src=p.read_text()
    if src.count(old)!=1: print(name,"ANCHOR",src.count(old)); continue
    p.write_text(src.replace(old,new))
    try:
        res=[]
        for t in tests:
            r=subprocess.run(["python3","-I",f"tools/audit/seat/{t}.py","--self-test"],capture_output=True,text=True,timeout=220)
            fails=[l for l in (r.stdout+r.stderr).splitlines() if "FAIL" in l][:3]
            res.append(f"{t} rc={r.returncode} {fails}")
        print(name, "KILLED" if any(" rc=0 " not in x for x in res) else "SURVIVED", res)
    finally:
        p.write_text(src)
