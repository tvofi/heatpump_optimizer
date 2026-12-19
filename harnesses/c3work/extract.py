import sys, json
sys.path.insert(0, 'wt/tools/audit')
import text_ledger as tl
ids = [l.split('\t') for l in open('chunks/c3_units.tsv').read().splitlines()]
files = sorted({i[0].split('#')[0] for i in ids})
full = {}
for f in files:
    for uid, line, kind, t in tl.units_of(f, tl.read('wt', f), 'D5'):
        full[uid] = (f, line, kind, t)
out = []
miss = 0
for row in ids:
    if row[0] not in full: miss += 1; print('MISS', row[0]); continue
    f, line, kind, t = full[row[0]]
    out.append(dict(id=row[0], file=f, line=line, kind=kind, text=t))
json.dump(out, open('c3work/units.json','w'))
print(len(out), miss)
