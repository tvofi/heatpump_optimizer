"""The arms side by side, one-body stores only: python3 arms.py <dir with the jsonl files>. Per arm only houses every tree has lived."""
import json, os, statistics as st, sys
D = sys.argv[1]


def load(name, side):
    f = f"{D}/{name}.jsonl"
    rows = [json.loads(x) for x in open(f)] if os.path.exists(f) else []
    for r in rows:
        if "error" in r:
            print("FAILED", name, r["id"], r["side"])
    return {r["id"]: r for r in rows if r["side"] == side and "error" not in r}


print("arm | kind | tree | houses | credits | with none | given up | boost to credit h, median/worst | worst h past due | gap d, median/worst | kWh | default rule: worst gap d")
for arm, a, b in (("plain", "main", "rep"), ("off window 02-04", "off", "off-rep"), ("pump stops at target, 5 K", "hyst", "hyst-rep"), ("weak pump 3.5 kW", "weak", "weak-rep")):
    trees = {"v11.3.5": load(a, "old"), "head": load(a, "new"), "head + hold": load(b, "new")}
    ids = sorted(set.intersection(*(set(t) for t in trees.values())))
    for kind in ("uniform", "tank_in_tank"):
        for name, t in trees.items():
            rs = [t[i] for i in ids if t[i]["kind"] == kind]
            if not rs:
                continue
            took = [c - max([o for o in r["opened"] if o <= c] or [c]) for r in rs for c in r["credits"]] or [float("nan")]
            late = [c - p - 168.0 for r in rs for p, c in zip([-144.0, *r["credits"]], r["credits"])] or [float("nan")]
            hot = []  # the default rule credits the first reading of 59.0
            for r in rs:
                m = [-144.0, *r["instant"], 336.0]
                hot.append(max(y - x for x, y in zip(m, m[1:])) / 24)
            print(arm, "|", kind, "|", name, "|", len(rs), "|", sum(len(r["credits"]) for r in rs), "|", sum(not r["credits"] for r in rs), "|", sum(len(r["attempts"]) for r in rs),
                  "|", f"{st.median(took):.2f}/{max(took):.2f}", "|", f"{max(late):.2f}", "|", f"{st.median(r['gap_d'] for r in rs):.2f}/{max(r['gap_d'] for r in rs):.2f}", "|", f"{st.mean(r['kwh'] for r in rs):.1f}", "|", f"{max(hot):.2f}")
