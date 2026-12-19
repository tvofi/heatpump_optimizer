import json, sys
d = json.load(open(sys.argv[1])); f = sys.argv[2]; lo = int(sys.argv[3]) if len(sys.argv) > 3 else 0; hi = int(sys.argv[4]) if len(sys.argv) > 4 else 10**9
us = sorted([(v['line'], k, v) for k, v in d.items() if k.split('#')[0] == f])
for i, (ln, k, v) in enumerate(us):
    if not (lo <= i < hi): continue
    print(f"=== [{i}] {k.split('#')[1]} L{ln}")
    print(v['text'])
    print("  >> " + "\n  >> ".join(l[:150] for l in v['ctx'][:3]))
