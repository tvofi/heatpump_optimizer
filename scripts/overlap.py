"""overlap.py EVIDENCE: functions charged by two arms at once, in every panel; and what one instance is worth under S1's estimate against today's formula."""
import json, math, sys
from collections import Counter
P = [("public_unused", "dead_members"), ("duplication_copies", "shape_copies"), ("coordinator_multiassigned_attrs", "coord_footprint"), ("coordinator_private_reach", "coord_footprint"), ("reflective_writes", "computed_attr_access")]
for r in ("9", "10", "11", "12", "pin"):
    F = [json.loads(l)["arms"] for l in open(f"{sys.argv[1]}/data/panel-{r}.jsonl") if '::' in l]
    print(r, {f"{a} | {b}": (sum(1 for x in F if x.get(a) and x.get(b)), "of", sum(1 for x in F if x.get(a)), "and", sum(1 for x in F if x.get(b))) for a, b in P})
print("one instance at the PIN: S1's estimate (weight of halving / instances halved) against today's formula")
for a, n, w, old in (("coord_footprint", 2509, 8.92, 1.0), ("duplication_copies", 6, .03, 8.93), ("private_cross_module", 6, .71, 1.0), ("literal_clone_copies", 92, .75, 1.0)):
    print(f"  {a:24} estimate {w/(n/2):.4f}  today {old*math.log2((n+1)/n):.4f}")
