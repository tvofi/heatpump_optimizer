"""Build rows_c_de_01.tsv from map.json + assign.txt, executing every row's q.py command from the export root."""
import json, shlex, subprocess, sys, os, re
D = os.path.dirname(os.path.abspath(__file__)) + '/'
SP = os.path.dirname(D.rstrip('/')) + '/'
m = json.load(open(D + 'map.json'))
assign = {}
for ln in open(D + 'assign.txt', encoding='utf-8'):
    if not ln.strip() or ln.startswith('#'): continue
    body = ln.rstrip('\n').rstrip()
    body = body[:-1].rstrip() if body.endswith(' |') else body
    parts = [p.strip() for p in body.split(' | ')]
    while len(parts) < 4: parts.append('')
    spec, args, verdict, truth = parts[0], parts[1], parts[2], ' | '.join(parts[3:]).strip()
    if args in ('| -', '-', '|') or (args.startswith('|') and verdict == ''): args, verdict, truth = '', '-', ''
    for s in spec.split(','):
        s = s.strip()
        if '-' in s:
            a, b = map(int, s.split('-')); idx = range(a, b + 1)
        else: idx = [int(s)]
        for i in idx:
            if '-' in s and m[i]['auto']: continue
            if i in assign and assign[i] != (args, verdict, truth): print('DUP', i, file=sys.stderr)
            assign[i] = (args, verdict, truth)
missing = [i for i, o in enumerate(m) if not o['auto'] and i not in assign]
if missing:
    print('MISSING', len(missing), missing[:80]); 
    if '--force' not in sys.argv: sys.exit(1)
cache = {}
rows = []
for i, o in enumerate(m):
    p = o['path'].split('/')
    F = p[-1] if p[-2] in ('data_description', 'data') or p[0] != 'options' else p[-1]
    if p[0] == 'services' and len(p) > 3: F = p[3]
    S = p[2] if p[0] == 'options' and p[1] == 'step' else ''
    if o['auto'] and i not in assign:
        rows.append([o['uid'], o['line'], 'no-claim', '', '', '-', '']); continue
    args, verdict, truth = assign.get(i, ('', 'unverifiable', 'not reached: time'))
    if verdict == '-':
        rows.append([o['uid'], o['line'], 'no-claim', '', '', '-', '']); continue
    args = args.replace('{F}', F).replace('{S}', S).replace('{P}', o['path']).replace('{I}', p[1]).replace('{V}', p[-1])
    cmd = ('PYTHONPATH=tests/hastub ' + args) if args.startswith('python3 ') else 'python3 ../tmp_c_de_01/q.py ' + args
    if cmd not in cache:
        argv = shlex.split(args) if args.startswith('python3 ') else ['python3', D + 'q.py'] + shlex.split(args)
        r = subprocess.run(argv, capture_output=True, text=True, cwd=SP + 'wt', env={**os.environ, 'PYTHONPATH': 'tests/hastub'})
        out = r.stdout + r.stderr[-200:]
        if 'RESULT' in out: out = ' '.join(l for l in out.splitlines() if l.startswith('RESULT'))
        cache[cmd] = re.sub(r'\s+', ' ', out.strip())[:240]
    res = cache[cmd].replace('\t', ' ')
    rows.append([o['uid'], o['line'], 'claim', cmd.replace('\t', ' '), res, verdict, truth.replace('\t', ' ') if verdict != 'true' else ''])
with open(SP + 'ledger/rows_c_de_01.tsv', 'w', encoding='utf-8') as f:
    for r in rows: f.write('\t'.join(r) + '\n')
import collections
print('rows', len(rows), collections.Counter(r[5] for r in rows))
bad = [r for r in rows if r[2] == 'claim' and ('ABSENT' in r[4] or 'matches=0' in r[4] or 'readers 0' in r[4] or 'literal_hits=0' in r[4] or 'Traceback' in r[4] or 'hits=0' in r[4]) and r[5] == 'true']
for r in bad: print('SUSPECT', m[[x['uid'] for x in m].index(r[0])]['path'], r[3][28:], '=>', r[4][:120])
