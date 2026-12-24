"""Reviewer-built, round 5, on the finder's m7lib and rv_open_seams' plant anchor (real package copy).
A callable or an object before the lambda that calls it with the hub. Run from the tree under test; argv[1] = arm."""
import sys
g=sys.argv[1]; sys.argv[1]="hub"
import rv_open_seams as R, m7lib as L
O=R.H+"\n\nclass _M7Sink:\n    def put(self, cfg):\n        cfg.comfort_weight = 1.0\n"
arms={"control_after":f"list(map(lambda f: f({R.CF}), [_m7_bump]))",
"sorted_callables":f"sorted([_m7_bump], key=lambda f: f({R.CF}))",
"sorted_objects":f"sorted([_M7Sink()], key=lambda s: s.put({R.CF}))",
"nlargest_pairs":f"import heapq\nheapq.nlargest(1, [(1, _M7Sink())], key=lambda p: p[1].put({R.CF}))",
"dumps_object":f"import json\njson.dumps(_M7Sink(), default=lambda s: s.put({R.CF}))"}
L.run("hub_solve_writes",{g:R.hub(arms[g],O)})
