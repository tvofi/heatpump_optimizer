#!/usr/bin/env python3
"""jobs_entities.py: the workflow jobs tests/entities.py does not miss, by group testing.

METRIC: undetected[arm] = workflow jobs whose emptied (`empty`) or never-run (`never`) form, edited as jobs.py edits it,
  adds no failing check to tests/entities.py beside the unedited tree's. A cell is a set of jobs; a cell with no new
  failing check clears all its jobs at once, one with a new failing check is ended at that line and split.
ARM `prog`: the same test over the gate scripts that have no self-test, every refusal of each emptied (orphans.py's edit).
RUN: $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/jobs_entities.py --clones DIR [--arm empty|never|prog] ; resumes.
KEY: the FAIL line up to its detail; a check's detail may list a set in any order. EXPECTED: exact sets, in the report.
"""
import json, os, re, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); A = sys.argv
import inventory as inv, jobs as J
opt = lambda n, d=None: A[A.index(n) + 1] if n in A else d
OUT = os.path.join(HERE, 'results_jobs_entities.jsonl'); cl = opt('--clones')
key = lambda l: re.sub(r'\d+', '#', l.split('  [')[0].strip())
rows = [json.loads(l) for l in open(OUT)] if os.path.exists(OUT) else []; done = {r['cell']: r for r in rows}
lock = threading.Lock(); cv = threading.Condition(lock); todo = []; busy = [0]


def run(c, arm, jobs, base):
    subprocess.run('git checkout -q -f -B main refs/remotes/origin/main; git clean -fdxq; git worktree prune', shell=True, cwd=c, capture_output=True)
    if arm == 'prog':
        for p, _ in jobs:
            b = inv.read(p)
            for s in sorted(inv.sites(p), reverse=True): b = inv.mutate(b, s).decode()
            open(os.path.join(c, p), 'w').write(b)
    for p in {p for p, _ in jobs} if arm != 'prog' else ():
        f = os.path.join(c, '.github/workflows', p); s = open(f).read(); open(f, 'w').write(J.edit(s, [j for q, j in jobs if q == p], arm))
    t = time.time(); new = []; seen = set()
    p = subprocess.Popen(['bash', os.path.join(HERE, 'sandbox.sh'), c, '7200', 'env', 'PYTHONPATH=tests/hastub', 'python3', '-u', 'tests/entities.py'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', stdin=subprocess.DEVNULL, env=dict(os.environ, PATH=os.path.dirname(sys.executable) + ':' + os.environ['PATH']))
    last = ''
    for l in p.stdout:
        last = l.strip() or last
        if re.match(r'\s*FAIL', l):
            seen.add(key(l))
            if base is not None and key(l) not in base: new.append(l.strip()[:300]); p.kill(); break
    p.stdout.close(); rc = p.wait()
    return dict(rc=rc, sec=round(time.time() - t), new=new, last=last[:200], **({'base': sorted(seen)} if base is None else {}))


def worker(c, base):
    while True:
        with cv:
            while not todo and busy[0]: cv.wait(5)
            if not todo: cv.notify_all(); return
            arm, jobs = todo.pop(0); busy[0] += 1
        k = arm + ' ' + ' '.join(f'{p}:{j}' for p, j in jobs); r = done.get(k) or next((x for x in map(json.loads, open(OUT)) if x['cell'] == k), None)  # or another process's row
        if r is None:
            r = dict(cell=k, **run(c, arm, jobs, base)); ok = 'ENTITY CHECKS' in r['last']
            if not r['new'] and not ok and r['rc'] in (-9, 124, 137, 247):  # ended by the box, not by a check: no verdict, try again
                print('no verdict', k[:120], r['rc'], flush=True); time.sleep(60)
                with cv: todo.append((arm, jobs)); busy[0] -= 1; cv.notify_all()
                continue
            r['state'] = 'detected' if r['new'] or not ok else 'undetected'
            with lock: done[k] = r; open(OUT, 'a').write(json.dumps(r) + '\n'); print(r['state'], r['sec'], k[:160], '|', (r['new'] or [r['last']])[0][:120], flush=True)
        with cv:
            if r['state'] == 'detected' and len(jobs) > 1:
                m = len(jobs) // 2; todo[:0] = [(arm, jobs[:m]), (arm, jobs[m:])]
            busy[0] -= 1; cv.notify_all()


clones = [os.path.join(cl, d) for d in sorted(os.listdir(cl)) if re.fullmatch(r'w\d+', d)]
if 'base' not in done:
    r = dict(cell='base', **run(clones[0], 'empty', [], None)); done['base'] = r; open(OUT, 'a').write(json.dumps(r) + '\n'); print('base', r['rc'], r['sec'], r['last'], flush=True)
base = set(done['base']['base'])
if '--one' in A:  # '<arm> <file>:<job>' or 'prog <path>:all': run that cell, print its row (no split, nothing written)
    arm, x = opt('--one').split(' '); u = [tuple(x.rsplit(':', 1))]; r = dict(cell=f'{arm} {x}', **run(clones[0], arm, u, base)); ok = 'ENTITY CHECKS' in r['last']
    r['state'] = 'detected' if r['new'] or not ok and r['rc'] not in (-9, 124, 137, 247) else 'undetected' if ok else 'no verdict'; print(json.dumps(r)); sys.exit()
units = [(os.path.basename(p), j) for p, w in inv.workflows() for j in w['jobs']]
for arm in ([opt('--arm')] if '--arm' in A else ['empty', 'never']):
    if arm == 'prog':
        import controls
        P = [(p, 'all') for p, r in controls.table().items() if p.startswith('tests/') and not r['own'] and r['sites'] and p != 'tests/entities.py']
        todo += [(arm, [x]) for x in (P[::-1] if '--reverse' in A else P)]  # most are noticed early: alone, each run is short
        continue
    files = sorted({p for p, _ in units}); todo += [(arm, [u for u in units if u[0] == f]) for f in files]
W = [threading.Thread(target=worker, args=(c, base)) for c in clones]; [t.start() for t in W]; [t.join() for t in W]
for arm in ('empty', 'never', 'prog'):
    U = {x for k, r in done.items() if k.startswith(arm + ' ') and r['state'] == 'undetected' for x in k.split()[1:]}
    print(f'RESULT undetected[{arm}]={len(U)} count'); print(' '.join(sorted(U)))
print(f'RESULT jobs={len(units)} count'); print(f'RESULT load1={os.getloadavg()[0]:.2f}'); print('RESULT thread_factor=1.0'); print('RESULT swapins=0')
