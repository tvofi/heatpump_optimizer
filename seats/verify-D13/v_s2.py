"""Verifier harness for D13-s2-01/-02 (round 13), written apart from pre_verdicts.py; no production code imported except
review_strength's class lists, parsed as text. RUN (audit-r13-D13-s2): python3 -I <this> <bus repo> <window.jsonl>
 01 published: every ref under probe/pre-* (live + archive/), any top-level *.md whose FIRST line is `Fix review: blocked <40hex>`,
    committed in [v11.0.0, baseline]. Unit: distinct blocked HEADS (the finder's unit is (head, class)), so one head is one round.
    seen: heads named `blocked` in any comment/review line of a merged PR (any line, not only the first), or in the message/files
    of a review/* ref. landed: ancestor of the baseline.  By file name and by day.
 02 class words on review/* blocks, by word, over real / bookkeeping."""
import subprocess, sys, re, json, collections, os, time, datetime as dt
bus, snap = sys.argv[1:3]; BASE = '9b111749abb52c7e075c7b6c1f5afe1ebb2d0894'
g = lambda *a, i=None: subprocess.run(['git', '-C', bus, *a], input=i, capture_output=True, text=True, errors='replace').stdout
T = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
lo, hi = T(g('log', '-1', '--format=%cI', 'v11.0.0').strip() or '2026-12-21T15:14:23Z'), T(g('log', '-1', '--format=%cI', BASE).strip())
B = re.compile(r'^Fix review:\s*(merge|blocked)\s+([0-9a-f]{40})(?:\s+([^\s:]+)\s*:)?')
R = lambda k, v: print(f'RESULT {k}={v}')
refs = [l.split('\t') for l in g('for-each-ref', '--format=%(refname)\t%(objectname)').splitlines()]
def rows(pat):
    sel = [(r, s) for r, s in refs if re.search(pat, r)]; seen = set(); out = []
    for r, s in sel:
        meta = g('log', '-1', '--format=%H%x09%cI%x09%s', s).rstrip('\n').split('\t', 2)
        if len(meta) < 3 or meta[0] in seen: continue
        seen.add(meta[0]); t = T(meta[1])
        if not lo <= t <= hi: continue
        texts = [('message', re.sub(r'^verdict: #\d+ ', '', meta[2]))]
        for f in g('ls-tree', '--name-only', meta[0]).splitlines():
            if f.lower().endswith('.md') and re.match(r'(verdict|result|draft|review)', f.lower()): texts.append((f, g('show', f'{meta[0]}:{f}').strip()))
        for f, x in texts:
            m = B.match(x)
            if m: out.append((t, r, f, m[1], m[2], m[3]))
    return len(sel), out
n, pre = rows(r'/probe/pre-'); nr, rev = rows(r'/review/')
R('pre_refs', n); R('review_refs', nr)
posted = set(); merged = 0
for l in open(snap):
    r = json.loads(l)
    if r['key'].startswith('p:'):
        merged += 1
        for c in r['comments'] + r['reviews']:
            for line in (c['body'] or '').splitlines():
                m = B.match(line.strip())
                if m and m[1] == 'blocked': posted.add(m[2])
busb = {h for _, _, _, w, h, _ in rev if w == 'blocked'}
R('merged_prs', merged); R('posted_blocked_heads', len(posted)); R('review_ref_blocked_heads', len(busb))
blk = {}
for t, r, f, w, h, c in sorted(pre):
    if w == 'blocked': blk.setdefault(h, (t, r, f, c))
un = {h: v for h, v in blk.items() if h not in posted and h not in busb}
land = [h for h in un if subprocess.run(['git', '-C', bus, 'merge-base', '--is-ancestor', h, BASE], capture_output=True).returncode == 0]
R('01_pre_blocked_heads', len(blk)); R('01_unseen_heads', len(un)); R('01_unseen_landed', len(land))
R('01_unseen_by_file', dict(collections.Counter(v[2] for v in un.values())))
d = collections.Counter(str(v[0].date()) for v in un.values()); R('01_by_day', dict(sorted(d.items())))
R('01_unseen_without_top_day', len(un) - max(d.values()))
num = [h for h, v in un.items() if re.search(r'/pre-\d{4}-', v[1])]; R('01_unseen_on_PR_numbered_ref', len(num)); R('01_unseen_on_topic_ref', len(un) - len(num))
last = max(t for t, _, _, w, h, _ in rev if w == 'blocked'); R('01_last_review_ref_block', last); R('01_unseen_after_it', sum(v[0] > last for v in un.values()))
R('01_same_heads_later_merge_verdict_on_pre', len({h for _, _, _, w, h, _ in pre if w == 'merge'} & set(un)))
c = collections.Counter((x or '(none)') for h, x in {(h, x) for _, _, _, w, h, x in rev if w == 'blocked'}); R('02_review_ref_block_words', dict(c.most_common()))
c = collections.Counter((v[3] or '(none)') for v in un.values()); R('02_pre_unseen_words', dict(c.most_common()))
src = open('tools/audit/seat/review_strength.py').read()
for k in ('REAL_CATCH', 'REAL_EXTRA'): m = re.search(rf'^{k}\s*=.*?[}})]$', src, re.M | re.S); print(k, m and re.sub(r'\s+', ' ', m[0])[:500])
R('load1', f'{os.getloadavg()[0]:.2f}'); R('thread_factor', f'{time.process_time()/time.thread_time():.3f}')
