"""Own mutants, each against tests/features_actuation.py, stopped at the first failed check. usage: mut.py <tree> <part> <parts>"""
import os, pathlib, subprocess, sys, time
tree, part, parts = pathlib.Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); P = tree/"custom_components/heatpump_optimizer"
M=[("late-call-ever","write_record.py","now - self.raised_at < HELD_GRACE_S","now - self.raised_at < 9e9"),
("held-clears-theirs","write_record.py","self.gone = self.theirs = False\n","self.gone = False\n"),
("unheard-never","early_cutoff.py",'held.unheard = await switch_supply(inp.hass, inp.entry, inp.config, switch, False, "early_cutoff") is Sent.OWED','await switch_supply(inp.hass, inp.entry, inp.config, switch, False, "early_cutoff")'),
("pump-owed-lost","coordinator.py","_space_facts(self, now)) is Sent.OWED or owed","_space_facts(self, now)) is Sent.OWED"),
("supply-not-owed","pump_arbiter.py","state_for(coord).supply_owed = sent is Sent.OWED","state_for(coord).supply_owed = False"),
("valve-by-hand","mixing_valve.py","self.standing.note(target_c, now, reading_c, by_hand=by_hand)","self.standing.note(target_c, now, reading_c)"),
("valve-drift","mixing_valve.py","target_c = standing_c  #","pass  #"),
("curve-resend-miss","heat_curve.py","            held.unsent()  # no miss","            pass  # no miss"),
("all-writers-again","pump_arbiter.py","if (not due or i in due) and await write():","if await write():"),
("topics-each-minute","heat_curve.py","if failed and topics and landed:","if False:"),
("band-dropped","heat_curve.py","on_entity_grid(hass, entity_id, target, (-limit, limit))","on_entity_grid(hass, entity_id, target)"),
("under-minimum","inputs.py","if low is not None and sent < low:","if False:"),
("loop-not-booked","pump_arbiter.py","        _loop_landed(held, slot, value)\n","        pass\n"),
("no-retry-bound","write_door.py","if any(len(_raised(hass, str(target))) > RETRIES_PER_DAY for target in targets if target)","if False"),
("door-open","write_door.py","if entity_id is not None and not delivers_to(hass.states.get(entity_id)):","if False:"),
("freq-booked-unsent","freq_control.py","        if sent := await send(hz):\n","        sent = await send(hz)\n        if True:\n")]
env=dict(os.environ,PYTHONPATH="tests/hastub",PYTHONUNBUFFERED="1",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
for n,(name,file,a,b) in enumerate(M):
    src=(P/file).read_text()
    if src.count(a)!=1: print(name,"NOT APPLIED",src.count(a),flush=True); continue
    if n%parts!=part: continue
    t=time.time(); (P/file).write_text(src.replace(a,b)); bad=None
    try:
        r=subprocess.Popen([sys.executable,"tests/features_actuation.py"],cwd=tree,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        for l in r.stdout:
            if l.strip().startswith("FAIL"): bad=l.strip()[:150]; r.kill(); break
        r.wait()
    finally: (P/file).write_text(src)
    print(name,"KILLED" if bad else f"CRASHED rc {r.returncode}" if r.returncode else "SURVIVED",round(time.time()-t),"s",bad or "",flush=True)
