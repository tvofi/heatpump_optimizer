"""Round 2 mutants on the #5064 section of tests/features_actuation.py (slice.py cuts it; the whole file is green at the head in the gate). usage: mut2.py <repo> <workdir> <n> <of>"""
import sys,subprocess,shutil,os,re; from pathlib import Path
repo,work,i,of=sys.argv[1],Path(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); D="custom_components/heatpump_optimizer/"
A,C=D+"pump_arbiter.py",D+"arbiter_record.py"
M=[("baseline",A,"",""),
("held value follows the water",A,"max(floor, min(out, last))","out"),
("held value ignores the floor",A,"max(floor, min(out, last))","min(out, last)"),
("start programme not left out",A,"return out if held.coarse.starting(now) else max","return max"),
("coarse ask moves the offset",A,"if sent < -FEEDBACK_DOWN_K - FEEDBACK_GATE_CLEAR_K:","if False:"),
("one stop bars",C,"            if self.suspect:\n                self.stopped_gap","            if True:\n                self.stopped_gap"),
("patience 5 min",C,"COARSE_PATIENCE = timedelta(minutes=10)","COARSE_PATIENCE = timedelta(minutes=5)"),
("memory 2 days",C,"COARSE_MEMORY = timedelta(days=1)","COARSE_MEMORY = timedelta(days=2)"),
("evidence survives a stop",C,"self.endured_k, self.tried_gap, self.pressed_at = 0.0, None, None","self.tried_gap, self.pressed_at = None, None"),
("unplanned heat to the ceiling",A,"level is None or level > 0.0:","True:"),
("unplanned heat may raise",A,"return space if last is None else min(space, last)","return space if last is None else last"),
("B3's cure: a gate is not held",A,"last = held.written.get(\"space_setpoint\", (base,))[0]","last = held.written.get(\"space_setpoint\", (base,))[0]\n    last = last if last >= _heating_floor_c(inp)[1] else math.inf")]
for k,(name,f,a,b) in enumerate(M):
    if k%of!=i: continue
    s=(work/f).read_text(); assert not a or s.count(a)==1,(name,s.count(a))
    (work/f).write_text(s.replace(a,b) if a else s)
    try: r=subprocess.run([sys.executable,"tests/_slice.py"],cwd=work,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True); o=r.stdout+r.stderr
    finally: (work/f).write_text(s)
    bad=[l.strip().replace(str(work),"")[:150] for l in o.splitlines() if "FAIL" in l or "Error" in l]
    print(f"{name}: ok {o.count(chr(32)+chr(32)+"ok ")}, rc {r.returncode}, failing checks {len(bad)}",*bad[:3],sep="\n    ",flush=True)
