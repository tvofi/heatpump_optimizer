#!/usr/bin/env python3
"""Draw 30 LEDGER rows with verdict `true` (seed 13) and print each unit with its code.
Run from the tree root: python3 $HOME/verify-D5-6/sample.py [LEDGER.tsv]"""
import csv,random,sys
p=sys.argv[1] if len(sys.argv)>1 else 'dev/audit/rounds/round13/D5/s6/LEDGER.tsv'
rows=list(csv.reader(open(p),delimiter='\t')); h=rows[0]
print('HEADER',h); print('ROW1',rows[1]); print('NROWS',len(rows))
vi=next((i for i,x in enumerate(h) if x.lower()=='verdict'),None)
if vi is None: print('no verdict header'); sys.exit(1)
import collections; print(collections.Counter(r[vi] for r in rows[1:]))
t=[r for r in rows[1:] if r[vi]=='true']
for k,r in enumerate(random.Random(13).sample(t,30)): print(k+1,r)
