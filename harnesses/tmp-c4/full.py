import sys, json
SP='/tmp/claude-0/-home-user-heatpump-optimizer/bc152de2-d7fa-5c5a-8ed8-97cd8b2e7127/scratchpad'
WT=SP+'/wt'
sys.path.insert(0, WT+'/tools/audit')
import text_ledger as tl
ids=[l.split('\t')[0] for l in open(SP+'/chunks/c4_units.tsv')]
files=sorted({i.split('#')[0] for i in ids})
want=set(ids); got={}
for f in files:
    for uid,line,kind,t in tl.units_of(f, tl.read(WT,f), 'D5'):
        if uid in want: got[uid]=(f,line,kind,t)
print(len(got), len(want), file=sys.stderr)
json.dump({u:got[u] for u in ids if u in got}, open(SP+'/tmp-c4/full.json','w'))
