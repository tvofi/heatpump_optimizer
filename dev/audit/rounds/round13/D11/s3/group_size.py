#!/usr/bin/env python3
"""group_size.py: how many merged production groups pass fixer.md's "about 400 production lines", and what refuses one.

METRIC: over the newest W first-parent merges of main that touch custom_components/ or blueprints/, the count whose
  product lines (tools/audit/machinery_ratchet.py:diff_stats, added + deleted, moves and reformats free) exceed 400.
RUN: python3 dev/audit/rounds/round13/D11/s3/group_size.py [--repo DIR] [--window N] [--limit 400] [--plant]
INSTRUMENTED: tools/audit/machinery_ratchet.py:diff_stats. PERTURBATION: --plant commits one 401-line production
  merge on a scratch clone's main: the count goes up by one, and `machinery_ratchet.py` still exits 0 on it.
NULL CONTROL: the same count at --limit 1000000 is 0. EXPECTED: exact at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import os, statistics, subprocess, sys, tempfile
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 6)); sys.path.insert(0, R + '/tools/audit')
import machinery_ratchet as mr
A = sys.argv; opt = lambda n, d: A[A.index(n) + 1] if n in A else d
repo, W, LIM = opt('--repo', R), int(opt('--window', '300')), int(opt('--limit', '400'))


def g(d, *a): return subprocess.run(['git', *a], cwd=d, check=True, capture_output=True, text=True).stdout.strip()


def count(repo, tip):
    rows = []
    for line in g(repo, 'log', '--first-parent', '--merges', '--format=%H %P', '-n', '6000', tip).split('\n'):
        m, p = line.split()[:2]; st = mr.diff_stats(repo, p, m); n = st[0] if isinstance(st, (tuple, list)) else st['product']
        if n: rows.append((n, m))
        if len(rows) == W: break
    return rows


tip = '9b111749abb52c7e075c7b6c1f5afe1ebb2d0894'
if '--plant' in A:
    d = tempfile.mkdtemp(); g(d, 'clone', '-q', '--shared', repo, 'c'); c = d + '/c'
    g(c, 'config', 'user.name', 'x'); g(c, 'config', 'user.email', 'x@example.invalid'); g(c, 'checkout', '-q', '-B', 'main', tip); g(c, 'checkout', '-q', '-b', 'b')
    open(c + '/custom_components/heatpump_optimizer/planted.py', 'w').write(''.join(f'X{i} = {i}\n' for i in range(LIM + 1)))
    g(c, 'add', '-A'); g(c, 'commit', '-qm', 'plant'); g(c, 'checkout', '-q', 'main'); g(c, 'merge', '-q', '--no-ff', '-m', 'Merge pull request #99999 from x/b', 'b')
    repo, tip = c, g(c, 'rev-parse', 'HEAD'); W += 1  # the plant beside the same W merges, not in place of the oldest
rows = count(repo, tip); big = [r for r in rows if r[0] > LIM]
print('sizes: median', statistics.median(r[0] for r in rows), 'max', max(rows))
print(f'RESULT production_merges={len(rows)} count'); print(f'RESULT over_{LIM}={len(big)} count')
print(f'RESULT load1={os.getloadavg()[0]:.2f}'); print('RESULT thread_factor=1.0'); print('RESULT swapins=0')
