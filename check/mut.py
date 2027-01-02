import subprocess, sys, os, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
src=Path('tools/plan/replan.py').read_text()
M=[('null','',''),
('refill-adds','a[0], a[1] = a[0] + dt.timedelta(minutes=WEEK_MIN), share','a[0], a[1] = a[0] + dt.timedelta(minutes=WEEK_MIN), a[1] + share'),
('share-per-account','share, minute = week_weight / len(accounts)','share, minute = week_weight'),
('wait-last-reset','min(x[0] for x in acc), ALLOWANCE_SPENT','max(x[0] for x in acc), ALLOWANCE_SPENT'),
('pace-replace','week = got + week * (WEEK_MIN - own) / WEEK_MIN','week = got + week'),
('pace-window-scale','week = got * WEEK_MIN / _mins(a, z)','week = got'),
('merged-only','if sha and not roster_lib.is_open(g) and','if sha and'),
('live-weight','* (live if g.get("live") else 1.0)','* 1.0'),
('note-weight','+ (notes["weight"] if n in notes["groups"] else 0.0))',')'),
('post-in-load','if not g.get("done") and not g.get("post_closure") and g.get("start")','if not g.get("done") and g.get("start")'),
('next-round-date','"starts_at": None, "unavailable"','"unavailable"'),
('used-range','or not 0 <= used <= 100 or not reset','or not reset'),
('accounts-empty','    if not rows:\n        raise PlanError("the capacity file names no account")\n',''),
('late-expected-floor','max(0.0, float(f["expected"]) - came)','(float(f["expected"]) - came)'),
('late-start-now','(max(start, t0 + dt.timedelta(hours=f[k])) for k in ("from_h", "to_h"))','(t0 + dt.timedelta(hours=f[k]) for k in ("from_h", "to_h"))'),
('absorbs-in-plan','| {a for g in doc["groups"] for a in g.get("absorbs") or []}',''),
('approved-branch-first','refs = (f"origin/plan/r{round_n}", "origin/main")','refs = ("origin/main", f"origin/plan/r{round_n}")'),
('pause-overlap-t','due += come(t, max(t, b))','pass'),
('zero-spent-label','sum(a[\'left\'] < 0.05 for a in left)','sum(a[\'left\'] < 0.5 for a in left)')]
def one(m):
    n,o,w=m
    if o and src.count(o)!=1: return n,f'ANCHOR {src.count(o)}'
    td=Path(tempfile.mkdtemp()); shutil.copy('tools/plan/durations.json',td/'durations.json')
    (td/'replan.py').write_text(src.replace(o,w,1) if o else src)
    r=subprocess.run([sys.executable,'-I',str(td/'replan.py'),'--self-test'],capture_output=True,text=True,env={**os.environ,'REPLAN_MUTATION_CHILD':'1','REPLAN_SEAT_DIR':str(Path('tools/audit/seat').resolve())})
    shutil.rmtree(td); return n,('killed' if r.returncode else 'SURVIVED'), [l for l in r.stdout.splitlines() if l.startswith('FAIL')][:1]
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(one,M): print(*r,flush=True)
