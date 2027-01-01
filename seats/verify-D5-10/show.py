"""show.py <uid suffix>...: prints a unit, the finder's reason and the code around it. Run from the baseline root."""
import json,os,sys
R=json.load(open(os.path.dirname(os.path.abspath(__file__))+"/out/units.json"))
for a in sys.argv[1:]:
    a,_,n=a.partition(":"); n=int(n or 8)
    for r in R:
        if a in r["uid"] and r["state"]!="holds":
            l=r["unit"]["line"]; L=open(r["file"]).read().splitlines(); k=r["unit"]["text"].count("\n")
            print(f"### {r['uid']} L{l}\nWANT {r['want'][:200]}\nWHY {(r['ledger'] or ['']*7)[6][:420]}"); print("\n".join(f"{i+1}: {x[:190]}" for i,x in list(enumerate(L))[max(0,l-3):l+k+n])); break
