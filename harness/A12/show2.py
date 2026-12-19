import json, sys
d = json.load(open(sys.argv[1])); f = sys.argv[2]; lo, hi = int(sys.argv[3]), int(sys.argv[4]); cap = int(sys.argv[5]) if len(sys.argv) > 5 else 900
us = sorted([(v['line'], k, v) for k, v in d.items() if k.split('#')[0] == f])
for i, (ln, k, v) in enumerate(us):
    if not (lo <= i < hi): continue
    t = ' '.join(x.strip().lstrip('/#*').strip() for x in v['text'].splitlines())
    print(f"[{i}] L{ln} {k.split('#')[1]}: {t[:cap]}")
