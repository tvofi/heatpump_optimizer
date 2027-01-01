#!/usr/bin/env python3
"""summary.py: totals per program of the results files perturb.py wrote. METRIC: rows per state. EXPECTED: exact.
RUN: python3 dev/audit/rounds/round13/D11/s3/summary.py null|sites [--green] [--path RE]"""
import collections, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); w = sys.argv[1]
R = [json.loads(l) for l in open(os.path.join(H, f'results_{w}.jsonl'))]
rx = re.compile(sys.argv[sys.argv.index('--path') + 1]) if '--path' in sys.argv else re.compile('.')
R = [r for r in R if rx.search(r['path'])]
if w == 'null':
    for r in sorted(R, key=lambda r: -r['sec']):
        if r['sec'] > 20 or r['rc']: print(r['path'], r['state'], r['rc'], r['sec'], '' if not r['rc'] else r['tail'][-260:].replace('\n', ' / '))
    print('total', len(R), 'sec', round(sum(r['sec'] for r in R)))
elif '--green' in sys.argv:
    for r in sorted(R, key=lambda r: (r['path'], int(r['cell'].split(':')[1]))):
        if r['state'] == 'green': print(r['cell'], r['site'], r['fn'], '|', r['line'][:130])
else:
    c = collections.defaultdict(collections.Counter)
    for r in R: c[r['path']][r['state']] += 1
    for p in sorted(c): print(p, dict(c[p]))
for s in ('green', 'red', 'timeout'): print(f'RESULT {w}_{s}={sum(r["state"] == s for r in R)} count')
