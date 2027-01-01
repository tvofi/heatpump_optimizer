#!/usr/bin/env python3
"""orphans.py: empty EVERY refusal of a program with no self-test of its own; run every control that reads it.

METRIC: orphans = programs with >= 1 refusal site, no self-test of their own, whose wholly emptied form leaves
  every CI self-test step and gate script that reads them with the verdict the unedited tree has.
CELLS: `<program> @ <control>` for the controls that read it by name; `ALL @ <control>` empties all such
  programs together and runs the content scanners (a step whose trace opens over 40 % of the programs reads text,
  not behaviour) and the gate scripts, once; `base @ <control>` is the null control.
RUN: $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/orphans.py --clones DIR [--cells RE] [--list] ; exact.
"""
import json, os, queue, re, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import inventory as inv, controls as ctl
A = sys.argv; opt = lambda n, d=None: A[A.index(n) + 1] if n in A else d


def neuter(p):
    b = inv.read(p)
    for s in sorted(inv.sites(p), reverse=True): b = inv.mutate(b, s).decode()
    return b


def main():
    T = ctl.table(); S = inv.governance_steps(); n = len(T)
    O = {p: r for p, r in T.items() if not r['own'] and r['sites']}
    share = {i: sum(p in f for p in T) / n for i, (r, f) in S.items()}
    scan = {i for i, x in share.items() if x > .40}
    todo = []; ctlset = set()
    for p, r in O.items():
        for i in r['readers']:
            if i not in scan: todo.append((p, 'step:' + i)); ctlset.add('step:' + i)
        for g in r['gate']:
            if g not in ('tests/class_ratchet.py', 'tests/entities.py', 'tests/doc_claims.py') and not p.startswith('tests/'): todo.append((p, g)); ctlset.add(g)
    rest = ['step:' + i for i in sorted(scan)] + ['tests/class_ratchet.py', 'tests/entities.py', 'tests/doc_claims.py', 'tool:policy_lint', 'tool:check-wave-script']
    N = {p for p in O if not p.startswith('tests/')}
    todo = [('base', c) for c in sorted(ctlset) + rest] + todo + [('ALL', c) for c in rest]
    # one run over all of them ends at the first crash, so each program the gate script opens is also run alone
    todo += [(p, 'tests/entities.py') for p in O if not p.startswith('tests/') and 'tests/entities.py' in O[p]['gate']]
    print('programs', len(O), 'scanners', sorted(scan), 'cells', len(todo), flush=True)
    if '--list' in A: [print(*t) for t in todo]; return
    out = opt('--out', os.path.join(HERE, 'results_orphans.jsonl')); rx = re.compile(opt('--cells', '.')); cl = opt('--clones')
    done = {json.loads(l)['cell'] for l in open(out)} if os.path.exists(out) else set()
    Q = queue.Queue(); lock = threading.Lock()
    for t in todo:
        k = ' @ '.join(t)
        if k not in done and rx.search(k): Q.put(t)
    bg = {'prepr': 'bash tools/pr/prepr.sh --self-test', 'beatd': 'python3 -I tools/audit/seat/beatd.py --self-test', **{x: f'bash tools/audit/seat/{x.replace("-", "_")}.sh --self-test' for x in ('open-pr', 'pr-args', 'update-pr')}}
    def cmd(c):
        if c.startswith('step:'):
            r = S[c[5:]][0]; m = re.search(r'bg_wait ([\w-]+)', r)
            return ['bash', '-c', bg[m.group(1)] if m else r]
        return {'tool:policy_lint': ['node', 'tools/policy/policy_lint.mjs'], 'tool:check-wave-script': ['node', 'tools/policy/check-wave-script.mjs']}.get(c) or ['env', 'PYTHONPATH=tests/hastub', 'node' if c.endswith('mjs') else 'python3', c]
    def work(c):
        while True:
            try: p, k = Q.get_nowait()
            except queue.Empty: return
            subprocess.run('git checkout -q -f -B main refs/remotes/origin/main; git clean -fdxq; git worktree prune', shell=True, cwd=c, capture_output=True)
            for f in (N if p == 'ALL' else [] if p == 'base' else [p]):
                b = neuter(f); open(os.path.join(c, f), 'w').write(b)
            t = time.time()
            r = subprocess.run(['bash', os.path.join(HERE, 'sandbox.sh'), c, '5400', *cmd(k)], capture_output=True, text=True, errors='replace', stdin=subprocess.DEVNULL, env=dict(os.environ, PATH=os.path.dirname(sys.executable) + ':' + os.environ['PATH']))
            fl = sorted({l.strip()[:260] for l in (r.stdout + r.stderr).split('\n') if 'FAIL' in l})[:40]
            row = dict(cell=f'{p} @ {k}', rc=r.returncode, sec=round(time.time() - t, 1), fails=fl, tail='' if not r.returncode else (r.stdout + r.stderr)[-400:])
            with lock: open(out, 'a').write(json.dumps(row) + '\n'); print(row['cell'], row['rc'], row['sec'], len(fl), flush=True)
    W = [threading.Thread(target=work, args=(os.path.join(cl, d),)) for d in sorted(os.listdir(cl)) if re.fullmatch(r'w\d+', d)]
    [w.start() for w in W]; [w.join() for w in W]


main()
