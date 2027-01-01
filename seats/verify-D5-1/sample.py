"""Draws 30 rows (random.Random(13).sample over the `true` rows in file order) from each ledger. Run: python3 sample.py <tree>"""
import csv,random,sys,json
sys.path.insert(0,sys.argv[1]+'/tools/audit'); import text_ledger as T
for k,dim in(('M3','D6'),('M4','D5')):
    R=[r.split('\t') for r in open(f'{sys.argv[1]}/dev/audit/rounds/round13/D5/s1/LEDGER_{k}.tsv').read().split('\n')[1:] if r]
    S=random.Random(13).sample([r for r in R if r[5]=='true'],30)
    for i,r in enumerate(S,1):
        p=r[0].split('#')[0]; u={x[0]:x for x in T.units_of(p,open(sys.argv[1]+'/'+p).read(),dim)}[r[0]]
        ch=r[3].split('truth.py: ',1)[-1]
        print(f"\n@@ {k}-{i} {r[0]} L{r[1]}\nTEXT: {' '.join(u[3].split())[:1800]}\nCHECKS: {ch[:500]}")
