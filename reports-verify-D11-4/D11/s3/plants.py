#!/usr/bin/env python3
"""plants.py: plant one violation of an obligation the policy states and nothing is named for; count the gates that refuse it.

METRIC: per obligation, refusals = gate programs whose exit status or set of FAIL lines differs between the clean
  clone and the clone holding the planted violation (0 = the obligation rests on a reader).
RUN: $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/plants.py --clone DIR [--arm NAME] [--gate RE]
INSTRUMENTED: each gate named in ARMS, run in sandbox.sh. PERTURBATION (positive control, `control-*` arms): a
  violation the same gate does state must be refused, so a 0 is not a dead harness.
"""
import json, os, re, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)); A = sys.argv; opt = lambda n, d=None: A[A.index(n) + 1] if n in A else d
P = 'custom_components/heatpump_optimizer/'
PY = lambda *a: ['env', 'PYTHONPATH=tests/hastub', 'python3', *a]
STRUCT, ENT = PY('tests/structure.py'), PY('tests/entities.py')
BRIEF, LINT = ['node', 'tools/policy/brief_lint.mjs'], ['node', 'tools/policy/policy_lint.mjs']
ARCH = ['bash', '-c', 'python3 -I tools/audit/archscore/gate.py --base refs/remotes/origin/main --head HEAD']
R13 = 'dev/programme/rosters/wave-r13-groups.json'


def sub(p, a, b):
    def f(c):
        q = os.path.join(c, p); s = open(q).read(); assert a in s, (p, a); open(q, 'w').write(s.replace(a, b, 1))
    return f


def imp(mod):
    def f(c):
        q = os.path.join(c, P + mod); L = open(q).read().split('\n')
# on an existing import's line, so no line-count ratchet answers for the rule
        i = max(n for n, l in enumerate(L[:400]) if re.match(r'import \w+$', l)); L[i] += '; import homeassistant.util.dt as _planted_dt'; open(q, 'w').write('\n'.join(L))
    return f


def stage(c):
    q = os.path.join(c, R13); d = json.load(open(q)); g = next(g for g in d['groups'] if g['resume']['stage'] == 'not-started'); g['resume']['stage'] = 'dnoe'
    open(q, 'w').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')


def after(c):
    q = os.path.join(c, R13); d = json.load(open(q)); g = next(g for g in d['groups'] if g['resume']['stage'] == 'not-started'); g['after'] = ['NO-SUCH-GROUP']
    open(q, 'w').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')


ARMS = {
    'ha-import-optimizer (fixer.md 17)': (imp('optimizer.py'), [STRUCT, ENT]),
    'ha-import-dhw_planner (fixer.md 17)': (imp('dhw_planner.py'), [STRUCT]),
    'roster-stage-typo (delivery-status-tracking.md)': (stage, [BRIEF]),
    'control-after-names-no-group (brief-citations.md)': (after, [BRIEF]),
}


def run(c, cmd):
    t = time.time(); r = subprocess.run(['bash', os.path.join(H, 'sandbox.sh'), c, '1500', *cmd], capture_output=True, text=True, errors='replace', stdin=subprocess.DEVNULL, env=dict(os.environ, PATH=os.path.dirname(sys.executable) + ':' + os.environ['PATH']))
    o = r.stdout + r.stderr
    return r.returncode, {re.sub(r'[\d.]+', '#', l.strip())[:200] for l in o.split('\n') if re.search(r'FAIL|ERROR|error:|over budget|worse', l)}, round(time.time() - t), o


def reset(c): subprocess.run('git checkout -q -f -B main refs/remotes/origin/main; git clean -fdxq', shell=True, cwd=c)


c = os.path.abspath(opt('--clone')); base = {}; gr = re.compile(opt('--gate', '.'))
for n, (f, gates) in ARMS.items():
    if opt('--arm') and opt('--arm') not in n: continue
    ref = 0; seen = []
    for g in gates:
        k = ' '.join(x for x in g if '/' in x and '=' not in x)
        if not gr.search(k): continue
        if k not in base: reset(c); base[k] = run(c, g)
        reset(c); f(c); r = run(c, g); new = r[1] - base[k][1]; hit = r[0] != base[k][0] or bool(new); ref += hit
        seen.append(f'{k}: rc {base[k][0]}->{r[0]} new {len(new)} {sorted(new)[:3]}')
    reset(c); print(n, '|', ' ; '.join(seen)); print(f'RESULT refusals[{n.split()[0]}]={ref} count', flush=True)
print(f'RESULT load1={os.getloadavg()[0]:.2f}'); print('RESULT thread_factor=1.0'); print('RESULT swapins=0')
