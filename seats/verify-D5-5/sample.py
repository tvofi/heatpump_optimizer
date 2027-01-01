"""30 rows of LEDGER.tsv with verdict true, seed 13, each unit's text beside the code it sits on. Run from the tree's root."""
import csv,random,sys,inspect
from pathlib import Path
from collections import Counter
sys.path[:0]=["tools/audit"]; import text_ledger as tl
L=Path("dev/audit/rounds/round13/D5/s5/LEDGER.tsv").read_text().split("\n"); rows=[l.split("\t") for l in L[1:] if l]
print(Counter(r[5] for r in rows)); n=Counter(r[0].rsplit("#",1)[0] for r in rows)
import json,os
for x in json.load(open(os.path.expanduser("~/FINDINGS.json"))): f=x["files"][0]; print("DENOM",x["id"],n[f],"| title:",x["title"][:90])
pick=random.Random(13).sample([r for r in rows if r[5]=="true"],30)
for k,r in enumerate(pick,1):
    f,h=r[0].rsplit("#",1); u=[x for x in tl.units_of(f,Path(f).read_text(),"D5") if x[0]==r[0]]
    t=Path(f).read_text().split("\n"); a=int(r[1])
    print(f"\n##### {k} {r[0]} line {a}\nUNIT {[str(y)[:900] for y in u[0]] if u else '??'}\n--CODE"); print("\n".join(t[max(0,a-4):a+34]))
