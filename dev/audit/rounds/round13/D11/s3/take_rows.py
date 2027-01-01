#!/usr/bin/env python3
"""take_rows.py FILE...: add helper boxes' rows of perturb.py to results_sites.jsonl. METRIC: rows taken. A row counts only for a cell this tree enumerates,
with the source line this tree holds there, a prepr.sh cell, no row yet, and a verdict no box ended. RUN: $HOME/venv-ci/bin/python3 <this> FILE..."""
import collections, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import inventory as inv
P = 'tools/pr/prepr.sh'; L = inv.read(P).split('\n'); S = {f'{P}:{s[0]}:{s[1]}': L[s[0] - 1].strip()[:200] for s in inv.sites(P)}
out = os.path.join(H, 'results_sites.jsonl'); have = {json.loads(l)['cell'] for l in open(out)}; n = collections.Counter()
for f in sys.argv[1:]:
    for l in open(f):
        try: r = json.loads(l)
        except ValueError: n['unreadable'] += 1; continue
        c = r.get('cell')
        if c not in S: n['no such cell'] += 1
        elif r.get('line') != S[c]: n['other source line'] += 1
        elif r.get('state') not in ('green', 'red') or r.get('rc') in (-9, 124, 137, 247, 97): n['no verdict'] += 1
        elif r['state'] == 'green' and r['rc'] or r['state'] == 'red' and not r['rc']: n['state and rc disagree'] += 1
        elif c in have: n['already held'] += 1
        else: have.add(c); r['box'] = 'helper'; open(out, 'a').write(json.dumps(r) + '\n'); n['taken ' + r['state']] += 1
print(dict(n), 'left', sorted(set(S) - have).__len__())
