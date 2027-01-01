#!/usr/bin/env python3
"""jobs.py: empty one workflow job, run every control in the tree that reads that workflow file.

METRIC: survivors = workflow jobs whose emptied form leaves every such control exactly as red or green as the
  unedited tree. Emptied = each `run:` step's script becomes `true`, each `uses:` step of the repository's own
  callee likewise (`uses: ./...` jobs become a one-step job that runs `true`).
CONTROLS: the CI self-test steps whose committed trace opened the workflow file (tools/ci/selftest_closures.json)
  and the gate scripts whose measured closure holds it (tests/closures.json); --controls prints the map.
ARMS: `empty` (above) and `never` (the job's `if:` becomes `${{ false }}`; a skipped required job reports success).
RUN: $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/jobs.py --clones DIR [--controls] [--cells RE] [--out FILE]
  a cell is `<arm> <file>:<job>[+<file>:<job>...]`; `--group file|all` empties a file's jobs (or all) in one cell.
  A control's verdict is its exit status and the set of its lines that say FAIL; red = it differs from the `base` cell.
"""
import json, os, queue, re, subprocess, sys, threading, time
import yaml
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import inventory as inv


def readers():
    c = json.loads(inv.read('tests/closures.json'))['closures']; g = inv.governance_steps()
    m = {}
    for p, w in inv.workflows():
        m[p] = dict(gate=sorted(s for s, f in c.items() if p in f), steps=sorted(i for i, (r, f) in g.items() if p in f), jobs=list(w['jobs']))
    return m




def edit(src, jobs, arm):
    """src with each job of `jobs` emptied, by text so every other byte is kept"""
    top = yaml.compose(src); L = src.split('\n'); cuts = []
    J = dict((k.value, (k, v)) for k, v in next(v for k, v in top.value if k.value == 'jobs').value)
    for j in jobs:
        k, v = J[j]; m = {a.value: (a, b) for a, b in v.value}; ind = ' ' * v.start_mark.column
        end = lambda n: n.end_mark.line if n.end_mark.column == 0 or not L[n.end_mark.line][:n.end_mark.column].strip() else n.end_mark.line + 1
        if arm == 'never':
            if 'if' in m: a, b = m['if']; cuts.append((a.start_mark.line, end(b), [ind + 'if: ${{ false }}']))
            else: cuts.append((v.start_mark.line, v.start_mark.line, [ind + 'if: ${{ false }}']))
            continue
        if 'uses' in m:
            for x in ('uses', 'with', 'secrets'):
                if x in m: a, b = m[x]; cuts.append((a.start_mark.line, end(b), [ind + 'runs-on: ubuntu-latest', ind + 'steps:', ind + "  - run: 'true'"] if x == 'uses' else []))
            continue
        steps = m['steps'][1].value; runs = [s for s in steps if any(a.value == 'run' for a, _ in s.value)]
        for s in steps:
            d = {a.value: (a, b) for a, b in s.value}
            for x in ('run',) if runs else ('uses', 'with'):
                if x not in d or 'checkout' in str(d.get('uses', ('', ''))[1] and d['uses'][1].value if 'uses' in d else ''): continue
                a, b = d[x]; pre = L[a.start_mark.line][:a.start_mark.column]
                cuts.append((a.start_mark.line, end(b), [pre + "run: 'true'"] if x != 'with' else []))
    for a, b, new in sorted(cuts, reverse=True): L[a:b] = new
    out = '\n'.join(L); w = yaml.safe_load(out)
    for j in jobs:
        x = w['jobs'][j]
        assert x['if'] == '${{ false }}' if arm == 'never' else [s.get('run') for s in x['steps'] if 'run' in s] and set(s['run'] for s in x['steps'] if 'run' in s) == {'true'}, j
    assert [k for k in w['jobs']] == list(J)
    return out


