import json,sys
U=json.load(open("units.json"))
f=sys.argv[1]; lo=int(sys.argv[2]); hi=int(sys.argv[3])
src=open("../wt/"+f).read().splitlines()
for uid,ff,line,kind,t in U:
    if ff!=f or not (lo<=line<hi): continue
    n=t.count("\n")+1
    end=line+n-1 if kind=="comment" else line+n+1
    nxt=[s for s in src[end:end+3]]
    print(f"== {line} {kind} {uid[-10:]}")
    print(t if kind=="comment" else '"""'+t+'"""')
    print("  >> "+"\n  >> ".join(x.rstrip() for x in nxt))
