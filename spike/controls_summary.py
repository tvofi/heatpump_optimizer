"""Summarise controls_sweep.mjs lines from stdin."""
import json, sys
R = [json.loads(line) for line in sys.stdin]
for touch in (True, False):
    for w in ("tile", "dialog"):
        q = [r for r in R if r["touch"] == touch]
        if "gap" not in q[0][w]:
            for r in q:
                L = r[w].values()
                print("touch" if touch else "mouse", f"{r['w']}x{r['h']}", w, "of 20 pans: reset", max(x[1] for x in L), "any button", max(x[2] for x in L))
            continue
        bad = [r for r in q if r[w]["gap"] is None or r[w]["gap"] <= 0]
        print("touch" if touch else "mouse", w, "sizes", len(q), "meet", len(bad),
              f"at {min(r['w'] for r in bad)}-{max(r['w'] for r in bad)} px" if bad else "",
              "own row", sum(r[w]["row"] for r in q), "least gap %.1f px" % min(r[w]["gap"] for r in q if r[w]["gap"] is not None))
