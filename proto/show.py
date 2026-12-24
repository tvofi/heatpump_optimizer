import json,sys
d=json.load(open(sys.argv[1]))
print("CLONES")
for i,c in enumerate(d["clones"]):
    print(f"\n#{i} n={len(c['members'])}: "+" ".join(f"{u.split('@')[0]}@{w[1]}-{w[2]}" for u,w in c["members"].items()))
    for s in c["shared"][:int(sys.argv[2])]:
        print(f"   [{s['windows']}w] {','.join(m.split('@')[0]+'@'+str(c['members'][m][1]) for m in s['members'])}: {s['text'][:300]}")
print("\nRULES")
for i,c in enumerate(d["rules"]):
    print(f"\nR{i} n={len(c['members'])}: "+" ".join(f"{m.split('@')[0]}@{w[1]}{':'+m.rsplit(':',1)[1] if ':' in m else ''}" for m,w in c["members"]))
    for n,k in sorted(c["keys"],key=lambda x:-x[0]*len(x[1]))[:4]: print(f"   x{n}: {k[:220]}")
