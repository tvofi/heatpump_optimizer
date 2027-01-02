"""Values one member alone moves and the join has at main's again: which step, which member, and what two runs of main differ in.  back.py"""
import json, os
from collections import Counter
H = os.environ.get("JOIN_OUT", os.environ["JOIN_OUT"]) + "/h"
def load(t, h, n=""): return {(tag, k): v for tag, _, x in json.load(open(f"{H}/{t}__day-{h}__live{n}.json"))["rows"] for k, v in x.items()}
def differ(a, b):
    try: return abs(float(a) - float(b)) > 1e-9 * max(1.0, abs(float(a)))
    except (TypeError, ValueError): return a != b
NOISE = {".payload.solve_time_ms", ".payload.peak_threshold_kw", "let_land_first"}
a, b = load("main", "both23"), load("main", "both23", "__2")
land = {k[1] for k in a.keys() | b.keys() if k[1] not in NOISE and differ(a.get(k, "<absent>"), b.get(k, "<absent>"))}
print("leaves two runs of main differ in:", len(land), sorted(x.split(".")[-1] for x in land))
R = {t: load(t, "two") for t in ("main", "s", "l", "b", "sl", "sb", "lb", "slb")}; g = lambda t, k: R[t].get(k, "<absent>")
ks = [k for k in set().union(*R.values()) if k[1] not in NOISE and not differ(g("main", k), g("slb", k)) and any(differ(g("main", k), g(m, k)) for m in "slb")]
print(len(ks), "values back at main's; of the landing leaves:", sum(k[1] in land for k in ks))
rest = [k for k in ks if k[1] not in land]
print("per step and moving member:", Counter((k[0][:18], "".join(m for m in "slb" if differ(g("main", k), g(m, k)))) for k in rest).most_common(30))
for k in sorted(rest)[:40]: print("  ", k[0][:14], k[1][:58], {t: str(g(t, k))[:22] for t in R})
