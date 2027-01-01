"""The miss-rate sample: 30 rows of D5-s8's LEDGER.tsv with verdict `true`, random.Random(13).sample over file order. Run from the baseline tree root.
Prints each whole unit and the code under it, for the verifier's reading."""
import csv,random,sys
from pathlib import Path
sys.path[:0]=["tools/audit"]; import text_ledger as TL
R=[l.split("\t") for l in Path("dev/audit/rounds/round13/D5/s8/LEDGER.tsv").read_text().split("\n")[1:] if l]
T=[r for r in R if r[5]=="true"]; P=random.Random(13).sample(T,30); print("true rows",len(T)); U={}
for i,r in enumerate(P,1):
    f=r[0].split("#")[0]; t=Path(f).read_text()
    if f not in U: U[f]={u[0]:u for u in TL.units_of(f,t,"D5")}
    u=U[f][r[0]]; L=t.split("\n"); e=u[1]+u[3].count("\n")
    print(f"\n=== [{i}] {r[0]}:{r[1]}\n{u[3][:1900]}\n--- code"); print("\n".join(f"{k+1}| {L[k][:165]}" for k in list(range(max(0,u[1]-3),u[1]-1))+list(range(e,min(len(L),e+15)))))
