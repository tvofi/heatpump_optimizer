import sys,csv,collections,json
sys.path[:0]=["dev/audit/rounds/round12/D6/s8","tools/audit"]
import sv_units as U
rows=[l.rstrip("\n").split("\t") for l in open("dev/audit/rounds/round12/D6/s8/LEDGER.tsv",encoding="utf-8")]
u={x["id"]:x for x in U.units()}
g=collections.OrderedDict()
for r in rows:
    if r[5]=="false" and "sv.json#" in r[0]:
        x=u[r[0]]; g.setdefault(x["h"],[]).append((x,r))
print(len(g),sum(map(len,g.values())))
for i,(h,l) in enumerate(g.items(),1):
    x,r=l[0]
    en=x["en"]
    print(f"## {i} {h} x{len(l)} {r[3].split()[1]}")
    print("paths:",", ".join(a["path"] for a,_ in l))
    print("SV:",x["sv"])
    print("EN:",en if len(en)<700 else en[:700]+"...")
    print("note:",r[6])
