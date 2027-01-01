"""sample_ledgers.py: 30 `true` rows at random (seed 13) from each ledger of D5-s10, with the unit text. Run from the baseline root: PYTHONPATH=tests/hastub python3 $HOME/verify-D5-10/sample_ledgers.py"""
import sys,random,os
sys.path.insert(0,"tools/audit"); import text_ledger as TL
V=os.path.dirname(os.path.abspath(__file__))+"/out/"; c={}
def text(u,dims):
    f=u.removeprefix("S:").split("#")[0]
    for d in dims:
        if (f,d) not in c: c[f,d]={x[0]:x for x in TL.units_of(f,open(f).read(),d)}
        x=c[f,d].get(u.removeprefix("S:"))
        if x: return d,x
    return "-",(u,0,"?","NO TEXT")
for m,dims in(("m3",("D6","D5")),("m4",("D5","D6"))):
    rows=[l.rstrip("\n").split("\t") for l in open(f"dev/audit/rounds/round13/D5/s10/ledger_{m}.tsv")][1:]
    t=[r for r in rows if r[5]=="true"]; s=random.Random(13).sample(t,30)
    with open(V+f"../../work/scratch/packets/sample_{m}.md","w") as f:
        for i,r in enumerate(s,1):
            d,x=text(r[0],dims); f.write(f"## {m}-{i} {r[0]}\nline {r[1]} ({x[2]}, {d})\nTEXT:\n{x[3][:2500]}\n\n")
    print(m,len(rows),"true",len(t),"sampled",len(s),os.path.getsize(V+f"../../work/scratch/packets/sample_{m}.md"))
