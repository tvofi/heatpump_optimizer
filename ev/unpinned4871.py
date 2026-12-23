"""Reviewer's drive of #4871's unpinned sites, drawn by tests/mutation_table.candidates; drivers in order, first kill wins."""
import sys, os, shutil, subprocess, re
from pathlib import Path
S="<tree>/n4871"; F="custom_components/heatpump_optimizer/optimizer.py"; sys.path[:0]=[S+"/tests/hastub",S+"/custom_components",S+"/tests"]
os.chdir(S); import mutation_table as mt
L={258,263,265,365,397,400,3886,5310,5615}
c=[x for x in mt.candidates(Path(F).resolve()) if x["line"] in L]
if len(sys.argv)<2:
    print(len(c)); [print(i,x["line"],x["kind"],"|",x["old"].strip()[:90],"=>",x["new"].strip()[:90]) for i,x in enumerate(c)]; sys.exit()
i=int(sys.argv[1]); x=c[i]; d=f"<tree>/un{i}"; shutil.rmtree(d,ignore_errors=True)
for y in ("custom_components","tests"): shutil.copytree(f"{S}/{y}",f"{d}/{y}",symlinks=True,ignore=shutil.ignore_patterns("__pycache__","node_modules","mutation_ledger"))
s=open(f"{d}/{F}").read().split("\n"); o=s[x["line"]-1]; assert x["old"].rstrip("\n") == o or x["old"].strip()==o.strip()
s[x["line"]-1]=x["new"].rstrip("\n") if x["new"][:1]==" " or not o[:1]==" " else o[:len(o)-len(o.lstrip())]+x["new"].strip(); open(f"{d}/{F}","w").write("\n".join(s))
out=[]
for t in ("<seat>/ev/bin/plan_r12.py","tests/guard_pins.py","tests/features_model.py","tests/block_duty.py"):
    r=subprocess.run(["python3",t],cwd=d,env=dict(os.environ,PYTHONPATH="tests/hastub:tests",OPENBLAS_NUM_THREADS="1"),capture_output=True,text=True)
    if r.returncode:
        f=[l.strip()[:140] for l in r.stdout.splitlines() if re.match(r"\s*FAIL ",l)]; out=[f"KILLED by {os.path.basename(t)}: "+(f[0] if f else (r.stderr.strip().splitlines() or ["?"])[-1][:140])]; break
    out.append(os.path.basename(t))
print(f"[{i}] {x['line']} {x['kind']}: "+(out[0] if out[0].startswith("KILLED") else "survives "+", ".join(out)),flush=True); shutil.rmtree(d)
