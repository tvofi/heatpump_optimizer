import sys, subprocess, re, os
T = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(T)
W = os.path.join(S, 'wt')
PY = f'PYTHONPATH=tests/hastub:. python3 {T}'
chunk = [l.rstrip('\n').split('\t') for l in open(os.path.join(S, 'ledger', 'c_en_01'))]
paths = [l.rstrip('\n').split('\t', 3) for l in open(os.path.join(T, 'chunk_paths.tsv'))]
V = {}
for l in open(os.path.join(T, 'v.txt')):
    if l.startswith('#') or not l.strip(): continue
    i, k, v, t = l.rstrip('\n').split('|', 3)
    V[int(i)] = (k, v, t)
G = dict(l.rstrip('\n').split('|', 1) for l in open(os.path.join(T, 'g.txt')) if l.strip())
labels = {}
for l in open(os.path.join(T, 'labels.out')):
    p = l.rstrip('\n').split('\t')
    if len(p) == 3: labels[int(p[0])] = p[2]
AS_CMD = "grep -n 'choice = user_input.pop(CONF_AFTER_SAVE, AFTER_SAVE_MENU)' custom_components/heatpump_optimizer/config_flow.py"
UNIT_RE = re.compile(r"\(([^()]*(?:°C|kW|kWh|min|L|K|Hz|m²|%)[^()]*)\)\s*$")
bytext = {}
cache = {}
def run(cmd):
    if cmd not in cache:
        r = subprocess.run(cmd, shell=True, cwd=W, capture_output=True, text=True, timeout=120)
        out = (r.stdout + r.stderr).strip().splitlines()
        out = [o for o in out if o.strip()]
        s = ' / '.join(x.strip() for x in out[:3])
        s = re.sub(r'\s+', ' ', s.replace('\t', ' '))[:220]
        cache[cmd] = s or '(no output)'
    return cache[cmd]
def cmd_of(k, idx):
    if k == 'L': return f'{PY}/labels.py --only {idx}'
    if k == 'AS': return AS_CMD
    if k.startswith('R:'):
        _, st, key = k.split(':'); return f'{PY}/chk.py reg {st} {key}'
    if k.startswith('X:'): return f'{PY}/chk.py {k[2:]}'
    if k.startswith('G:'): return G[k[2:]]
    raise KeyError(k)
rows = []; unassigned = []
for (uid, line, kind, text), (idx, h, path, t2) in zip(chunk, paths):
    idx = int(idx); assert " ".join(t2.split()).startswith(" ".join(text.split())), idx; text = t2
    last = path.split('.')[-1]; parts = path.split('.')
    spec = V.get(idx)
    if spec is None and text in bytext: spec = bytext[text]
    if spec is None:
        if last == 'title' or last == 'name' or (len(parts) >= 2 and parts[-2] == 'data'):
            if parts[-2] == 'data' and ('(optional)' in text or UNIT_RE.search(text)) and idx in labels:
                spec = ('L', 'true', '')
            else:
                spec = ('n', '-', '')
        elif last == 'after_save':
            spec = ('AS', 'true', '')
        else:
            unassigned.append((idx, path, text)); spec = ('n', '-', '')
    if spec[0] != 'n': bytext.setdefault(text, spec)
    k, v, t = spec
    if k == 'n':
        rows.append([uid, line, 'no-claim', '', '', '-', ''])
    else:
        c = cmd_of(k, idx)
        rows.append([uid, line, 'claim', c, run(c), v, t])
with open(os.path.join(S, 'ledger', 'rows_c_en_01.tsv'), 'w') as f:
    for r in rows: f.write('\t'.join(x.replace('\t', ' ').replace('\n', ' ') for x in r) + '\n')
from collections import Counter
print('rows', len(rows), Counter(r[5] for r in rows), 'claims', sum(r[2] == 'claim' for r in rows))
for u in unassigned: print('UNASSIGNED', *u, sep='\t')
