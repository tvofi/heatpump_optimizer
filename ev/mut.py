import subprocess,shutil,os,sys
from concurrent.futures import ThreadPoolExecutor
H=os.path.expanduser("~"); C="custom_components/heatpump_optimizer/"
RF='return tuple(slab.field for slab in slabs(p) if slab.field == "slab_temperature")'
KP='seeded = slab_fields(params) if len(held) == 1 else (slab.field,)'
TM='        if read_fields(self.params):\n            state.slab_temperature = 0.7'
M={"rf_slab_fields":("emitters.py",RF,'return tuple(f for f in slab_fields(p) if f == "slab_temperature")'),
"rf_ne":("emitters.py",RF,RF.replace("==","!=")),
"rf_empty":("emitters.py",RF,"return ()"),
"rf_last_slab":("emitters.py",RF,"return tuple(slab.field for slab in slabs(p)[-1:])"),
"rf_old":("emitters.py",RF,'return tuple(field for field in slab_fields(p) if len(slabs(p)) < 2 or field == "slab_temperature")'),
"tm_always":("thermal_model.py",TM,TM.replace("if read_fields(self.params)","if True")),
"tm_never":("thermal_model.py",TM,TM.replace("if read_fields(self.params)","if False")),
"kp_own_only":("slab_keep.py",KP,"seeded = (slab.field,)"),
"kp_all":("slab_keep.py",KP,"seeded = slab_fields(params)"),
"kp_ge1":("slab_keep.py",KP,KP.replace("== 1",">= 1")),
"kp_read_fields":("slab_keep.py",KP,'seeded = __import__("heatpump_optimizer.emitters",fromlist=["x"]).read_fields(params) if key == "slab_c" else (slab.field,)'),
"none":("slab_keep.py",KP,KP)}
env=dict(os.environ,PYTHONPATH="tests/hastub",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
def one(n):
    d=f"{H}/rw/m_{n}"; shutil.rmtree(d,ignore_errors=True); shutil.copytree(f"{H}/rw/head",d,symlinks=True)
    f,a,b=M[n]; p=f"{d}/{C}{f}"; s=open(p).read(); assert s.count(a)==1,(n,s.count(a)); open(p,"w").write(s.replace(a,b))
    out=[]
    for t in ("features_model","guard_pins"):
        r=subprocess.run([sys.executable,f"tests/{t}.py"],cwd=d,env=env,capture_output=True,text=True)
        bad=[l.strip()[:150] for l in r.stdout.splitlines() if l.lstrip().startswith("FAIL")]
        out.append(f"{t} rc={r.returncode} ok={sum(l.startswith('  ok') for l in r.stdout.splitlines())} fail={len(bad)} {bad[:2]} {r.stderr.strip().splitlines()[-1:] if r.returncode else ''}")
    shutil.rmtree(d); print(n,"|"," | ".join(out),flush=True)
with ThreadPoolExecutor(4) as p: list(p.map(one,M))
