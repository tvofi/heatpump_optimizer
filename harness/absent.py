import json, pathlib, sys
exp, repo = map(pathlib.Path, sys.argv[1:3]); sys.path.insert(0, str(repo/'tools/audit')); import text_ledger as t
sc = json.loads((repo/'dev/audit/config/scopes.json').read_text()); n = 0
for d in ('D5', 'D6'):
    for k in sc[d]['seats']:
        m = [f for f in t.seat_files(f'{d}-{k}', str(repo), 'HEAD') if not (exp/f).exists()]; n += len(m)
        if m: print(d, k, 'cells absent from the export', len(m), m[:3])
print('absent in all', n)
