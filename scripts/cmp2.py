import json, sys
def walk(x, y, p, D):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in set(x) | set(y): walk(x.get(k, "<none>"), y.get(k, "<none>"), p + "/" + k, D)
    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
        for i, (a, b) in enumerate(zip(x, y)): walk(a, b, f"{p}[{i}]", D)
    elif x != y and "_ms" not in p: D.append((p, str(x)[:110], str(y)[:110]))
n = same = 0
for i in range(int(sys.argv[1])):
    a, b = (json.load(open(f"{sys.argv[2]}/n-{t}-{i}.json")) for t in ("base", "proto"))
    for c in a:
        n += 1; D = []
        if isinstance(a[c], str) or isinstance(b[c], str): print(c, "RAISED", str(a[c])[:150] if isinstance(a[c], str) else "", "|", str(b[c])[:150] if isinstance(b[c], str) else ""); continue
        walk(a[c], b[c], "", D)
        D = [d for d in D if not d[0].endswith("mode_in_force") and "/disk/" not in d[0] or ("/disk/" in d[0] and not any(s in d[0] for s in ("/away", "_ms")))]
        same += not D
        if D: print("##", c, len(D)); [print("    ", d) for d in D[:7]]
print("RESULT cases", n, "the same", same)
