"""usage: close_whole.py <tree> <out.json>: round_open and run() over the whole ledger the driver wrote, every dimension."""
import json, sys, runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path('close2.py')
c = g['c']
for k, v in json.load(open(sys.argv[2])).items():
    if 'error' in v: print(k, v); continue
    r = json.loads(json.dumps(g['led']))
    for d, e in v.items(): r[d]['rounds']['13'] = e
    print(k, '| dimensions written', len(v), '| open:', g['ask'](r, ()))
    for m in r['D15']['steps'][:1]:
        q = json.loads(json.dumps(r)); q['D15']['rounds']['13']['coverage'][m]['examined'] = 1; print('   control, one D15 step cut to 1:', g['ask'](q, ()))
