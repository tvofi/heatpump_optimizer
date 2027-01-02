import re,os,sys,subprocess,shutil
from concurrent.futures import ThreadPoolExecutor
H=os.path.expanduser("work/"); src=open(H+"fx3/mutlist.py").read(); ns={}
exec(src[:src.index('T = W + "/mut"')],ns); M=ns["M"]; PA,CO,FC=ns["PA"],ns["CO"],ns["FC"]
old=[m for m in M if m[1]!=FC and m[0] not in("the duties before the pass","never told apart")]
RET="return kw, max(kw, inp.params.max_electrical_power if room is None else room), pump or step, step or pump"
AGE="if not 0.0 <= utc_elapsed_seconds(start, booked) <= FREQ_KEPT_STEPS * PLAN_STEP_MINUTES * 60.0:"
MIN="return None if kept is None or limit is None else min(kept, limit)"
new=[("the duties before the pass",PA,"    step, pump, _serves = _duties(coord, split, signals)\n    inp, now","    inp, now"),
("never told apart",PA,RET,RET.replace("pump or step,","step or pump,")),
("limit: nameplate only",PA,RET,RET.replace("inp.params.max_electrical_power if room is None else room","inp.params.max_electrical_power")),
("limit: no floor at the draw",PA,RET,RET.replace("max(kw, inp.params.max_electrical_power if room is None else room)","(inp.params.max_electrical_power if room is None else room)")),
("limit: the step's draw",PA,RET,RET.replace("max(kw, inp.params.max_electrical_power if room is None else room)","kw")),
("limit: none known is the draw",PA,RET,RET.replace("inp.params.max_electrical_power if room is None else room","0.0 if room is None else room")),
("no limit",FC,MIN,"return kept"),("limit alone",FC,MIN,"return limit"),("the higher",FC,MIN,MIN.replace("min(","max(")),
("no age",FC,AGE,"if False:"),("always aged",FC,AGE,"if True:"),("age strict",FC,AGE,AGE.replace(") <= FREQ",") < FREQ")),
("age one more step",FC,AGE,AGE.replace("FREQ_KEPT_STEPS *","(FREQ_KEPT_STEPS + 1) *")),
("stamp ahead counts",FC,AGE,AGE.replace("0.0 <= ","")),("age zero out",FC,AGE,AGE.replace("0.0 <= ","0.0 < ")),
("nothing standing",FC,"self.commanded if last is None else last, rec","last, rec"),("always the standing",FC,"self.commanded if last is None else last, rec","self.commanded, rec"),
("kept over Off",FC,"        self.last_due.clear()\n",""),
("no value kept",FC,"            self.last_due[step] = hz, start\n","            pass\n"),("kept by the pump's duty",FC,"self.last_due[step] = hz, start","self.last_due[duty] = hz, start"),
("the step's all the same",FC,"        if step == duty:\n            return hz\n","        return hz\n"),("never the step's",FC,"        if step == duty:\n            return hz\n",""),
("none recorded as none",FC,"        if hz is not None:\n            self.last","        if True:\n            self.last")]
ML=old+new; N=3
SRC={f:open("./"+f).read() for f in {m[1] for m in ML}}
def work(k):
    T=f"{H}mut{k}"; shutil.rmtree(T,ignore_errors=True); shutil.copytree(H+"mut",T,ignore=shutil.ignore_patterns(".git","node_modules")); out=[]
    for f,s in SRC.items(): open(f"{T}/{f}","w").write(s)
    for name,f,a,b in [("control",PA,"","")]*(k==0)+ML[k::N]:
        s=SRC[f]
        if a and s.count(a)!=1: out.append(f"{name}: NOT APPLIED {s.count(a)}"); continue
        open(f"{T}/{f}","w").write(s.replace(a,b) if a else s)
        g=subprocess.run([sys.executable,"tests/_cut.py"],cwd=T,env={**os.environ,"PYTHONPATH":"tests/hastub","PYTHONDONTWRITEBYTECODE":"1"},capture_output=True,text=True,timeout=120)
        out.append(f"{name}: {'killed' if g.returncode else 'SURVIVED'} {g.stdout.count('  FAIL ')}"); open(f"{T}/{f}","w").write(s)
    return out
with ThreadPoolExecutor(N) as e: r=[x for o in e.map(work,range(N)) for x in o]
print(len(ML)); print("\n".join(r))
