#!/usr/bin/env python3
"""Print text and surrounding code of the 30 sampled units. Run from the tree root; optional args: from to."""
import csv,random,re,sys
from pathlib import Path
sys.path.insert(0,'tools/audit'); import text_ledger
rows=list(csv.reader(open('dev/audit/rounds/round13/D5/s6/LEDGER.tsv'),delimiter='\t'))
pick=random.Random(13).sample([r for r in rows[1:] if r[5]=='true'],30)
a,b=(int(x) for x in sys.argv[1:3]) if len(sys.argv)>2 else (1,30)
for k,r in enumerate(pick,1):
    if not a<=k<=b: continue
    rel,ln=r[0].split('#')[0],int(r[1]); L=Path(rel).read_text().split('\n')
    u=[x for x in text_ledger.units_of(rel,Path(rel).read_text(),'D5') if x[0]==r[0]]
    n=len(u[0][3].split('\n')) if u else 0
    m=int(re.search(r':(\d+)$',r[4])[1])
    print(f'\n=== {k} {r[0]} line {ln} ({n} lines) match {m}')
    for i in range(max(0,ln-3),min(len(L),ln+n+16)): print(f'{i+1}: {L[i][:210]}')
    if m>ln+n+16 or m<ln-3:
        print('  ...match:'); [print(f'{i+1}: {L[i][:210]}') for i in range(max(0,m-5),min(len(L),m+5))]
