# reviewer's mutants: applied to temp copies, run with the PR's self-test (no built-in mutants)
import subprocess,sys,shutil,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
W=Path.home()/"wt"; src=(W/"tools/audit/seat/round_metrics.py").read_text()
M={
"BASE-CODE":(src,__import__("subprocess").run(["git","show","352b31b694022c01ad6bd86f11ead7f905a88638:tools/audit/seat/round_metrics.py"],cwd=W,capture_output=True,text=True).stdout),
"null":("RUN_LIST_CAP = 1000  #","RUN_LIST_CAP = 1000  # x"),
"ere-back":("BASELINE_ERE, \"origin/main\"","BASELINE.pattern, \"origin/main\""),
"cap-restored":("    todo.sort(","    todo = todo[:400]\n    todo.sort("),
"no-sort":("    todo.sort(key","    (lambda **k: None)(key"),
"concluded-not-first":("0 if r[\"id\"] in concluded_main else 1","1 if r[\"id\"] in concluded_main else 1"),
"no-retry":("JOB_RETRY_PASSES = 1","JOB_RETRY_PASSES = 0"),
"retry-2":("JOB_RETRY_PASSES = 1","JOB_RETRY_PASSES = 2"),
"no-apierror":("(ghapi.ApiError, *ghapi.TRANSPORT)","ghapi.TRANSPORT"),
"no-transport":("(ghapi.ApiError, *ghapi.TRANSPORT)","ghapi.ApiError"),
"cache-failed-as-empty":("                failed.append(r)\n","                failed.append(r); write(d / 'jobs' / f\"jobs_{r['id']}.json\", json.dumps({'attempt': r['attempt'], 'jobs': []}))\n"),
"rl-swallow":("                return notes\n            except (ghapi","                break\n            except (ghapi"),
"rl-left-failed":("len(pending) - i + len(failed)","len(pending) - i"),
"split-off":("if len(first) < RUN_LIST_CAP","if len(first) < 10**9"),
"split-off-by-one":("if len(first) < RUN_LIST_CAP","if len(first) <= RUN_LIST_CAP"),
"inner-off-by-one":("if len(chunk) >= RUN_LIST_CAP","if len(chunk) > RUN_LIST_CAP"),
"drop-first":("by_id = {r[\"id\"]: r for r in first}","by_id = {}"),
"hi-floor":("math.ceil(epoch(r[\"created_at\"]))","math.floor(epoch(r[\"created_at\"]))"),
"exit0":("            return 1\n        return 0\n    now","            return 0\n        return 0\n    now"),
"stdout":("print(\"\\n\".join(notes), file=sys.stderr)","print(\"\\n\".join(notes))"),
"list-notes-dropped":("return notes + _fetch_jobs(","return _fetch_jobs("),
"status-dropped-inner":("{_iso_s(b)}\", \"status\": \"completed\"}","{_iso_s(b)}\"}"),
"status-dropped-first":("{_iso_s(since)}\", \"status\": \"completed\"}","{_iso_s(since)}\"}"),
"filter-all-dropped":("{\"filter\": \"all\"}","{}"),
"ghapi-guard":("if ci_dir.is_dir() and str(ci_dir)","if str(ci_dir)"),
}
def go(kv):
    n,(a,b)=kv
    if src.count(a)!=1: return n,f"NOT-APPLIED count={src.count(a)}"
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/"round_metrics.py"; p.write_text(src.replace(a,b))
        shutil.copy(W/"tools/audit/seat/round_metrics_selftest.py",t)
        q=subprocess.run([sys.executable,"-I",str(Path(t)/"round_metrics_selftest.py"),str(W/"tests"),str(W/"tools/audit")],cwd=W,capture_output=True,text=True)
        bad=[l[:150] for l in (q.stdout+q.stderr).splitlines() if l.lower().startswith(("fail","  fail"))] or (q.stderr.strip().splitlines()[-1:] if q.returncode else [])
        return n,("SURVIVED" if q.returncode==0 else "KILLED")+" "+" | ".join((bad if n=="BASE-CODE" else bad[:2]))
with ThreadPoolExecutor(4) as ex:
    for n,r in ex.map(go,M.items()): print(f"{n:24} {r}",flush=True)
