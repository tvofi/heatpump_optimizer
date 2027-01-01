#!/usr/bin/env python3
"""verify-D6-3: 30 rows of D6-s7's LEDGER.tsv with verdict true, random.Random(13).sample over rows in file order.
Command: cd <baseline tree> && python3 ledger_sample.py"""
import csv,random,sys
sys.path.insert(0,"tools/audit"); import text_ledger as T
L=[l.rstrip("\n").split("\t") for l in open("dev/audit/rounds/round13/D6/s7/LEDGER.tsv")][1:]
t=[r for r in L if r[5]=="true"]; s=random.Random(13).sample(t,30); print(f"true rows {len(t)}")
c={}
for i,r in enumerate(s,1):
    f=r[0].split("#")[0]
    if f not in c:
        x=T.read(".",f); us=T.units_of(f,x,"D6") if T.units_of.__code__.co_varnames[0]=="path" else T.units_of(x,f,"D6"); c[f]={u[0]:" ".join(str(u[-1]).split()) for u in us}
    print(f"[{i}] {r[0]} L{r[1]}\n  S: {c[f].get(r[0],'?')[:900]}\n  C: {r[3][:420]}\n  R: {r[4][:200]}")
