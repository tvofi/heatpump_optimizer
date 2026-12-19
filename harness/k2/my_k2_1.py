#!/usr/bin/env python3
"""Verifier V2 (independent) for D13-k2-1.
Metric: among distinct (pr, comment/review id) items whose body's first non-empty line
starts 'Fix review: blocked <40hex>', count those whose next token (word before ':')
is not a string literal inside web-fix-wave.js's `const VERDICT_CLASSES = [ ... ]` block,
and those whose word is not in bus.sh MECHANICAL_CLASSES. Also: PRs where such a
block occurs at blocked-round >= 3 (distinct blocked heads), where bus.sh three_rounds
consults mechanical_block.
Usage: my_k2_1.py window.json web-fix-wave.js bus.sh [extra_word]"""
import json, re, sys, collections
W = json.load(open(sys.argv[1])); wave = open(sys.argv[2]).read(); bus = open(sys.argv[3]).read()
blk = wave.split('const VERDICT_CLASSES = [', 1)[1].split('\n]', 1)[0]
blk = '\n'.join(l.split('//')[0] for l in blk.splitlines())
taught = set(re.findall(r"'([a-z0-9-]+)'", blk))
if len(sys.argv) > 4: taught.add(sys.argv[4])
mech = set(re.search(r'^MECHANICAL_CLASSES="([^"]*)"', bus, re.M).group(1).split())
first = lambda b: next((l.strip() for l in (b or '').splitlines() if l.strip()), '')
rx = re.compile(r'^Fix review:\s+blocked\s+([0-9a-f]{40})\s+([a-z][a-z0-9-]*)\s*:')
rxb = re.compile(r'^Fix review:\s+blocked\b')
items = []; seen = set()
for n, p in W['prs'].items():
    if not p: continue
    for kind, lst, ts in (('c', p['comments'], 'created_at'), ('r', p['reviews'], 'submitted_at')):
        for c in lst:
            key = (n, kind, c['id'])
            if key in seen: continue
            seen.add(key)
            items.append((n, c.get(ts) or '', first(c['body']), (c.get('author') or '')))
items.sort(key=lambda x: (x[0], x[1]))
blocked = [i for i in items if rxb.match(i[2])]
nowords = [i for i in blocked if not rx.match(i[2])]
un = collections.Counter(); unmech = collections.Counter(); late = []; authors = collections.Counter()
heads = collections.defaultdict(list)
for n, t, l, a in blocked:
    authors[a] += 1
    m = rx.match(l)
    if not m: continue
    h, w = m.groups()
    if h not in heads[n]: heads[n].append(h)
    if w not in taught:
        un[w] += 1
        if len(heads[n]) >= 3: late.append((n, len(heads[n]), w))
    if w not in mech: unmech[w] += 1
print('taught', len(taught), 'mech', len(mech), 'mech_not_taught', sorted(mech - taught))
print('authors', dict(authors))
print('blocked_without_word', len(nowords), [i[2][:90] for i in nowords][:5])
for w, k in un.most_common(): print(f'  untaught {w} {k}')
print('untaught_at_round_ge3', late)
print(f'RESULT blocked={len(blocked)} untaught_verdicts={sum(un.values())} untaught_words={len(un)} late_round_untaught={len(late)}')
