import subprocess, sys, json
T="/tmp/claude-0/wt-mut/custom_components/heatpump_optimizer/"
S="/tmp/claude-0/-home-user-heatpump-optimizer/f92ed413-98f5-54e3-b929-e836dfaf741f/scratchpad"
M=[
("M01","coordinator.py","return target != self._freq_watchdog.commanded  # True","return False  # True"),
("M02","pump_arbiter.py","return None if i is None or i >= len(inp.plan.power_schedule or ()) else i","return None if i is None else i"),
("M03","legionella.py","            if not self.followed:\n","            if True:\n"),
("M04","coordinator.py","            if not self._entry_released:  # a cycle that raised","            if False:  # a cycle that raised"),
("M05","pump_arbiter.py","    if held.tail_lock.locked():\n        return  # the cycle's tail runs","    if False:\n        return  # the cycle's tail runs"),
("M06","pump_arbiter.py","return DHW_GATE_C if tank is None else min(DHW_GATE_C, tank + hysteresis)","return DHW_GATE_C"),
("M07","pump_arbiter.py","    return inp.mode == MODE_BOOST or (\n        coord is not None and boost.held_for(coord).active(boost.CHANNEL_SPACE, now))","    return inp.mode == MODE_BOOST"),
("M08","inputs.py",'return state is not None and str(getattr(state, "state", "")) != "unavailable"',"return state is not None"),
("M09","inputs.py","    if high is not None:\n        out = min(out, _on_step(high, step, \"down\"))","    if False:\n        out = min(out, _on_step(high, step, \"down\"))"),
("M10","pump_arbiter.py","return _plan_speaks(inp) and _covering_step(inp, now) is not None","return _plan_speaks(inp)"),
("M11","pump_arbiter.py","    if run is not None and held.step_cut != step:\n        wiring.recut()","    if False:\n        wiring.recut()"),
("M12","pump_arbiter.py","on = None if inp.entry_released else step_supply(inp, wiring.boosts, now)","on = step_supply(inp, wiring.boosts, now)"),
("M13","pump_arbiter.py","        if held.wiring is None or held.step_cut == plan_step_start(now) \\\n                or not await","        if True \\\n                or not await"),
("M14","pump_arbiter.py","    run = wiring.tail if not inp.entry_released and step_gate(inp, now) else None","    run = wiring.tail if step_gate(inp, now) else None"),
]
only=sys.argv[1:]
res={}
for mid,f,old,new in M:
    if only and mid not in only: continue
    src=open(T+f).read()
    n=src.count(old)
    if n!=1:
        print(mid,"ANCHOR",n,flush=True); res[mid]="anchor %d"%n; continue
    open(T+f,"w").write(src.replace(old,new))
    try:
        subprocess.run(["bash",S+"/blocks.sh","/tmp/claude-0/wt-mut",S+"/"+mid],timeout=1800)
    finally:
        open(T+f,"w").write(src)
    out=[]
    for b in ["CA","B","G","G5"]:
        t=open(S+"/%s.%s.txt"%(mid,b)).read()
        last=[l for l in t.splitlines() if "FEATURES BLOCK" in l or "Error" in l]
        fails=[l.strip()[:160] for l in t.splitlines() if l.strip().startswith("FAIL")]
        out.append((b,last[-1] if last else t.splitlines()[-2:],fails[:4]))
    res[mid]=out
    print(mid,json.dumps(out)[:1500],flush=True)
json.dump(res,open(S+"/mutants.json","w"),indent=1)
