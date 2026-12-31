"""whole_vs_lanes.py WORK: the recording fp.json of tests/features_plan.py against its four lanes' receipts fp-1..4.json."""
import collections
import json
import sys
W = sys.argv[1]
name = lambda line: line.split(" [")[0]
rec = json.load(open(f"{W}/fp.json"))
whole = collections.Counter(name(l) for b in rec["blocks"] for l in b["lines"])
lanes = collections.Counter()
for k in range(1, 5):
    q = json.load(open(f"{W}/fp-{k}.json"))
    lanes += collections.Counter(name(l) for b in q["blocks"] for l in b["lines"])
    print(f"lane {k}: rc {q['rc']}, {sum(b['s'] for b in q['blocks']):.0f} s in its own blocks, {len(q['blocks']) - 1} blocks, inputs that differ {q['inputs']}")
print(f"whole {sum(whole.values())} checks, {sum(rec['seconds']):.0f} s; lanes {sum(lanes.values())}; "
      f"lost {sum((whole - lanes).values())}, new {sum((lanes - whole).values())}")
