"""Judges trysteer.py. usage: judge_try.py out/try-*.jsonl
Rule, tightened 2026-12-25 22:30 CET after the second reader's third reading and BEFORE any result existed; it replaces the one in trysteer.py:
A house takes part only with three equal runs ("as is") for both the try and the outcome. Noise = largest minus smallest net cost of the three.
A pair (house, value) counts when its tried cost differs from "as is" by more than twice the try's noise.
It agrees when the outcome moves the same way, by more than the outcome's own noise, and by half to double the tried difference.
PASS: at least 10 counted pairs in at least 5 houses, at least 80 % agree, and no counted cheaper value brings more than 1 degree-hour a day
of cold (room or tap) that the try did not show. Anything else: NOT SHOWN."""
import sys,json; from collections import defaultdict
D=defaultdict(dict); bad=0
for f in sys.argv[1:]:
    for l in open(f):
        r=json.loads(l)
        if "error" in r: bad+=1; continue
        D[r["house"],r["kind"]].setdefault(r["value"],[]).append(r)
def ref(h,k): x=D[h,k]["as is"]; n=[a["net"] for a in x]; return sum(n)/len(n),max(n)-min(n),x[0]
for kind in ("tried","tried_mild"):
    n=ok=cold=0; hs=set()
    for h in sorted({h for h,_ in D},key=int):
        if any(len(D[h,k].get("as is",[]))!=3 for k in (kind,"outcome")): print(kind,h,"left out: not three equal runs"); continue
        a,noise,a0=ref(h,kind); b,bn,b0=ref(h,"outcome")
        for v,x in D[h,kind].items():
            if v=="as is" or v not in D[h,"outcome"]: continue
            t,o=x[0],D[h,"outcome"][v][0]; d,e=t["net"]-a,o["net"]-b
            if abs(d)<=2*noise: continue
            n+=1; hs.add(h); ok+=(g:=abs(e)>bn and .5<=e/d<=2)
            cold+=d<0 and any((o[c]-b0[c])-(t[c]-a0[c])>1 for c in ("cold","tap"))
            print(kind,h,v,"tried",round(d,2),"noise",round(noise,2),"outcome",round(e,2),"noise",round(bn,2),"agrees" if g else "NO")
    print(kind,"pairs",n,"houses",len(hs),"agree",ok,"hidden cold",cold,"PASS" if n>=10 and len(hs)>=5 and ok>=.8*n and not cold else "NOT SHOWN")
print("failed runs",bad)
