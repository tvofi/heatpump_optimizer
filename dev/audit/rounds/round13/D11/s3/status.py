#!/usr/bin/env python3
"""status.py: where the runs stand (rows per results file, jobs cleared, survivors so far). No RESULT line; a progress print.
RUN: python3 dev/audit/rounds/round13/D11/s3/status.py"""
import collections, json, os
H = os.path.dirname(os.path.abspath(__file__)); J = lambda f: [json.loads(l) for l in open(os.path.join(H, f))] if os.path.exists(os.path.join(H, f)) else []
S = J('results_sites.jsonl'); print('sites', collections.Counter(r['state'] for r in S), 'executed greens', sum(r['state'] == 'green' and not r.get('via') for r in S))
E = J('results_jobs_entities.jsonl'); print('jobs', collections.Counter((r['cell'].split()[0], r.get('state')) for r in E)); print([r['cell'] for r in E if r.get('state') == 'undetected'])
O = J('results_orphans.jsonl'); B = {r['cell'][7:]: r['rc'] for r in O if r['cell'].startswith('base @')}; print('orphans', len(O), 'differs', [r['cell'] for r in O if r['rc'] != B.get(r['cell'].split(' @ ')[1], r['rc'])]); print('load', os.getloadavg())
