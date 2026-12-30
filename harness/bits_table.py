"""bits_table.py A B: solves.py MODE=bits of two trees: how many solves differ in any bit."""
import json, glob, os, sys
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../out/parts/")
rd = lambda t: {(d["i"], d.get("tag")): d for f in glob.glob(f"{P}bits_{t}.?") for d in map(json.loads, (x for x in open(f) if x[:1] == "{"))}
a, b = rd(sys.argv[1]), rd(sys.argv[2]); k = [x for x in a if x in b]
print("solves", len(a), len(b), "both", len(k), "digest differs", sum(a[x].get("dig") != b[x].get("dig") for x in k), "errors", [x for x in a if "err" in a[x]], "steps differ", sum(a[x].get("steps") != b[x].get("steps") for x in k))
