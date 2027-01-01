#!/usr/bin/env python3
"""orphan_list.py: reads results_orphans.jsonl. METRIC: programs with a refusal, no self-test and no CI control that changes its verdict
when every refusal in them is emptied. RUN: $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/orphan_list.py ; exact."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import inventory as inv, controls as ctl
T = ctl.table(); wf = inv.run_text(); S = inv.governance_steps()
R = [json.loads(l) for l in open(os.path.join(H, 'results_orphans.jsonl'))]; B = {r['cell'][7:]: r for r in R if r['cell'].startswith('base @')}
key = lambda l: inv.re.sub(r'\d+', '#', l.split('  [')[0].strip())
held = {}; ran = {}; part = {}
for r in R:
    p, c = r['cell'].split(' @ ')
    if p == 'base': continue
    b = B.get(c); ran.setdefault(p, []).append(c)
    if b is None: part.setdefault(p, []).append(c)
    elif r['rc'] != b['rc'] or c == 'tests/entities.py' and {key(x) for x in r['fails']} - {key(x) for x in b['fails']} or 'Traceback' in r.get('tail', '') and c == 'tests/entities.py': held.setdefault(p, []).append(c)
n = {'held': 0, 'undecided': 0, 'unheld': 0}; out = []
for p, r in T.items():
    if r['own'] or not r['sites'] or p.startswith('tests/'): continue
    st = 'held' if p in held else 'undecided' if p in part or 'prepr' in r['readers'] and 'step:prepr' not in ran.get(p, []) or 'tests/entities.py' in r['gate'] and 'tests/entities.py' not in ran.get(p, []) else 'unheld'
    n[st] += 1; run = bool(inv.re.search(r'(?<![\w.])' + inv.re.escape(p), wf)); callers = 'run by CI' if run else ''
    out.append((st, p, r['sites'], callers, held.get(p, [])))
for x in sorted(out): print(*x)
print('ALL differs at', held.get('ALL'))
for k, v in n.items(): print(f'RESULT orphans_{k}={v} count')
