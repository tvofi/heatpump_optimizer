"""Verifier harness for D13-s1-01/-02/-03 (round 13), written apart from the finder's measure.mjs.
RUN (from $HOME/audit-r13-D13-s1): python3 -I <this file> [--pulls created.json]
Reads the finder's committed window.json as DATA (commits, posted verdict first lines, numbered ref verdicts); no production
code imported, own regex and own definitions:
 01  an 'unposted block' is a ref verdict `blocked <head>` where NO posted line of that PR (any verdict word) names the head;
     strict = also committed after the PR's first posted-able time (PR created_at) and before merge.
     yield_joined = PRs whose earliest verdict over posted + unposted is merge. Archive/live duplicates collapse on the head.
 02  merged PRs of window.carried whose number is absent from the PR list each first-parent commit maps to; split by whether
     the commit subject names the PR, and by whether any posted verdict exists.
 03  consecutive posted verdicts of a PR with the same first line, by seconds between them and by text digest.
Counts only; contention-immune. Baseline 9b111749."""
import json, re, sys, collections, statistics, datetime as dt, os, time
W = json.load(open('dev/audit/rounds/round13/D13/s1/window.json'))
created = json.load(open(sys.argv[sys.argv.index('--pulls') + 1])) if '--pulls' in sys.argv else {}
T = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
V = re.compile(r'^Fix review:\s+(merge|blocked)\s+([0-9a-f]{40})\b')
R = lambda k, v: print(f'RESULT {k}={v}')
by = {p['pr']: p for p in W['prs']}
inwin = []
for c in W['commits']:
    if c['pulls'] and c['pulls'][0] not in inwin: inwin.append(c['pulls'][0])
R('merges', len(inwin))
def posted(p):
    return sorted((T(v['at']), *V.match(v['first']).groups()) for v in p['verdicts'] if v['line'] == 1 and V.match(v['first']))
def unposted(p, strict):
    seen = {h for _, _, h in posted(p)}; out = {}
    for r in W['refs']:
        if r['pr'] != p['pr']: continue
        m = V.match(r['first'].strip()); t = T(r['at'])
        if not m or m[2] in seen or t > T(p['merged_at']): continue
        if strict and p['pr'] in created and t < T(created[p['pr']]): continue
        k = (m[1], m[2]); out[k] = min(t, out.get(k, t))
    return sorted((t, w, h) for (w, h), t in out.items())
cov = [n for n in inwin if posted(by[n])]
base = sum(posted(by[n])[0][1] == 'merge' for n in cov)
R('01_posted_yield', f'{base}/{len(cov)}={base/len(cov):.3f}')
for strict in (False, True):
    tag = 'strict' if strict else 'all'
    U = {n: unposted(by[n], strict) for n in cov}
    j = sum(sorted(posted(by[n]) + U[n])[0][1] == 'merge' for n in cov)
    fl = [n for n in cov if posted(by[n])[0][1] == 'merge' and any(w == 'blocked' and t < posted(by[n])[0][0] for t, w, _ in U[n])]
    anyb = [n for n in cov if any(w == 'blocked' for _, w, _ in posted(by[n]) + U[n])]
    R(f'01_{tag}_yield_joined', f'{j}/{len(cov)}={j/len(cov):.3f}'); R(f'01_{tag}_flipped', len(fl))
    R(f'01_{tag}_unposted_blocks', sum(w == 'blocked' for u in U.values() for _, w, _ in u))
    R(f'01_{tag}_never_blocked_yield', f'{len(cov)-len(anyb)}/{len(cov)}={1-len(anyb)/len(cov):.3f}')
R('01_posted_never_blocked_yield', sum(all(w == 'merge' for _, w, _ in posted(by[n])) for n in cov))
# leave-one-out over merge days
days = collections.defaultdict(list)
for n in cov: days[by[n]['merged_at'][:10]].append(n)
U = {n: unposted(by[n], True) for n in cov}
def gap(ns): return sum((posted(by[n])[0][1] == 'merge') - (sorted(posted(by[n]) + U[n])[0][1] == 'merge') for n in ns) / len(ns)
loo = [gap([n for n in cov if n not in d]) for d in days.values()]
R('01_gap_loo_days', f'full={gap(cov):.3f} min={min(loo):.3f} max={max(loo):.3f} over {len(loo)} days')
# 02
car = [p for p in W['carried'] if p['pr'] not in inwin]
subj = ' '.join(c['subject'] for c in W['commits']); multi = {x for c in W['commits'] for x in c['pulls']}
R('02_carried', len(car)); R('02_named_by_any_pulls_row', sum(p['pr'] in multi for p in car))
R('02_named_in_a_subject', [p['pr'] for p in car if '#' + p['pr'] in subj])
fp = {c['sha']: (c['pulls'], c['subject'][:60]) for c in W['commits']}
for p in car: print('  ', p['pr'], p['ref'], 'first-parent->' + str(fp[p['merge_commit_sha']]) if p['merge_commit_sha'] in fp else 'not-first-parent', [w for _, w, _ in posted(p)], p['approvals'], p['merged_at'])
R('02_no_verdict', sum(not posted(p) for p in car)); R('02_last_blocked', [p['pr'] for p in car if posted(p) and posted(p)[-1][1] == 'blocked'])
a = cov + [p['pr'] for p in car if posted(p)]; B = {**by, **{p['pr']: p for p in car}}
R('02_yield_with_carried', f"{sum(posted(B[n])[0][1]=='merge' for n in a)}/{len(a)}={sum(posted(B[n])[0][1]=='merge' for n in a)/len(a):.3f}")
# 03
dup = []; near = []
for n in inwin:
    v = sorted((x for x in by[n]['verdicts'] if x['line'] == 1 and V.match(x['first'])), key=lambda x: T(x['at']))
    for a_, b_ in zip(v, v[1:]):
        if V.match(a_['first']).groups() == V.match(b_['first']).groups():
            s = (T(b_['at']) - T(a_['at'])).total_seconds()
            (dup if (a_['first'], a_['text']) == (b_['first'], b_['text']) else near).append((n, s, a_['who'], b_['who'], bool(a_['nonce']), bool(b_['nonce'])))
R('03_same_verdict_same_head_pairs', len(dup) + len(near)); R('03_identical_text', len(dup)); R('03_different_text', len(near))
R('03_seconds', sorted(int(d[1]) for d in dup)); R('03_different_seconds', sorted(int(d[1]) for d in near))
R('03_posters', dict(collections.Counter((d[2], d[3]) for d in dup))); R('03_nonce_pairs', dict(collections.Counter((d[4], d[5]) for d in dup)))
R('03_by_day', dict(collections.Counter(by[d[0]]['merged_at'][:10] for d in dup)))
d2 = {d[0] for d in dup}
one = lambda drop: sum((len(posted(by[n])) - (drop and sum(x[0] == n for x in dup))) == 1 for n in cov)
R('03_one_round', f'{one(False)}->{one(True)} of {len(cov)}')
R('load1', f'{os.getloadavg()[0]:.2f}'); R('thread_factor', f'{time.process_time()/time.thread_time():.3f}')
