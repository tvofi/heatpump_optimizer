import json, sys
import numpy as np
def lines():
    for f in sys.argv[1:]:
        reps = {}
        for l in open(f):
            r = json.loads(l)
            if "rep" in r:
                reps.setdefault(r["row"], []).append(r)
            else:
                yield r
        for name, rs in reps.items():
            yield dict(row=name, reps=len(rs), T={k: {m: [x[k][m] for x in rs] for m in ("wall", "cpu")} for k in ("A", "C1", "C2", "A2")},
                       all_equal=all(x[k]["equal"] for x in rs for k in ("A", "C1", "C2", "A2")), c1=rs[0]["c1"], sleeps=rs[0]["sleeps"])


if True:
    for r in lines():
        if "T" in r:
            T = r["T"]
            out = [r["row"], "reps=%d" % r["reps"], "plans_equal=%s" % r["all_equal"]]
            for m in ("wall", "cpu"):
                v = {k: np.array(T[k][m]) * 1000 for k in T}
                out.append(m + " ms med[iqr] " + " ".join("%s=%.1f[%.1f]" % (k, np.median(x), np.subtract(*np.percentile(x, [75, 25]))) for k, x in v.items()))
                out.append(m + " paired med diff ms [min,max] " + " ".join("%s-A=%.1f[%.1f,%.1f]" % (k, np.median(v[k] - v["A"]), (v[k] - v["A"]).min(), (v[k] - v["A"]).max()) for k in ("C1", "C2", "A2")))
            out.append("cache calls=%d computed=%d sleeps=%d" % (r["c1"]["calls"], r["c1"]["miss"], r["sleeps"]))
            print(" | ".join(out))
        elif "G" in r:
            print(r["row"], "plan_calls=%d" % r["program_calls"], " ".join("%s:%s med=%.2f min=%.2f max=%.2f" % (a, m[:-7], np.median(x), min(x), max(x)) for a, g in r["G"].items() for m, x in g.items()))
        else:
            A, B = r["A"], r["B"]
            def c(k, n=3):
                return "%.*f/%.*f" % (n, A[k], n, B[k])
            st = r["reached"]
            print("|".join([r["row"], "calls=%d act=%d miss=%d" % (st["calls"], st["active"], st["miss"]),
                  "dhw=%d sp=%d req=%d AA=%d" % (r["dhw_equal"], r["space_equal"], r["req_equal"], r["AA_equal"]),
                  "obj " + c("obj"), "breach " + c("breach", 1), "pred " + c("pred"), "def " + c("deferred"), "dhwc " + c("dhw_cost"),
                  "degh " + c("degh"), "maxK " + c("maxK"), "deghF " + c("degh_floor"), "maxKF " + c("maxK_floor"),
                  "kWh " + c("dhw_kwh", 2), "n %d/%d" % (A["dhw_steps"], B["dhw_steps"]), "und %d/%d" % (A["under_min"], B["under_min"])]))
