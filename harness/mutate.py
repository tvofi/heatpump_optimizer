"""Delete each refusal / flip each named condition, run the sliced section. 4 at a time, own tree each."""
import ast,shutil,subprocess,sys,os,concurrent.futures as c
from pathlib import Path
T=Path(sys.argv[1]); REL="tools/ci/ha_typing_bump.py"; src=(T/REL).read_text(); L=src.splitlines(keepends=True)
M=[("control",src)]
FN={"verify_bundle","automerge_refusals","verify_automerge","branch_refusals","postprocess_lock","lock_problems"}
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
r("start withdrawal dropped","    try:\n        withdraw(num, repo, author, call=call)\n        why","    try:\n        why")
r("end withdrawal dropped","        withdraw(num, repo, author, call=call)\n    except Unread","    except Unread")
r("one page of reviews","if len(got) < 100:","if True:")
r("newest->oldest file","newest = max(times)","newest = min(times)")
r("untimed file skipped","if times and None not in times else None","if times and any(times) else None")
r("PyPI digests not compared",'if set(_HASH.findall(stanzas[pkg][1])) != meta["sha256"]:',"if False:")
r("unlisted hashes only",'if set(_HASH.findall(stanzas[pkg][1])) != meta["sha256"]:','if not set(_HASH.findall(stanzas[pkg][1])) <= meta["sha256"]:')
r("listed twice passes","if key in {k for k, _, _ in stanzas}:","if False:")
r("trailing text passes","if pos != len(body) or not stanzas:","if not stanzas:")
r("compile takes PyPI lines",'mains if version == spec.partition("==")[2] else stanza','stanza')
r("405 is an error","code in (405, 409)","code in (409,)")
r("409 is an error","code in (405, 409)","code in (405,)")
r("dismissal failure ignored","        if code != 200:\n            raise Unread(f\"HTTP {code} for the dismissal","        if False:\n            raise Unread(f\"HTTP {code} for the dismissal")
r("gate not read","if not gate_green(checks.get","if False and not gate_green(checks.get")
r("sdist never counted",'if old_meta["http_status"] != 200 or old_meta["has_wheel"]:','if False:')
r("sdist unread old ignored",'old_meta["http_status"] != 200 or ','')
r("removed never found","removed = sorted(set(old_pins) - set(new_pins))","removed = []")
r("race ignored","actual_base_sha != expected_base_sha.strip()","False")
r("mergeable false lands",' and open_pr.get("mergeable") is not False','')
r("py314 filter",'"available": bool(live_urls) and has_py314 and not any_yanked','"available": bool(live_urls) and not any_yanked')
r("yanked still available",'has_py314 and not any_yanked','has_py314')

r("added pins start reached","reached = [k for k in changed if k in old_pins]","reached = list(changed)")
r("chain through an added pin dropped","                reached.append(name)","                pass")
r("name not normalised",'name = _dist_key(m.group(1)) if m else ""','name = m.group(1) if m else ""')
r("lowered pin never refused","if k in old_pins and _is_below(v, old_pins[k]) and","if False and")
r("lowered pin refused though required","and (k, v) not in wanted","")
r("target's own version not wanted",'wanted = [("homeassistant", target), *','wanted = [*')
r("extras require too",' if "extra ==" not in str(req)]',']')
r("requirement of the target unread",'wanted = [("homeassistant", target), *exact_requirements(requires.get("homeassistant"))]','wanted = [("homeassistant", target)]')
r("uv may build anything",'"--only-binary", ":all:", ','')
r("build tools unpinned",'"--build-constraints", str(ROOT / BUILD_REL), "--require-build-hashes"','')
r("every main pin built",'mains and not meta["has_wheel"]:',"mains:")
r("homeassistant built",'if key != "homeassistant" and mains',"if mains")
r("other source than main's built",'mains = meta["sha256"] == set(_HASH.findall(stanza))',"mains = True")
def run(a):
    i,(n,s)=a; d=Path.home()/"w/mut"/str(i%4); (d/REL).write_text(s)
    p=subprocess.run([sys.executable,"tests/_ha.py"],cwd=d,env={**os.environ,"PYTHONPATH":"tests/hastub:tests"},capture_output=True,text=True)
    return n,p.returncode,(p.stdout+p.stderr).strip().splitlines()[-1:]
R=[]
for k in range(4):
    d=Path.home()/"w/mut"/str(k)
    if not d.exists(): shutil.copytree(T,d,ignore=shutil.ignore_patterns(".git"))
with c.ThreadPoolExecutor(4) as ex:
    fs=[ex.submit(lambda k:[run((i,m)) for i,m in enumerate(M) if i%4==k],k) for k in range(4)]
    for f in fs: R+=f.result()
for n,rc,o in R:
    if rc==0: print("SURVIVES" if n!="control" else "passes",n)
print(len(R)-1,"mutants,",sum(rc==0 for n,rc,_ in R if n!="control"),"survive")
