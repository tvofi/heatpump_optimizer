"""Delete each refusal / flip each named condition, run the sliced section. 4 at a time, own tree each."""
import ast,shutil,subprocess,sys,os,concurrent.futures as c
from pathlib import Path
T=Path.home()/"t-d1e272d047"; REL="tools/ci/ha_typing_bump.py"; src=(T/REL).read_text(); L=src.splitlines(keepends=True)
M=[("control",src)]
FN={"verify_bundle","automerge_refusals","verify_automerge","branch_refusals","postprocess_lock"}
for f in ast.parse(src).body:
    if isinstance(f,ast.FunctionDef) and f.name in FN:
        for n in ast.walk(f):
            if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and getattr(n.value.func,"attr","") in("append","extend") and getattr(n.value.func.value,"id","") in("why","problems"):
                s=L[:]; ind=len(L[n.lineno-1])-len(L[n.lineno-1].lstrip()); s[n.lineno-1:n.end_lineno]=[" "*ind+"pass\n"]; M.append((f"{f.name}:{n.lineno} {L[n.lineno-1].strip()[:70]}","".join(s)))
def r(name,a,b): assert src.count(a)==1,(name,src.count(a)); M.append((name,src.replace(a,b)))
r("fallback 24->8","FALLBACK_HA_HOURS = 24.0","FALLBACK_HA_HOURS = 8.0")
r("http status ignored",'if code != 200 or not isinstance(data, dict):','if not isinstance(data, dict):')
r("switch lowered",'if automerge_var != "on":','if automerge_var.strip().lower() != "on":')
r("gate head",'and r.get("head_sha") == head\n','\n')
r("gate newest->oldest","newest = max(runs","newest = min(runs")
r("merge sha dropped",'{"sha": head, "merge_method": "merge"}','{"merge_method": "merge"}')
r("land ignores refusals","        if why:\n            lines","        if False:\n            lines")
r("approval any head","if not standing_approvals(reviews, head):","if not standing_approvals(reviews):")
r("gate not read","if not gate_green(checks.get","if False and not gate_green(checks.get")
r("sdist never counted",'if old_meta["http_status"] != 200 or old_meta["has_wheel"]:','if False:')
r("sdist unread old ignored",'old_meta["http_status"] != 200 or ','')
r("removed never found","removed = sorted(set(old_pins) - set(new_pins))","removed = []")
r("race ignored","actual_base_sha != expected_base_sha.strip()","False")
r("extra marker ignored",' or "extra ==" in str(req)','')
r("mergeable false lands",' and open_pr.get("mergeable") is not False','')
r("py314 filter",'"available": bool(live_urls) and has_py314 and not any_yanked','"available": bool(live_urls) and not any_yanked')
r("yanked still available",'has_py314 and not any_yanked','has_py314')
def run(a):
    i,(n,s)=a; d=Path.home()/"mut"/str(i%4); (d/REL).write_text(s)
    p=subprocess.run([sys.executable,"tests/_ha.py"],cwd=d,env={**os.environ,"PYTHONPATH":"tests/hastub:tests"},capture_output=True,text=True)
    return n,p.returncode,(p.stdout+p.stderr).strip().splitlines()[-1:]
R=[]
for k in range(4):
    d=Path.home()/"mut"/str(k)
    if not d.exists(): shutil.copytree(T,d,ignore=shutil.ignore_patterns(".git"))
with c.ThreadPoolExecutor(4) as ex:
    fs=[ex.submit(lambda k:[run((i,m)) for i,m in enumerate(M) if i%4==k],k) for k in range(4)]
    for f in fs: R+=f.result()
for n,rc,o in R:
    if rc==0: print("SURVIVES" if n!="control" else "passes",n)
print(len(R)-1,"mutants,",sum(rc==0 for n,rc,_ in R if n!="control"),"survive")
