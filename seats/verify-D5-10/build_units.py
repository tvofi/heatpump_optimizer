"""build_units.py: joins the finder's recorded rows, the unit texts and the finder's stated reason into out/units.json (input for the verifier's own checks).
Run from the baseline root: PYTHONPATH=tests/hastub python3 $HOME/verify-D5-10/build_units.py"""
import sys,json,re,csv,collections,os
sys.path.insert(0,"tools/audit"); import text_ledger as TL
H="dev/audit/rounds/round13/D5/s10/"; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),"out")
why={}
for m in("ledger_m3.tsv","ledger_m4.tsv"):
    for l in open(H+m):
        c=l.rstrip("\n").split("\t")
        if c[0] and len(c)>6 and c[5]=="false": why[c[0].removeprefix("S:")]=c
rows=[l.rstrip("\n").split("\t") for l in open(H+"facts.tsv")]
st={}
for l in open(out+"/v1-list.txt"):
    c=l.rstrip("\n").split("\t")
    if len(c)>3: st[(c[2].removeprefix("S:"),c[3],c[4] if len(c)>4 else "")]=c[1]
cache={}
def units(f,d):
    if (f,d) not in cache:
        try: cache[f,d]={u[0]:dict(line=u[1],kind=u[2],text=u[3]) for u in TL.units_of(f,open(f).read(),d)}
        except Exception as e: cache[f,d]={"err":repr(e)}
    return cache[f,d]
res=[]
for uid,kind,want,fact in rows:
    s=uid.startswith("S:"); u=uid.removeprefix("S:"); f=u.split("#")[0]
    x=units(f,"D6" if s else "D5"); un=x.get(u) or next((v for k,v in x.items() if u.split("#")[1] in k),None)
    w=why.get(u); 
    res.append(dict(uid=uid,file=f,kind=kind,want=want,fact=fact,state=st.get((u,kind,want),"?"),unit=(un if isinstance(un,dict) else repr(un)),ledger=w))
json.dump(res,open(out+"/units.json","w"),indent=1,default=str)
print(len(res),collections.Counter((r["kind"],r["state"]) for r in res), "noledger",sum(r["ledger"] is None for r in res),"nounit",sum(r["unit"] in("None",None) for r in res))
print(json.dumps(res[0],indent=1,default=str)[:2500]); print(next((v for v in cache.values() if "err" in v),None))
