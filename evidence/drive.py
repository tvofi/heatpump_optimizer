"""Reviewer's own: anchors + byte form of the 17 pins at the head, then targeted drives."""
import subprocess, sys, os
from pathlib import Path
R = Path(".").resolve(); os.chdir(R)
sys.path.insert(0, "tests")
import mutation_table as m
BASE="8e4118e363e83214240c326bc2410628c09b3c14"
head=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
print("head", head, "python", sys.version.split()[0], flush=True)
files=subprocess.check_output(["git","diff","--name-only",BASE,head],text=True).split("\n")[:-1]
b=m.load_budgets(); inv=m.inventory(); by={}
for s in inv: by.setdefault(s["anchor"],[]).append(s)
bad=0; pins={}
for f in files:
    a,e=m._row_entry((R/f).read_text()); pins[a]=e
    hit=by.get(a,[]); ok=len(hit)==1 and m.disposition_matches(e,hit[0]) and (R/e["killed_by"]).is_file() and f"(`{hit[0]['new'].strip()}`)" in e["reason"]
    clo=e["killed_by"] in m.drivers_for(hit[0]["file"], m.load_closures(), [e["killed_by"]]) if hit else None
    bad+= not ok
    print("SITE", "ok" if ok else "BAD", a.split("/")[-1], "line", [h["line"] for h in hit], e["killed_by"], "in-closure", clo)
print("files",len(files),"bad",bad)
un=m.unpinned_sites(b,inv); wo=dict(b); wo["killed_by"]={k:v for k,v in b["killed_by"].items() if k not in pins}
print("unpinned with pins",len(un),"without",len(m.unpinned_sites(wo,inv)))
print("layout_problems",m.layout_problems(),"form",m.ledger_form_problems(b)[:3],flush=True)
def go(script,label,site=None):
    if site:
        p=R/site["file"]; L=p.read_text().splitlines(True); L[site["line"]-1]=site["new"]+"\n"
        with m.source_swapped(p,"".join(L)): r=m.run_script(script,R,1500)
    else: r=m.run_script(script,R,1500)
    print("DRIVE",script,label,f"rc={r.rc} failed={r.failed} {r.seconds:.0f}s timeout={r.timed_out}",m.failed_checks(r)[:12],flush=True)
    return r
def find(h): return next(by[a][0] for a in pins if a.endswith(h))
null=m.null_control(R/"custom_components/heatpump_optimizer/services.py")
nullc=m.null_control(R/"custom_components/heatpump_optimizer/coordinator.py")
nulld=m.null_control(R/"custom_components/heatpump_optimizer/debugger.py")
D="tests/debug_collect.py"; F="tests/features_surface.py"
go(D,"baseline"); go(D,"null debugger.py",nulld)
for h in ("90abd53a","d4c9e2a6"): go(D,h,find(h))
go(F,"baseline"); go(F,"null services.py",null)
for h in ("c093954c","88e2adb1"): go(F,h,find(h))
go(F,"null coordinator.py",nullc)
print("tree clean:",subprocess.check_output(["git","status","--porcelain"],text=True)=="" ,flush=True)
