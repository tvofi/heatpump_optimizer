#!/usr/bin/env python3
"""D13 k1 M1+M2 over a fetched window (fetch_window.py output).
  python3 m1m2.py window.json [--drop-pr N] [--reshape-pr N]
Verdict (brief M1): an issue comment or PR review whose first line (body trimmed,
as web-fix-wave.js parseVerdict) matches ^Fix review:\\s*(merge|blocked), ordered by
timestamp. STRICT = additionally matches web-fix-wave.js VERDICT_RE (full 40-hex head).
Key: the verdict word the PR's own comment/review delivers. Yield = share of PRs
with >=1 verdict whose first verdict is merge; rounds = verdicts per merged PR.
M2: merges with no parsable verdict by title type and author.
--reshape-pr N re-shapes PR N's first verdict out of the grammar (perturbation:
coverage must drop by one if N had exactly one verdict)."""
import json, re, sys, collections, statistics
LOOSE = re.compile(r'^Fix review:\s*(merge|blocked)')
STRICT = re.compile(r'^Fix review:\s+(?:(merge)\s+([0-9a-f]{40})|(blocked)\s+([0-9a-f]{40})(?:\s+([a-z][a-z0-9-]*)\s*:\s*(.+)|\s*:\s*(.+)|\s*))$')
import gzip, os
w = json.load(open(sys.argv[1]) if os.path.exists(sys.argv[1]) else gzip.open(sys.argv[1] + '.gz', 'rt')); args = sys.argv[2:]
reshape = int(args[args.index('--reshape-pr') + 1]) if '--reshape-pr' in args else None
def cls(t):
    m = re.match(r'^([a-z]+)(?:\([^)]*\))?!?:', t or '', re.I)
    return m.group(1).lower() if m else '(untyped)'
rows = []; outside = []; endpoint = collections.Counter()
for m in w['merges']:
    items = [(c['at'] or '', c['body'], 'comment', c['user']) for c in m['comments']] + [(r['at'] or '', r['body'], 'review', r['user']) for r in m['reviews']]
    items.sort(key=lambda x: x[0])
    vs = []
    for at, body, ep, user in items:
        first = (body or '').strip().split('\n')[0]
        if reshape == m['pr'] and not vs and LOOSE.match(first):
            first = 'Fix review — ' + first[len('Fix review:'):]
        if not re.match(r'^fix review', first, re.I): continue
        lm = LOOSE.match(first)
        if not lm: outside.append((m['pr'], ep, first[:80])); continue
        vs.append((lm.group(1), bool(STRICT.match(first)), ep, user)); endpoint[ep] += 1
    rows.append({'pr': m['pr'], 'cls': cls(m['title']), 'author': m['author'], 'v': vs, 'nc': m['n_comments'], 'nr': m['n_reviews']})
N = len(rows); withv = [r for r in rows if r['v']]
fy = sum(1 for r in withv if r['v'][0][0] == 'merge'); rounds = [len(r['v']) for r in withv]
print(f"RESULT window_merges={N} api_failures={len(w['api_failures'])} with_verdict={len(withv)} coverage={len(withv)}/{N}={len(withv)/N:.3f}")
print(f"RESULT first_pass_yield={fy}/{len(withv)}={fy/len(withv):.3f} rounds_mean={statistics.mean(rounds):.3f} rounds_max={max(rounds)} verdicts={sum(rounds)}")
print(f"RESULT verdict_endpoint={dict(endpoint)} strict_nonmatch={sum(1 for r in withv for v in r['v'] if not v[1])} outside_grammar={len(outside)}")
print(f"RESULT max_comments={max(r['nc'] for r in rows)} prs_over_100_comments={[r['pr'] for r in rows if r['nc']>100]} max_reviews={max(r['nr'] for r in rows)}")
byc = collections.defaultdict(lambda: [0, 0]); bya = collections.defaultdict(lambda: [0, 0])
for r in rows:
    byc[r['cls']][0] += 1; bya[r['author']][0] += 1
    if not r['v']: byc[r['cls']][1] += 1; bya[r['author']][1] += 1
print('COVERAGE_BY_CLASS (no-verdict/window):', ', '.join(f'{k} {v[1]}/{v[0]}' for k, v in sorted(byc.items(), key=lambda kv: -kv[1][1])))
print('COVERAGE_BY_AUTHOR (no-verdict/window):', ', '.join(f'{k} {v[1]}/{v[0]}' for k, v in sorted(bya.items(), key=lambda kv: -kv[1][1])))
emb = []
for m, r in zip(w['merges'], rows):
    if r['v']: continue
    if any(LOOSE.match(l.strip()) for c in m['comments'] + m['reviews'] for l in (c['body'] or '').strip().split('\n')[1:]): emb.append(m['pr'])
print(f"RESULT no_verdict_with_embedded_verdict_line={len(emb)} prs={sorted(emb)}")
for o in outside[:40]: print('OUTSIDE', o)
if '--dump' in args: json.dump(rows, open(args[args.index('--dump') + 1], 'w'))
