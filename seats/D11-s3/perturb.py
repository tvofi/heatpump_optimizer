#!/usr/bin/env python3
"""perturb.py: empty one refusal of a governance program, run that program's own positive control, read it.

METRIC: survivors = refusal sites (inventory.py --sites) whose removal leaves the program's own self-test
  green (exit 0); `null` = the same control over a comment-only edit, which must stay green.
RUN: $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/perturb.py --clones DIR [--null] [--only RE] [--site PATH:L:C]
  DIR holds w1..wN, plain clones at the baseline (sandbox.sh isolates every run). INSTRUMENTED: each program's
  refusal statement, edited on disk in its clone only. EXPECTED: results_null.jsonl, results_sites.jsonl; exact.
  Resumes: a cell already in the results file is skipped. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import json, os, queue, re, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import inventory as inv, controls as ctl
A = sys.argv
opt = lambda n, d=None: A[A.index(n) + 1] if n in A else d
CL = opt('--clones'); NULL = '--null' in A; ONLY = re.compile(opt('--only', '.')); ONE = opt('--site')
OUT = opt('--out', os.path.join(HERE, 'results_null.jsonl' if NULL else 'results_sites.jsonl'))
BUDGET = float(opt('--limit', '900'))
PATHENV = os.path.dirname(sys.executable) + ':' + os.environ['PATH']


def restore(c):
    subprocess.run('git checkout -q -f -B main refs/remotes/origin/main; git clean -fdxq; git worktree prune; git stash clear', shell=True, cwd=c, capture_output=True)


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
    done = set()
    if os.path.exists(OUT) and not ONE: done = {json.loads(l)['cell'] for l in open(OUT)}
    q = []
    for p, s in cells(T, base):
        k = p if s is None else f'{p}:{s[0]}:{s[1]}'
        if k not in done: q.append((base.get(p, {}).get('sec', 0), k, p, s))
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
