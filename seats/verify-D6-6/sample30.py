"""30 rows verdict=true, drawn with random.Random(13).sample over LEDGER.tsv in file order. run from the tree root."""
import random,sys,csv
sys.path.insert(0,'tools/audit');import text_ledger as T
rows=[l.rstrip('\n').split('\t') for l in open('dev/audit/rounds/round13/D6/s5/LEDGER.tsv')][1:]
t=[r for r in rows if r[5]=='true'];s=random.Random(13).sample(t,30);print(len(t),'true rows')
C={}
for i,r in enumerate(s,1):
  f=r[0].split('#')[0]
  if f not in C: C[f]={u[0]:max(u[1:],key=lambda z:len(str(z))) for u in T.units_of(f,T.read('.',f),'D6')}
  print(f"\n{i}. {r[0]} L{r[1]}\n SAYS: {' '.join(str(C[f].get(r[0])).split())[:900]}\n CMD: {r[3]}\n RES: {r[4]}")
