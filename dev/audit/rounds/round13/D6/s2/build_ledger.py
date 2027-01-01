"""Build LEDGER.tsv: one row per unit of seat D6-s2, from evidence/, judgements.tsv and probemap.tsv.
Metric: rows per verdict. Run: PYTHONPATH=tests/hastub:tools/audit python3 dev/audit/rounds/round13/D6/s2/build_ledger.py UNITS.tsv
Expected: as the check line in REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64 cloud box.
Instrument: labels.py renders production's flow; evidence quotes are verified live by check.py.
"""
import collections, glob, os, re, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, 'tools/audit']
import unitmap as U, check as K
R = 'dev/audit/rounds/round13/D6/s2/'
tsv = lambda p: [l.rstrip('\n').split('\t') for l in open(p, encoding='utf-8') if l.strip()]
ext = re.compile(r'physic|market|judg|external|behaviour|claim|\bfact|figures|rationale|speculat|firmware|history|estimate|values|conclusion|usefulness|magnitude|requirement|risk|integration|hardware|slow-device|upstream|hassfest|diagnosis|polling|comment', re.I)
clean = lambda s: ' '.join(str(s).replace('\t', ' ').split())

def main():
    units = tsv(sys.argv[1]); paths = {i: p for i, p, _ in U.string_units()}; full = {i: t for i, _, t in U.string_units()}
    ev = {}
    for f in sorted(glob.glob(D + '/evidence/b*.tsv')):
        for r in K.rows(f): ev[r[0]] = (*r[1:], os.path.basename(f))
    judge = {r[0]: r[1:] for r in tsv(D + '/judgements.tsv')}
    probes = {r[0]: r[1:] for r in tsv(D + '/probemap.tsv')} if os.path.exists(D + '/probemap.tsv') else {}
    # a text's evidence row is keyed by the first unit that carries the text
    first = {}
    for i, p, t in U.string_units():
        first.setdefault((U.is_label(p), t), []).append(i.split('#')[1])
    rendered = set(open(D + '/rendered.txt', encoding='utf-8').read().split('\n')) if os.path.exists(D + '/rendered.txt') else set()
    fig = {r[0]: r[1:] for r in tsv(D + '/figures.tsv')} if os.path.exists(D + '/figures.tsv') else {}
    out = []; miss = []; cnt = collections.Counter()
    for uid, line, kind, text in units:
        path, h = uid.split('#'); p = paths.get(uid); key = None
        if p is not None:
            key = next((k for k in first[(U.is_label(p), full[uid])] if k in ev), None)
        else:
            b = path.split('/')[-1]; cand = f'{b}#{h}'; base = f"{b}#{h.split('.')[0]}"
            key = cand if cand in ev else base if base in ev else None
        loc = '/'.join(p) if p else None
        per = probes.get(f'{key}@{loc}') if loc else None
        if kind == 'file' or path in fig and key is None:
            r = fig.get(path)
            if r is None: miss.append(uid); continue
            row = ('claim', r[0], r[1], r[2], r[3] if len(r) > 3 else '')
        elif key is None:
            if loc and loc in rendered:
                row = ('claim', f'PYTHONPATH=tests/hastub python3 {R}labels.py', f'{loc}: label of an element production renders', 'true', '')
            else: miss.append(uid + ' ' + str(loc)); continue
        else:
            v, ref, q, why, f = ev[key]
            cmd = f'python3 {R}check.py {R}evidence/{f} --unit {key}'; res = f'live: {ref}: {q}'; truth = ''
            pr = per or probes.get(key)
            if key in judge and judge[key][0] == 'no-claim': row = ('no-claim', '', judge[key][1], '-', '')
            elif v == 'nocode' and key in judge: row = ('claim', judge[key][2] if len(judge[key]) > 2 else cmd, judge[key][1], judge[key][0], judge[key][1] if judge[key][0] != 'true' else '')
            elif v == 'nocode' and not pr:
                if ext.search(why): row = ('claim', cmd, 'no deciding code: ' + why, 'unverifiable', 'external: ' + why)
                else: row = ('no-claim', '', why, '-', '')
            else:
                verdict = {'agree': 'true', 'contradict': 'false', 'partial': 'unverifiable'}.get(v, 'unverifiable')
                if verdict != 'true': truth = why
                if key in judge: verdict, truth = judge[key][0], judge[key][1]
                if pr: verdict, cmd, res = pr[0], pr[1] if pr[1].startswith(('git ', 'HPO_', 'WebSearch', 'WebFetch')) else f'PYTHONPATH=tests/hastub:tools/audit python3 {R}{pr[1]}', pr[2]; truth = pr[3] if len(pr) > 3 and pr[3] else (truth or why if verdict != 'true' else truth)
                row = ('claim', cmd, res, verdict, truth)
        out.append((uid, line, *map(clean, row))); cnt[(path.split('/')[-1] if row[3] in ('false', 'stale') else '*', row[3])] += 1
    with open(D + '/LEDGER.tsv', 'w', encoding='utf-8') as f:
        f.write('unit\tline\tkind\tcommand\tresult\tverdict\ttruth\n')
        for r in out: f.write('\t'.join(r) + '\n')
    for m in miss[:400 if '-v' in sys.argv else 12]: print('unplaced', m)
    for k, n in sorted(cnt.items()): print('RESULT', *k, n)
    print('RESULT rows=%d unplaced=%d count' % (len(out), len(miss)))

if __name__ == '__main__': main()
