import os,re,sys
for t in ("fix","join"):
    L=open(f"{sys.argv[1]}/ent-{t}.txt").read().split("\n")
    print("==",t); [print(l[:260]) for l in L if l.startswith("  FAIL") and not re.match(r"  FAIL (a\d+|hb|pub):",l)]; print(*[l[:200] for l in L[-4:]],sep="\n")
print([f for f in os.listdir(os.path.expanduser("~")) if f.startswith("done-")], *[(q,sum(1 for _ in open(f"{sys.argv[1]}/{q}"))) for q in ("q7.jsonl","q8.jsonl") if os.path.exists(f"{sys.argv[1]}/{q}")])
