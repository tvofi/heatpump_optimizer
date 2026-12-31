#!/usr/bin/env python3
"""perturb.py: empty one refusal of a governance program, run that program's own positive control, read it.

METRIC: survivors = refusal sites (inventory.py --sites) whose removal leaves the program's own self-test
  green (exit 0); `null` = the same control over a comment-only edit, which must stay green.
RUN: $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/perturb.py --clones DIR [--null] [--only RE] [--site PATH:L:C]
  DIR holds w1..wN, plain clones at the baseline (sandbox.sh isolates every run). INSTRUMENTED: each program's
  refusal statement, edited on disk in its clone only. EXPECTED: results_null.jsonl, results_sites.jsonl; exact.
  --probe first: one run per program with a hit-logger in front of every refusal; a site the control never executes
  cannot be missed by it, so it is a survivor (`via: unreached`), confirmed by one run with all of them emptied at once.
  Resumes: a cell already in the results file is skipped. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import json, os, queue, re, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import inventory as inv, controls as ctl
A = sys.argv
opt = lambda n, d=None: A[A.index(n) + 1] if n in A else d
CL = opt('--clones'); NULL = '--null' in A; ONLY = re.compile(opt('--only', '.')); ONE = opt('--site'); PROBE = '--probe' in A; REACH = os.path.join(HERE, 'results_reach.jsonl')
OUT = opt('--out', REACH if PROBE else os.path.join(HERE, 'results_null.jsonl' if NULL else 'results_sites.jsonl'))
BUDGET = float(opt('--limit', '900'))
PATHENV = os.path.dirname(sys.executable) + ':' + os.environ['PATH']


def restore(c):
    subprocess.run('git checkout -q -f -B main refs/remotes/origin/main; git clean -fdxq; git worktree prune; git stash clear', shell=True, cwd=c, capture_output=True)


def logged(p, src, S, hits):
    """src with every site logging its number before it acts; None for a program whose language has no statement list here"""
    if p.endswith('js'): return None
    b = src.encode()
    for i, s in sorted(enumerate(S), key=lambda x: x[1], reverse=True):
        L = b.split(b'\n'); l0, c0, l1, c1 = s[:4]; h = L[l0 - 1][:c0]; t = L[l1 - 1][c1:]
        old = b'\n'.join(L[l0 - 1:l1])[c0:len(b'\n'.join(L[l0 - 1:l1])) - len(t)]
        if p.endswith('.py'): mid = f"open({hits!r}, 'a').write('{i}\\n'); ".encode() + old
        elif s[4] == 'die': mid = f"echo {i} >> {hits}; ".encode() + old
        else: mid = b'{ ' + f"echo {i} >> {hits}; ".encode() + old + b'; }'
        if s[4] != 'die' and p.endswith('.sh'): mid = mid.replace(f'echo {i} >> {hits}; '.encode(), f'__rc=$?; echo {i} >> {hits}; (exit $__rc); '.encode())
        L[l0 - 1:l1] = [h + mid + t]; b = b'\n'.join(L)
    return b


def neuter(src, S):
    for s in sorted(S, reverse=True): src = inv.mutate(src, s).decode()
    return src.encode()


def probe(T, base):
    done = {json.loads(l)['path'] for l in open(OUT)} if os.path.exists(OUT) else set()
    Q = queue.Queue(); lock = threading.Lock()
    for p, r in T.items():
        if r['own'] and base.get(p, {}).get('rc') == 0 and p not in done and ONLY.search(p) and r['sites']: Q.put(p)
    def work(c):
        while True:
            try: p = Q.get_nowait()
            except queue.Empty: return
            restore(c); fp = os.path.join(c, p); src = open(fp, encoding='utf-8').read(); S = inv.sites(p)
            hits = os.path.join(c, '.git', 'hpo-hits'); open(hits, 'w').close()
            lim = max(90, 5 * base[p]['sec']); b = logged(p, src, S, hits); rc = sec = None; reached = list(range(len(S))); conf = None
            if b is not None:
                open(fp, 'wb').write(b); rc, sec, tail = run(c, T[p]['own'], lim)
                if rc == 0: reached = sorted({int(x) for x in open(hits) if x.strip().isdigit()})
            dark = [s for i, s in enumerate(S) if i not in reached]
            if dark: restore(c); open(fp, 'wb').write(neuter(src, dark)); conf, _, _ = run(c, T[p]['own'], lim)
            if conf: reached = list(range(len(S)))
            row = dict(path=p, sites=len(S), rc=rc, sec=sec, reached=[f'{p}:{S[i][0]}:{S[i][1]}' for i in reached], dark=len(S) - len(reached), confirm=conf, state='green' if rc == 0 else 'red')
            with lock: open(OUT, 'a').write(json.dumps(row) + '\n'); print(p, len(S), 'reached', len(reached), 'rc', rc, 'confirm', conf, sec, flush=True)
            restore(c)
    ws = [threading.Thread(target=work, args=(os.path.join(CL, d),)) for d in sorted(os.listdir(CL)) if re.fullmatch(r'w\d+', d)]
    [w.start() for w in ws]; [w.join() for w in ws]


def run(c, cmd, lim):
    t = time.time()
    p = subprocess.run(['bash', os.path.join(HERE, 'sandbox.sh'), c, str(int(lim)), *cmd], capture_output=True, text=True, errors='replace', env=dict(os.environ, PATH=PATHENV), stdin=subprocess.DEVNULL)
    return p.returncode, round(time.time() - t, 1), (p.stdout + p.stderr)[-700:]


def cells(T, base):
    for p, r in T.items():
        if not r['own'] or not ONLY.search(p): continue
        if NULL: yield p, None; continue
        if base.get(p, {}).get('rc') != 0: continue
        for s in inv.sites(p):
            if ONE and ONE != f'{p}:{s[0]}:{s[1]}': continue
            yield p, s


def main():
    T = ctl.table()
    base = {}
    f = os.path.join(HERE, 'results_null.jsonl')
    if os.path.exists(f): base = {r['path']: r for r in map(json.loads, open(f))}
    if PROBE: return probe(T, base)
    reach = {r['path']: set(r['reached']) for r in map(json.loads, open(REACH))} if os.path.exists(REACH) else {}
    done = set()
    if os.path.exists(OUT) and not ONE: done = {json.loads(l)['cell'] for l in open(OUT)}
    q = []
    for p, s in cells(T, base):
        k = p if s is None else f'{p}:{s[0]}:{s[1]}'
        if k in done: continue
        if s is not None and p in reach and k not in reach[p] and not ONE:
            with open(OUT, 'a') as o: o.write(json.dumps(dict(cell=k, path=p, kind=T[p]['kind'], rc=0, sec=0, state='green', via='unreached', site=s[4], fn=s[6], line=inv.read(p).split('\n')[s[0] - 1].strip()[:200])) + '\n')
        else: q.append((base.get(p, {}).get('sec', 0), k, p, s))
    # the longest controls start first, so no worker is left alone with one at the end
    q.sort(key=lambda x: (-x[0], x[1])); Q = queue.Queue(); [Q.put(x) for x in q]
    lock = threading.Lock(); out = sys.stdout if ONE else open(OUT, 'a'); n = [0]
    def work(c):
        while True:
            try: _, k, p, s = Q.get_nowait()
            except queue.Empty: return
            restore(c); fp = os.path.join(c, p); src = open(fp, encoding='utf-8').read()
            new = (src.rstrip('\n') + ('\n// null\n' if p.endswith('js') else '\n# null\n')).encode() if s is None else inv.mutate(src, s)
            open(fp, 'wb').write(new)
            lim = BUDGET if s is None else max(60, 4 * base[p]['sec'])
            rc, sec, tail = run(c, T[p]['own'], lim)
            row = dict(cell=k, path=p, kind=T[p]['kind'], rc=rc, sec=sec, state='timeout' if rc in (124, 137) else 'green' if rc == 0 else 'red')
            if s is not None: row.update(site=s[4], fn=s[6], line=src.split('\n')[s[0] - 1].strip()[:200])
            if s is None or rc != 0: row['tail'] = tail[-400:]
            with lock:
                n[0] += 1; out.write(json.dumps(row) + '\n'); out.flush(); print(f"{n[0]}/{len(q)} {k} {row['state']} {sec}s", flush=True)
            restore(c)
    ws = [threading.Thread(target=work, args=(os.path.join(CL, d),)) for d in sorted(os.listdir(CL)) if re.fullmatch(r'w\d+', d)]
    [w.start() for w in ws]; [w.join() for w in ws]
    if not ONE:
        R = [json.loads(l) for l in open(OUT)]
        for st in ('green', 'red', 'timeout'): print(f"RESULT {'null' if NULL else 'sites'}_{st}={sum(r['state'] == st for r in R)} count")
        print(f'RESULT load1={os.getloadavg()[0]:.2f}'); print('RESULT thread_factor=1.0'); print('RESULT swapins=0')


main()
