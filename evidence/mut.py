import subprocess, sys, time, os
W=os.path.expanduser("~/wt-mut"); CC="custom_components/heatpump_optimizer/"
SURF="env PYTHONPATH=tests/hastub python3 tests/features_surface.py"
PLAN="env PYTHONPATH=tests/hastub python3 tests/case_select.py run tests/features_plan.py --plan "+os.path.expanduser("~/hybrid.plan")
M=[
("C-3593 freeze vars revert","coordinator.py","reading=(seen := hybrid_source.observed(coord)).reading, interval=seen.interval),","**vars(hybrid_source.observed(coord))),",0,SURF),
("C-5812 opening revert","coordinator.py","prior_at, opening = self._last_house_sample_time, self._last_house_sample","prior_at = self._last_house_sample_time\n        opening = None",0,SURF),
("C-10068 planned_total revert","coordinator.py","actual = planned_space + planned_dhw","actual = planned_total",0,SURF),
("C-3308/3309 planned_fuel comprehension revert","optimizer.py","for source, cost in costs.items()","for source, cost in (h.fuel_sek_per_kwh or {}).items()",0,PLAN),
("C-5840 planned_fuel(h) space path","optimizer.py","fuel_cost = _planned_fuel_sek(h, source_kw)","fuel_cost = _planned_fuel_sek(h)",0,PLAN),
("C-6102 planned_fuel(h) dhw path","optimizer.py","fuel_cost = _planned_fuel_sek(h, source_kw)","fuel_cost = _planned_fuel_sek(h)",1,PLAN),
("C-6542 start gap without source_price","optimizer.py","caps, h.humidity, space_baseline_cost, house_end, source_price,","caps, h.humidity, space_baseline_cost, house_end,",0,PLAN),
("K1 house-share guard off (prior 2B)","optimizer.py","if include_dhw and source_price is not None:","if False:",0,PLAN),
("K2 settled replay not booked (prior 1)","coordinator.py","hybrid_source.take_settled(self), elapsed_hours)","None, elapsed_hours)",0,SURF),
("K3 take_settled does not clear","hybrid_source.py","    observe(coord, settled=None)\n","    pass\n",0,SURF),
("K4 settlement span none","coordinator.py","    now = dt_util.now()\n    if opening is None or opening_at is None","    return None\n    now = dt_util.now()\n    if opening is None or opening_at is None",0,SURF),
("K5 settlement span at total not space power","coordinator.py","_planned_split(coord._pending_prediction or {})[0])","sum(_planned_split(coord._pending_prediction or {})))",0,SURF),
]
sel=sys.argv[1:] 
for name,f,old,new,occ,cmd in M:
    if sel and not any(s in name for s in sel): continue
    p=os.path.join(W,CC,f); src=open(p).read()
    n=src.count(old)
    if n<=occ: print(f"MUTANT {name}: NOT APPLIED (count {n})",flush=True); continue
    i=-1
    for _ in range(occ+1): i=src.index(old,i+1)
    open(p,"w").write(src[:i]+new+src[i+len(old):])
    t=time.time()
    try:
        r=subprocess.run(cmd,shell=True,cwd=W,capture_output=True,text=True,timeout=600); rc=r.returncode; out=(r.stdout+r.stderr)
    except subprocess.TimeoutExpired: rc="TIMEOUT"; out=""
    open(p,"w").write(src)
    fails=[l for l in out.splitlines() if "FAIL" in l or "Error" in l][:3]
    print(f"MUTANT {name}: {'KILLED' if rc!=0 else 'SURVIVED'} rc={rc} {time.time()-t:.0f}s :: "+" | ".join(x.strip()[:200] for x in fails),flush=True)
subprocess.run(["git","-C",W,"status","--porcelain"])