def main():
    A = sys.argv; opt = lambda n, d=None: A[A.index(n) + 1] if n in A else d
    M = readers(); S = inv.governance_steps()
    if '--controls' in A:
        for p, r in M.items(): print(p, 'jobs=%d' % len(r['jobs']), 'gate=' + ','.join(r['gate']), 'steps=' + ','.join(r['steps']))
        return
    out = opt('--out', os.path.join(HERE, 'results_jobs.jsonl')); cl = opt('--clones'); rx = re.compile(opt('--cells', '.')); g = opt('--group')
    units = [(p, j) for p, r in M.items() for j in r['jobs']]
    grp = [[u] for u in units] if not g else [units] if g == 'all' else [[u for u in units if u[0] == p] for p in M]
    ctl = opt('--ctl')  # a comma list narrows the controls
    todo = [('base', [])] + [(a, x) for a in ('empty', 'never') for x in grp]
    done = {json.loads(l)['cell'] for l in open(out)} if os.path.exists(out) else set()
    Q = queue.Queue(); lock = threading.Lock()
    for a, x in todo:
        c = a + ' ' + '+'.join(f'{os.path.basename(p)}:{j}' for p, j in x)
        if g and len(x) > 1: c = f'{a} group:{g}:{os.path.basename(x[0][0]) if g == "file" else "*"}'
        need = sorted({y for p, _ in x or units for y in M[p]['gate'] + ['step:' + i for i in M[p]['steps']]} | {'tool:policy_lint', 'tool:check-wave-script', 'tool:codeowners_gap'})
        if ctl: need = [n for n in need if n in ctl.split(',')]
        for n in need:
            if f'{c} @ {n}' not in done and rx.search(f'{c} @ {n}'): Q.put((c, a, x, n))
    print('cells', Q.qsize(), flush=True)
    def cmd(n):
        if n.startswith('step:'):
            r = S[n[5:]][0]
            m = re.search(r'bg_wait ([\w-]+)', r)
            return ['bash', '-c', r] if not m else ['true']
        return {'tool:policy_lint': ['node', 'tools/policy/policy_lint.mjs'], 'tool:check-wave-script': ['node', 'tools/policy/check-wave-script.mjs'],
                'tool:codeowners_gap': ['python3', '-I', 'dev/audit/rounds/round6/D11/fix/codeowners_gap.py', '--check']}.get(n) or ['env', 'PYTHONPATH=tests/hastub', 'python3', n]
    def work(c):
        while True:
            try: cell, a, x, n = Q.get_nowait()
            except queue.Empty: return
            subprocess.run('git checkout -q -f -B main refs/remotes/origin/main; git clean -fdxq; git worktree prune', shell=True, cwd=c, capture_output=True)
            for p in {p for p, _ in x}:
                f = os.path.join(c, p); s0 = open(f).read(); open(f, 'w').write(edit(s0, [j for q, j in x if q == p], a))
            t = time.time()
            r = subprocess.run(['bash', os.path.join(HERE, 'sandbox.sh'), c, '5400', *cmd(n)], capture_output=True, text=True, errors='replace', stdin=subprocess.DEVNULL, env=dict(os.environ, PATH=os.path.dirname(sys.executable) + ':' + os.environ['PATH']))
            fl = sorted({re.sub(r'\d+(\.\d+)?s\b|/tmp/\S+', '~', l.strip())[:260] for l in (r.stdout + r.stderr).split('\n') if re.search(r'\bFAIL|\berror\b|not ok|refus', l) and not re.search(r'^\s*(ok|PASS)\b', l)})
            row = dict(cell=f'{cell} @ {n}', rc=r.returncode, sec=round(time.time() - t, 1), fails=[l for l in fl if 'FAIL' in l][:80] or fl[:20])
            with lock: open(out, 'a').write(json.dumps(row) + '\n'); print(row['cell'], row['rc'], row['sec'], len(row['fails']), flush=True)
    W = [threading.Thread(target=work, args=(os.path.join(cl, d),)) for d in sorted(os.listdir(cl)) if re.fullmatch(r'w\d+', d)]
    [w.start() for w in W]; [w.join() for w in W]


if __name__ == '__main__':
    main()
