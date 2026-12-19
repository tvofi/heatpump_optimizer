import sys, json
sys.path.insert(0, 'tools/audit')
import text_ledger as tl
SP=sys.argv[1]
ids=[l.split('\t')[0] for l in open(SP+'/chunks/c7_units.tsv')]
files=sorted({i.split('#')[0] for i in ids})
out={}
for f in files:
    for uid,line,kind,t in tl.units_of(f, tl.read('.', f), 'D5'):
        out[uid]=(f,line,kind,t)
missing=[i for i in ids if i not in out]
print(len(ids), len(missing), missing[:5])
json.dump({i:out[i] for i in ids if i in out}, open(SP+'/tmp-c7/units.json','w'))
