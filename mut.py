import subprocess,sys,os
P="custom_components/heatpump_optimizer/"; FC,PA=P+"freq_control.py",P+"pump_arbiter.py"
M=[("control",FC,"",""),("no limit",FC,"return None if kept is None or limit is None else min(kept, limit)","return kept"),
("no age",FC,"<= FREQ_KEPT_STEPS * PLAN_STEP_MINUTES * 60.0","<= 1e9"),
("age not cleared at Off",FC,"        self.last_due.clear()\n",""),
("standing value not limited past the age",FC,"self.commanded if last is None else last, rec","last, rec"),
("plan's limit unread",PA,"inp.params.max_electrical_power if room is None else room","inp.params.max_electrical_power"),
("no floor at the draw",PA,"return kw, max(kw, inp.params.max_electrical_power if room is None else room)","return kw, (inp.params.max_electrical_power if room is None else room)"),
("step's hz in the other duty",FC,"        if step == duty:\n            return hz\n","        return hz\n")]
k=int(sys.argv[1])
for n,f,a,b in M[k::2]:
    s=open(f).read(); assert not a or s.count(a)==1,(n,s.count(a)); open(f,"w").write(s.replace(a,b) if a else s)
    g=subprocess.run([sys.executable,"tests/_cut.py"],capture_output=True,text=True); open(f,"w").write(s)
    print(n,"rc",g.returncode,"red",g.stdout.count("  FAIL "),flush=True)
