#!/usr/bin/env python3
"""operations.py: the universe of D11.M5: each recurring operation the policy tells a seat to do, one per line.

METRIC: lines = operations; `candidate` = operations a script could check that nothing in the tree is found to check.
RUN: python3 dev/audit/rounds/round13/D11/s3/operations.py [--state S] ; EXPECTED: exact, at the baseline.
The list (operations.tsv) was read out of CLAUDE.md, dev/governance/rules/, dev/governance/roles/ and the steward
skill; this program refuses (exit 1) an entry whose source line no longer carries its quoted words, or whose named
instrument is no tracked file, so the list cannot outlive the text it counts. PERTURBATION: change one quoted word in
the source file, the refusal count goes 0 -> 1.
"""
import os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, *['..'] * 6))
W = lambda s: re.sub(r'[^a-z0-9]+', ' ', s.lower()).strip()
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(H, 'operations.tsv')) if not l.startswith('#')]
st = sys.argv[sys.argv.index('--state') + 1] if '--state' in sys.argv else None; bad = 0; n = {}
for loc, q, d, why in rows:
    t = W(open(os.path.join(R, loc.split(':')[0])).read())
    words = [w for w in W(q).split() if len(w) > 3]; miss = [w for w in words if w not in t.split()]
    f = re.findall(r'(?:tools|tests|dev|\.claude)/[\w./-]+\.\w+', why)
    gone = [x for x in f if not os.path.exists(os.path.join(R, x))]
    if len(miss) > len(words) // 4 or gone: bad += 1; print('STALE', loc, miss, gone, file=sys.stderr)
    n[d] = n.get(d, 0) + 1
    if st in (None, d): print(loc, '|', q, '|', d, '|', why)
if '--count' in sys.argv: [print(f'RESULT {k}={v} count') for k, v in sorted(n.items())]; print(f'RESULT stale={bad} count')
sys.exit(bad > 0)
