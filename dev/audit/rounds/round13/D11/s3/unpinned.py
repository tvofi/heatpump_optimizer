#!/usr/bin/env python3
"""unpinned.py: refusal statements of governance programs that no CI control misses when they are emptied.

METRIC: unpinned = survivors of perturb.py (the program's own self-test stays as it was) less those tier2.py shows another
  self-test step holds. Key: each control's exit status (and failing checks), over the program with that one statement emptied.
RUN: $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/unpinned.py [--list] [--by]   reads results_sites.jsonl, results_tier2.jsonl
RE-TAKE one cell: perturb.py --clones DIR --site PATH:LINE:COL prints its row (green = unpinned by its own control).
INSTRUMENTED: each listed statement. PERTURBATION: a self-test arm that drives the refusal turns its row red: unpinned goes down by one.
NULL CONTROL: results_null.jsonl, the same controls over a comment-only edit, all green but always-fails.sh (meant to fail).
"""
import collections, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: [json.loads(l) for l in open(os.path.join(H, f))] if os.path.exists(os.path.join(H, f)) else []
S = {r['cell']: r for r in J('results_sites.jsonl')}; T = {r['cell']: r for r in J('results_tier2.jsonl')}
green = {c for c, r in S.items() if r['state'] == 'green'}; base = {k[7:]: r['rc'] for k, r in T.items() if k.startswith('base @')}
held = {k.split(' @ ')[0] for k, r in T.items() if k.split(' @ ')[0] in green and r['rc'] != base.get(k.split(' @ ')[1])}
# a program whose emptied group differs at a step, but whose survivors are not yet run there one by one, is open, not unpinned
opened = {k.split(' [')[0] for k, r in T.items() if ' [' in k and not k.startswith('GROUP') and r['rc'] != base.get(k.split(' @ ')[1]) and not all(f"{c} @ {k.split(' @ ')[1]}" in T for c in green if c.startswith(k.split(' [')[0] + ':'))}
un = {c for c in green - held if c.split(':')[0] not in opened}; op = {c for c in green - held if c.split(':')[0] in opened}
if '--list' in sys.argv: [print(c, S[c]['site'], S[c]['fn'], '|', S[c]['line'][:140]) for c in sorted(un)]
by = collections.Counter(c.split(':')[0] for c in un); tot = collections.Counter(c.split(':')[0] for c in S)
if '--by' in sys.argv: [print(f'{n:4d} of {tot[p]:4d} {p}') for p, n in by.most_common()]
never = sum(S[c].get('via') == 'unreached' for c in un)
for k, v in dict(decided=len(S), missed_by_own=len(green), held_elsewhere=len(held), open=len(op), unpinned=len(un), unpinned_never_executed=never, programs_with_one=len(by)).items(): print(f'RESULT {k}={v} count')
