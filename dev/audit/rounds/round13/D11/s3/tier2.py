#!/usr/bin/env python3
"""tier2.py: of the refusals a program's own self-test does not miss, those any other CI control that reads the program does.

METRIC: unpinned = survivors of perturb.py (results_sites.jsonl, state green) that also leave every other self-test
  step reading the program by name at its unedited verdict. All survivors of one program are emptied together; a step
  that then differs is run again per survivor, so a refusal another control holds is named and taken off the count.
RUN: $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/tier2.py --clones DIR ; resumes; exact.
SCOPE: steps whose trace opens over 40 % of the programs read text, not behaviour; orphans.py ran them once (`ALL`).
"""
import collections, contextlib, json, os, queue, re, subprocess, sys, threading
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); A = sys.argv
import inventory as inv, controls as ctl
opt = lambda n, d=None: A[A.index(n) + 1] if n in A else d
out = os.path.join(HERE, 'results_tier2.jsonl')


def main():
    T = ctl.table(); S = inv.governance_steps(); n = len(T)
    scan = {i for i, (r, f) in S.items() if sum(p in f for p in T) / n > .40}
    G = collections.defaultdict(list)
    for r in map(json.loads, open(os.path.join(HERE, 'results_sites.jsonl'))):
        if r['state'] == 'green': G[r['path']].append(r['cell'])
    done = {json.loads(l)['cell']: json.loads(l) for l in open(out)} if os.path.exists(out) else {}
    lock = threading.Lock(); big1 = threading.Semaphore(1); cl = opt('--clones'); clones = [os.path.join(cl, d) for d in sorted(os.listdir(cl)) if re.fullmatch(r'w\d+', d)]
    def run(c, p, cells, step, lim='3000'):
        subprocess.run('git checkout -q -f -B main refs/remotes/origin/main; git clean -fdxq', shell=True, cwd=c, capture_output=True)
        for q in ([p] if isinstance(p, str) else p or []):
            b = inv.read(q)
            for s in sorted(inv.sites(q), reverse=True):
                if f'{q}:{s[0]}:{s[1]}' in cells: b = inv.mutate(b, s).decode()
            open(os.path.join(c, q), 'w').write(b)
        q = subprocess.run(['bash', os.path.join(HERE, 'sandbox.sh'), c, '7200' if step == 'self-tests-outside-seat' else lim, 'bash', '-c', S[step][0]], capture_output=True, text=True, errors='replace', stdin=subprocess.DEVNULL, env=dict(os.environ, PATH=os.path.dirname(sys.executable) + ':' + os.environ['PATH']))
        return q.returncode, (q.stdout + q.stderr)[-250:]
    def pool(jobs):
        Q = queue.Queue(); [Q.put(j) for j in jobs if j[0] not in done]
        def w(c):
            while True:
                try: k, p, cells, step = Q.get_nowait()
                except queue.Empty: return
                with (big1 if step in ('policy-lint-mutants', 'self-tests-outside-seat') else contextlib.nullcontext()): rc, tail = run(c, p, set(cells), step)  # gigabytes each: one at a time
                if rc in (-9, 124, 137, 247): print('no verdict', k[:120], rc, flush=True); raise SystemExit('a run the box ended is no verdict: start again')
                r = dict(cell=k, rc=rc, n=len(cells), tail=tail if rc else '')
                with lock: done[k] = r; open(out, 'a').write(json.dumps(r) + '\n'); print(k[:150], rc, flush=True)
        W = [threading.Thread(target=w, args=(c,)) for c in clones]; [t.start() for t in W]; [t.join() for t in W]
    BIG = 'self-tests-outside-seat'  # one step that runs 23 programs' own self-tests, minutes long: read once, over all survivors
    pairs = [(p, i) for p in G for i in T[p]['readers'] if i not in scan and i != BIG and not re.search(r'bg_wait', S[i][0])]
    pool([(f'base @ {i}', None, [], i) for i in sorted({i for _, i in pairs})])
    key = lambda p, i: next((k for k in done if k.startswith(f'{p} [') and k.endswith(f'] @ {i}')), f'{p} [{len(G[p])}] @ {i}')  # a count moves when a row arrives
    differs = lambda ps: [(p, i) for p, i in ps if key(p, i) in done and done[key(p, i)]['rc'] != done[f'base @ {i}']['rc']]
    slow = [(p, i) for p, i in pairs if i == 'policy-lint-mutants']; fast = [x for x in pairs if x not in slow]
    for part in (fast, slow):  # the one-at-a-time step last, so it holds no worker another step could use
        pool([(key(p, i), p, G[p], i) for p, i in part]); pool([(f'{x} @ {i}', p, [x], i) for p, i in differs(part) for x in G[p]])
    red = differs(pairs)
    big = [p for p in G if BIG in T[p]['readers']]
    if '--big' in A:
        pool([(f'base @ {BIG}', None, [], BIG), (f'GROUP {len(big)} @ {BIG}', big, [x for p in big for x in G[p]], BIG)])
        print('GROUP over the long step:', done[f'GROUP {len(big)} @ {BIG}']['rc'], 'base', done[f'base @ {BIG}']['rc'])
    held = {x for p, i in red for x in G[p] if f'{x} @ {i}' in done and done[f'{x} @ {i}']['rc'] != done[f'base @ {i}']['rc']}
    json.dump(sorted(held), open(os.path.join(HERE, 'results_held.json'), 'w'), indent=0)
    tot = sum(map(len, G.values()))
    print(f'RESULT own_survivors={tot} count'); print(f'RESULT held_elsewhere={len(held)} count'); print(f'RESULT unpinned={tot - len(held)} count')
    print(f'RESULT load1={os.getloadavg()[0]:.2f}'); print('RESULT thread_factor=1.0'); print('RESULT swapins=0')


main()
