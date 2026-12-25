"""Arms of the review of plan r12 revision 16. Run from the root of a checkout of main that holds the
plan directory of f4a1d993, with the live roster commit 9a5ad787 fetched:  python3 -B arms.py"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "dev/audit/rounds/round12/plan")
import simplify_replay as s
live = json.loads(subprocess.check_output(["git", "show", f"{s.LIVE}:{s.ROSTER}"]))
full = json.load(open("tools/plan/durations.json"))
rows = {g["group"]: g for g in json.load(open("dev/audit/rounds/round12/plan/r11/wave-r12-groups.json"))["groups"]
        if g["group"].startswith(s.S)}
P, p = set(range(1, 18)) - {13}, s.p
START, M4 = "2026-12-25T18:00:00Z", "R12-MOVE-M4-OPTIONS-SCHEMA"
rv = lambda *n: {p(i): "review" for i in n}
D2B = {k: "review" for k in s.D2[:2]}  # solver-objective (#4871) and tank-credit, both inside 4a44a6f3
def A(use=P, un=(), stage={}, after={}, size={}):
    r = s.arm(live, rows, use, True, set(un)); by = {g["group"]: g for g in r["groups"]}
    for k, v in stage.items(): by[k]["resume"]["stage"] = v
    for k, v in after.items(): by[k]["after"] = by[k]["after"] + v
    for k, v in size.items(): by[k]["size"] = v
    return r
land = dict(un=(8, 11, 14), stage=rv(8, 9, 11, 14))
arms = {
 "A0 before": A(set()), "A1 plan": A(),
 "A2 plan, stacked groups land after their batch": A(**land),
 "A3 plan, P14 lands after M4 as the order table says": A(un=(14,), stage=rv(14), after={p(14): [M4]}),
 "B0 before, D2 priced as built": A(set(), stage=D2B), "B1 plan, D2 priced as built": A(stage=D2B),
 "B2 B1 less P17": A(P - {17}, stage=D2B), "B3 B1 less P17 and P09": A(P - {9, 17}, stage=D2B),
 "B4 before, tank-credit alone built": A(set(), stage={s.D2[1]: "review"}),
 "B5 plan, tank-credit alone built": A(stage={s.D2[1]: "review"}),
 "C1 rulings (P09 = shortfall only, S)": A(size={p(9): "S"}),
 "C2 rulings, D2 priced as built": A(stage=D2B, size={p(9): "S"}),
 "C3 rulings, D2 built, less P17": A(P - {17}, stage=D2B, size={p(9): "S"}),
 "C4 rulings, P08 and P11 start only at D2's merge": A(un=(8, 11), size={p(9): "S"}),
}
jobs = [(n, c) for n in arms for c in (2, 3)]
with ThreadPoolExecutor(4) as e: R = dict(zip(jobs, e.map(lambda j: s.closure(arms[j[0]], full, START, j[1]), jobs)))
for n in arms:
    c, g = R[n, 2]
    f = lambda k: g[k]["finish"][5:16]
    print(n, "| cap 2", c, "| cap 3", R[n, 3][0], "| texts start", g[s.LAST[0]]["start"][5:16], "| D2", f(s.D2[2]), "flow", f(s.FLOW), "M4", f(M4), "|",
          " ".join(f"P{i:02d} {f(p(i))}" for i in (8, 9, 10, 11, 14, 17) if p(i) in g))
