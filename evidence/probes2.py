"""Reviewer's probes: edit a temp copy of the live package, run a runner's audit_repo, print the finding diff vs clean."""
import subprocess, sys, shutil, tempfile, json, collections, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
SP=Path(sys.argv[1]); C="custom_components/heatpump_optimizer/"
REG="_register(SPACE, stale=True, cooling=True)"
P={
"clean":[],
"no-cycle-coord":[("coordinator.py","await off_restore.async_cycle(","await _nothing(")],
"cycle-stale-literal-False":[("coordinator.py","self._mode == MODE_OFF, stale and not fault_hold.held(self.entry))","self._mode == MODE_OFF, False)")],
"cycle-all-literal-False":[("coordinator.py","self._mode == MODE_OFF, stale and not fault_hold.held(self.entry))","False, False)")],
"no-cycle-coord+no-cooling-cycle":[("coordinator.py","await off_restore.async_cycle(","await _nothing("),("supply_hold.py","await off_restore.async_cycle(","await _nothing(")],
"cooling-cycle-only-removed":[("supply_hold.py","await off_restore.async_cycle(","await _nothing(")],
}
def one(tree,name):
    d=Path(tempfile.mkdtemp(dir=SP)); shutil.copytree(SP/tree/"custom_components",d/"custom_components",ignore=shutil.ignore_patterns("__pycache__"))
    for f,o,n in P[name]:
        p=d/C/f; t=p.read_text()
        if o is None: p.write_text(t+n); continue
        assert t.count(o)==1,(name,f,o,t.count(o)); p.write_text(t.replace(o,n))
    r=subprocess.run([sys.executable,"-I",str(SP/tree/"tools/audit/operation_runner.py"),"run","--repo",str(d)],capture_output=True,text=True)
    shutil.rmtree(d)
    return r.returncode,collections.Counter(re.sub(r" \| \w+:.*?hold ('[^']+').*",r" \1",l)[11:] for l in r.stdout.splitlines() if l.startswith("UNREL")),r.stderr[-300:]
for tree in sys.argv[2:]:
    with ThreadPoolExecutor(3) as ex: res=dict(zip(P,ex.map(lambda n:one(tree,n),P)))
    base=res["clean"][1]
    for n,(rc,f,e) in res.items():
        print(f"## {tree} {n} rc={rc} total={sum(f.values())} {e}")
        if n=="clean": [print("   ",k,v) for k,v in f.items()]
        else:
            for k in sorted(set(f)|set(base)):
                if f[k]!=base[k]: print("   ",k,base[k],"->",f[k])
