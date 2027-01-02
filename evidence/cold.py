"""The frost side of the random houses: coldest water and rooms, longest time the heating circuit gets no Heating mode, hold minutes, switch off in the hold."""
import glob, json
def load(t): return json.load(open(f"fz_{t}_0.json"))
T = {t: load(t) for t in ("v12", "base", "head")}
def gap(rows):
    m = n = 0
    for x in rows:
        n = 0 if x[2] in ("heat", "heat_dhw") or "heat" in str(x[2]).lower() else n + 1; m = max(m, n)
    return m
ks = [k for k in T["head"] if k.endswith("F") and any(x[5] for x in T["head"][k]["rows"])]
for t, d in T.items():
    R = {k: d[k]["rows"] for k in ks}
    print(t, "houses", len(ks), "coldest water", min(min(x[7] for x in r) for r in R.values()), "coldest room", min(min(x[6] for x in r) for r in R.values()),
          "room minutes under 19", sum(x[6] < 19 for r in R.values() for x in r), "longest without Heating: worst", max(gap(r) for r in R.values()), "sum", sum(gap(r) for r in R.values()),
          "hold min", sum(x[5] for r in R.values() for x in r), "off in hold", sum(x[5] and not x[3] for r in R.values() for x in r), "tank under 40", sum(x[8] < 40 for r in R.values() for x in r))
w = sorted((min(x[6] for x in T["head"][k]["rows"]) - min(x[6] for x in T["v12"][k]["rows"]), k) for k in ks)[:6]
print("rooms colder than v12", w)
h = [(k, sum(x[6] < 18.5 for x in T["head"][k]["rows"]) - sum(x[6] < 18.5 for x in T["base"][k]["rows"])) for k in ks]
print("most minutes more under 18.5 than base", sorted(h, key=lambda x: -x[1])[:6])
