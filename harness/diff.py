import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3]); same = 0
for k in a:
    if a[k] == b[k] and "-v" not in sys.argv: same += 1; continue
    print(k); print("   base", json.dumps(a[k])); print("   head", json.dumps(b[k]))
print("identical:", same, "of", len(a))
