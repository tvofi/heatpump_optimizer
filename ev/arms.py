"""Review arms for revision 20: the learned-setting repair (#4926 to #4928) as a row of its own.

Run from the root of a checkout of main that holds the plan directory of ec69b6c6ca, with the live
roster commit fetched: python3 -I arms.py <live commit>
"""
import importlib.util, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H = Path("dev/audit/rounds/round12/plan").resolve()
s = importlib.util.spec_from_file_location("nr", H / "nodefer_replay.py")
nr = importlib.util.module_from_spec(s); s.loader.exec_module(nr)
live = json.loads(subprocess.check_output(["git", "show", f"{sys.argv[1]}:{nr.sr.ROSTER}"]))
rows = {g["group"]: g for g in json.loads((H / "r11/wave-r12-groups.json").read_text())["groups"]}
full, K = set(nr.LEVERS), "R12-LEARNED-SETTINGS"
C = "custom_components/heatpump_optimizer/"
base_table = nr.table
def build(size, coord, hand):
    if size is None:
        nr.table = base_table
        return nr.arm(live, rows, full)
    r = dict(rows)
    f = ["thermal_model.py", "dhw_learning.py", "config_flow.py"] + (["coordinator.py"] if coord else [])
    r[K] = {**rows[nr.M8], "group": K, "size": size, "files": [C + x for x in f], "hot_files": f, "carry": [],
            "resume": {**rows[nr.M8]["resume"], "stage": "not-started"}}
    w = [nr.EM1, nr.M8]
    nr.table = lambda on: base_table(on) | {K: ([x + "~" for x in w] if hand else w, w)}
    return nr.arm(live, r, full)
A = {"plan as handed off": (None, 0, 0)}
for z in "ML":
    for c in (0, 1):
        for h in (1, 0):
            A[f"own row {z}, {'coordinator slot' if c else 'no coordinator'}, starts at {'handoffs' if h else 'merges'} of emitter 1 and M8"] = (z, c, h)
B = {n: build(*v) for n, v in A.items()}
D = {v: nr.durations(v) for v in (1, 2)}
J = [(n, c, v) for n in A for c, v in ((3, 1), (2, 1), (3, 2))]
with ThreadPoolExecutor(4) as p:
    R = dict(zip(J, p.map(lambda j: nr.sr.closure(B[j[0]], D[j[2]], "2026-12-25T20:00:00Z", j[1], 20), J)))
print("arm | cap 3 | cap 2 | half speed, cap 3")
for n in A:
    print(n, *(R[n, c, v][0] for c, v in ((3, 1), (2, 1), (3, 2))), sep=" | ")
for n in A:
    g = R[n, 3, 1][1]
    print(n, {k: (g[k]["start"][5:16], g[k]["finish"][5:16]) for k in (nr.EM1, nr.M8, K, nr.CLOSE + "~", nr.CLOSE, "R12-TEXT-comments-production~", "R12-TEXT-comments-production", nr.CLEAN) if k in g})
x = next(g for g in live["groups"] if g["group"] == nr.CLOSE)
d = json.loads(Path("tools/plan/durations.json").read_text())
print("closing row: size", x["size"], "carries", len(x["carry"]), "baseline", d["carry_baseline"]["M"], "hours each", d["carry_hours"], "priced", nr.CARRY.get(nr.CLOSE))
