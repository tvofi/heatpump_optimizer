import json,subprocess,sys
b,r,m,h=[json.loads(subprocess.check_output(["git","show",f"{x}:tests/closures.json"])) for x in sys.argv[1:5]]
bad=0
def walk(p,b,r,m,h):
    global bad
    if isinstance(h,dict) and all(isinstance(x,(dict,type(None))) for x in(b,r,m)):
        for k in set().union(*(x or {} for x in(b,r,m,h))):
            walk(p+[k],*[(x or {}).get(k) for x in(b,r,m,h)])
        return
    if r==m==h: return
    if all(isinstance(x,list) for x in(b,r,m,h)):
        B,Q,N,H=map(set,(b,r,m,h)); want=(Q&N)|((Q|N)-B)
        print(p,"PR adds",sorted(Q-B),"removes",sorted(B-Q),"dups",len(h)-len(H),"sorted",h==sorted(h),"OK" if H==want else ("BAD",sorted(H^want)))
        bad+= H!=want or len(h)!=len(H); return
    want = m if r==b else r if m==b else "CONFLICT"
    if h!=want: print("BAD",p); bad+=1
walk([],b,r,m,h); print("bad",bad)
