import json,sys
U=json.load(open("tmp-c6/units.json"))
f=sys.argv[1]; lo=int(sys.argv[2]); hi=int(sys.argv[3])
src=open("wt/"+f).read().splitlines()
for u in sorted([u for u in U if u["file"]==f and lo<=u["line"]<=hi], key=lambda u:u["line"]):
    n=u["text"].count("\n")+1
    end=u["line"]+n-1
    ctx=[]
    if u["kind"]=="docstring":
        # find def line above
        i=u["line"]-2
        while i>=0 and not src[i].lstrip().startswith(("def ","async def","class ")) and i>u["line"]-6: i-=1
        ctx=[src[i].strip()] if i>=0 else []
        after=src[end:end+2]
    else:
        after=src[end:end+2]
    print(f"### {u['id'].split('#')[1]} L{u['line']} {u['kind']} {' | '.join(ctx)}")
    print(u["text"])
    print("   >> "+" // ".join(a.strip() for a in after))
