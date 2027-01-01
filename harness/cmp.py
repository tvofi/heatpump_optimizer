import json, sys, collections
a, b = (json.load(open(f)) for f in sys.argv[1:3]); assert a.keys() == b.keys()
d = collections.defaultdict(list); loosened = []
for k in a:
    for i, w in enumerate(("plain", "resume")):
        if a[k][i] != b[k][i]:
            tag, room = k.rsplit("|", 1); d[tag, w, str(a[k][i]), str(b[k][i])].append(float(room))
            if b[k][i] is None: loosened.append(k)
print("cells", 2 * len(a), "differ", sum(map(len, d.values())), "released at base and held at head:", len(loosened))
for k, v in d.items(): print(*k, f"{min(v)}..{max(v)} n={len(v)}")
