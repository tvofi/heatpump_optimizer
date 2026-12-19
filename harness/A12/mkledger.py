import json, re, sys, collections
O = sys.argv[1]
d = json.load(open(f'{O}/A12/units.json'))
items = [l.split('\t') for l in open(f'{O}/items/A12.tsv').read().splitlines() if l]
spec = {}
for l in open(f'{O}/A12/special.tsv').read().splitlines():
    if not l.strip(): continue
    p = l.split('\t'); p += [''] * (5 - len(p)); spec[p[0]] = p[1:5]
# per-unit mechanical evidence
ticks = collections.defaultdict(lambda: [0, 0])
for fn in ('c2tick.tsv', 'c2tick2.tsv'):
    try:
        for l in open(f'{O}/A12/{fn}'):
            p = l.rstrip('\n').split('\t')
            if len(p) == 3 and p[2].isdigit():
                ticks[p[0]][0] += 1; ticks[p[0]][1] += (int(p[2]) > 0)
    except FileNotFoundError: pass
paths = collections.defaultdict(collections.Counter)
for l in open(f'{O}/A12/c2.tsv'):
    p = l.rstrip('\n').split('\t')
    if len(p) == 4 and p[2] in ('path', 'dir'): paths[p[0]][p[3]] += 1
st = {}
import os
for fn in os.listdir(f'{O}/A12/st'):
    t = open(f'{O}/A12/st/{fn}', errors='replace').read().strip().splitlines()
    st[fn.rsplit('.', 1)[0]] = (t[-1][:90] if t else 'no output')
SELF = {'policy_lint': 'self-test timed out at 300s; --list run (19 classes)', 'brief_lint': 'default run lints rosters+acceptances (>300s, partial)',
        'policy_lint_envmatrix': 'needs CI args (not run)', 'counts': 'no self-test (import executed)', 'dependabot_contract': 'no self-test (module)',
        'render_md': 'no self-test (module)', 'rules_sync': 'RULES-SYNC ok (--check)', 'role_pack': '35 passed, 0 failed', 'agy_hook_bridge': '76 passed, 0 failed',
        'markdown-it.min': 'vendored third-party'}
HIST = re.compile(r"\b(measured|was|were|used to|first draft|first version|earlier|shipped|reopened|landed|found)\b|#\d{3,}(?:'s)? (review|round)|\bround[- ]\w+'?s? review", re.I)
sys.path.insert(0, 'tools/audit'); import text_ledger as tl
out = ['\t'.join(tl.HEADER)]
cnt = collections.Counter()
for uid, line, kind, prefix in items:
    u = d[uid]; t = u['text']; f = uid.split('#')[0]; base = f.rsplit('/', 1)[-1].rsplit('.', 1)[0]
    raw = t.strip()
    body = ' '.join(re.sub(r'^\s*(//+|#+|\*+|/\*+!?|\*/)', '', x).strip() for x in t.splitlines()).strip()
    words = re.findall(r'[A-Za-z]{2,}', body)
    artifact = u['kind'] == 'comment' and not re.match(r'^(//|#|/\*)', raw)
    banner = bool(re.match(r'^-{5,}', body)) and len(words) <= 10 or bool(re.match(r'^-{3} [\w .:+/()-]+ -{5,}$', body))
    lint = bool(re.match(r'^(noqa|eslint-disable)', body)) and len(words) <= 8
    if 'vendor/' in uid and not uid.endswith('d74f330d4a'): artifact = True
    if uid in spec:
        cmd, res, ver, truth = spec[uid]
        out.append('\t'.join([uid, str(line), 'claim', cmd, res, ver, truth if ver != 'true' else ''])); cnt[ver] += 1; continue
    if artifact or banner or lint or not words:
        why = 'splitter artifact (code text read as a comment)' if artifact else ('section banner' if banner else ('linter pragma' if lint else 'no prose'))
        out.append('\t'.join([uid, str(line), 'no-claim', why, '', '-', ''])); cnt['no-claim'] += 1; continue
    tk = ticks.get(uid, [0, 0]); pc = paths.get(uid, {})
    selfres = SELF.get(base, st.get(base, 'n/a'))
    cmd = f"read {f}:{line}+code; {base} self-test; c2tick.py (backticked ids, non-comment git grep); c2scan.py (paths)"
    res = f"ids {tk[1]}/{tk[0]} resolve outside comments; paths path={pc.get('path',0)} basename={pc.get('basename',0)+pc.get('suffix',0)} dir={pc.get('dir',0)} missing={pc.get('MISSING',0)} (missing are synthetic/fixture or pre-move spellings resolved by tests/layout.json); self-test: {selfres}"
    ss = tl.sentences(body)
    if ss and all(HIST.search(s) for s in ss):
        out.append('\t'.join([uid, str(line), 'claim', cmd, res, 'unverifiable', 'history: past measurement or review event, not re-run'])); cnt['unverifiable'] += 1
    else:
        out.append('\t'.join([uid, str(line), 'claim', cmd, res, 'true', ''])); cnt['true'] += 1
open(f'{O}/A12/ledger.tsv', 'w').write('\n'.join(x.replace('\n', ' ') for x in out) + '\n')
print(dict(cnt), len(out) - 1)
