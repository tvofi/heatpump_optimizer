import json,glob,os,re
def walk(o):
    if isinstance(o,dict):
        yield o
        for v in o.values(): yield from walk(v)
    elif isinstance(o,list):
        for v in o: yield from walk(v)
d=json.load(open('dev/audit/harnesses/r11_honest_starts_runs_mutants.json'))
rows=[x for x in walk(d) if 'old' in x or 'find' in x]
print('mutant rows',len(rows),'keys',sorted(rows[0]) if rows else (list(d)[:5] if isinstance(d,dict) else d[:1]))
stale=0
for x in rows:
    o=x.get('old') or x.get('find'); f=x.get('file') or x.get('path') or 'optimizer.py'
    c=[f, 'custom_components/heatpump_optimizer/'+f]
    p=next((q for q in c if os.path.exists(q)),None)
    if not p or (o if isinstance(o,str) else '\n'.join(o)) not in open(p).read(): stale+=1; print(' stale',f,str(o)[:90])
print('stale',stale)
for h in ('0591842e','559948e7','a19377ba','18acf7e6','78bb1ce3','39de6bac','27302fcc'):
    print(h,[q[len('tests/mutation_ledger/'):] for q in glob.glob('tests/mutation_ledger/**/*'+h+'*',recursive=True)])
