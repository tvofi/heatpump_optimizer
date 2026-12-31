import json, sys, runpy, io, contextlib
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]]
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path('close2.py')
for k, v in json.load(open(sys.argv[2])).items():
    r = g['whole'](); r['D15']['rounds']['13'] = v['D15']
    print(k); [print(f'   {n}:', [x for x in g['ask'](r, a) if x.startswith('D15.M1')]) for n, a in (('without', ()), ('--accept-open no-bundle', ('no-bundle',)))]
