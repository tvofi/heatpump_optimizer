import json, sys
for l in open(sys.argv[1]):
    r = json.loads(l)
    print(r["set"], r["house"], r["work"], {k: r[k] for k in ("cpu", "obj", "cost", "miss", "late", "evals")})
    for t in r["trace"]:
        print("      ", *t[:6])
