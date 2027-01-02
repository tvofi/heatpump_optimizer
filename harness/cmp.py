import re,sys,pathlib
L=pathlib.Path(sys.argv[1]); tag=sys.argv[2]; lim=int(sys.argv[3]) if len(sys.argv)>3 else 400
T={t:{x[:74]:x for x in (L/f"{tag}-{t}.txt").read_text().splitlines()} for t in("base","prev","head")}
sw=lambda s:s[s.index("[["):s.index(" calls ")] if " calls " in s else s
same=0
for k,h in T["head"].items():
    v=[sw(T[t].get(k,"-- [[ calls ")) for t in T]
    c=[T[t].get(k,"").partition(" calls ")[2] for t in T]
    if v[0]==v[1]==v[2] and "-a" not in sys.argv: same+=1; continue
    print(k.strip()); [print("   ",t,x[:lim]) for t,x in zip(T,v)]
print("same switch history on all three:",same)
