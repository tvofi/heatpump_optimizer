"""viol.py <base.json> <other.json>: refuse-then-fix rows, differing from base, with a not-cleared emptied field, an untouched change, a refusal or an exception."""
import json,sys,collections
a,b=(json.load(open(p)) for p in sys.argv[1:3])
r={k:v for k,v in b.items() if "|refuse " in k}
print("refuse rows",len(r),"same as base",sum(a.get(k)==v for k,v in r.items()),"saved",sum(not v.get("errors") and "EXC" not in v for v in r.values()))
for k,v in r.items():
    if a.get(k)==v: continue
    if "EXC" in v: print(k,v); continue
    nc={f:x for f,x in v["emptied_stored"].items() if x not in (None,"",[],"<absent>")}
    if v["errors"]: print("UNSAVED",k,v["errors"])
    elif nc or v["untouched_changed"]: print(k,"| not cleared",nc,"| untouched",{f:v["delta"][f] for f in v["untouched_changed"]},"| reshown",v["reshown"])
