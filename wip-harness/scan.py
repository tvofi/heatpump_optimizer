import sys,json,subprocess; sys.path[:0]=["tests","tests/hastub"]
from pathlib import Path
import mutation_table as M
b=json.load(open("tests/mutation_budgets.json")); rows=[]
for f in ("arbiter_record","pump_arbiter","store_schema"):
    p=Path("custom_components/heatpump_optimizer/"+f+".py").resolve(); s=p.read_text(); S=M.anchor_sites(s,[dict(m) for m in M.candidates(p)]); rows+=[(p,s,m) for m in M.unpinned_sites(b,S)]
base={(q.name,m["kind"],m["old"].strip()) for q in {r[0] for r in rows} for m in M.candidates(q,src=subprocess.run(["git","show","080843615d:"+str(q.relative_to(Path.cwd()))],capture_output=True,text=True,check=True).stdout)}
rows=[r for r in rows if (r[0].name,r[2]["kind"],r[2]["old"].strip()) not in base]
print(len(rows),flush=True)
for p,s,m in rows:
    L=s.splitlines(True); i=m["line"]-1; L[i]=m["new"]+"\n"; p.write_text("".join(L))
    try: r=subprocess.run([sys.executable,"tests/_sp_slice.py"],capture_output=True,text=True,timeout=300); n=r.stdout.count("  FAIL "); v="killed" if r.returncode else "SURVIVES"
    except subprocess.TimeoutExpired: n,v=0,"timeout"
    p.write_text(s); print(v,n,p.name,m["line"],m["kind"],"|",m["old"].strip()[:150],"=>",m["new"].strip()[:150],flush=True)
print("done")
