"""Review arms for revision 20: part 0 of the layered store as its design revision 2 cuts it, alone and with
the learned-setting repair as a row of its own. Run as arms.py."""
import importlib.util, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H = Path("dev/audit/rounds/round12/plan").resolve()
s = importlib.util.spec_from_file_location("nr", H / "nodefer_replay.py")
nr = importlib.util.module_from_spec(s); s.loader.exec_module(nr)
live = json.loads(subprocess.check_output(["git", "show", f"{sys.argv[1]}:{nr.sr.ROSTER}"]))
rows = {g["group"]: g for g in json.loads((H / "r11/wave-r12-groups.json").read_text())["groups"]}
full, K, base = set(nr.LEVERS), "R12-LEARNED-SETTINGS", nr.table
C = "custom_components/heatpump_optimizer/"
co = ["coordinator.py"]
def build(p0, lay_coord, own, flow):
    r = dict(rows)
    if p0:
        f = ["__init__.py", "config_flow.py", "const.py", "thermal_model.py"] + co
        r[nr.PART0] = {**rows[nr.PART0], "size": p0, "files": [C + x for x in f], "hot_files": f}
    if lay_coord:
        r[nr.LAY] = {**rows[nr.LAY], "files": rows[nr.LAY]["files"] + [C + x for x in co], "hot_files": rows[nr.LAY]["hot_files"] + co}
    add = {}
    if own:
        f = ["thermal_model.py", "dhw_learning.py", "config_flow.py"] + (co if own == 2 else [])
        r[K] = {**rows[nr.M8], "group": K, "size": "M", "files": [C + x for x in f], "hot_files": f, "carry": [],
                "resume": {**rows[nr.M8]["resume"], "stage": "not-started"}}
        add[K] = ([nr.EM1 + "~", nr.M8 + "~"], [nr.EM1, nr.M8])
    def t(on):
        x = base(on) | add
        if flow:
            x[nr.PART0] = (x[nr.PART0][0], x[nr.PART0][1] + [nr.sr.FLOW])
        return x
    nr.table = t
    return nr.arm(live, r, full)
A = {"plan as handed off": (None, 0, 0, 0), "part 0 L with a coordinator slot": ("L", 0, 0, 0),
     "part 0 M with a coordinator slot": ("M", 0, 0, 0),
     "part 0 L with a slot, the rest with a slot": ("L", 1, 0, 0),
     "part 0 L with a slot, merged behind the setup flow": ("L", 0, 0, 1),
     "the same, the learned settings their own row, no slot": ("L", 1, 1, 0),
     "the same, the learned settings their own row, with a slot": ("L", 1, 2, 0)}
B = {n: build(*v) for n, v in A.items()}
D = {v: nr.durations(v) for v in (1, 2)}
J = [(n, c, v) for n in A for c, v in ((3, 1), (2, 1), (3, 2))]
with ThreadPoolExecutor(4) as p:
    R = dict(zip(J, p.map(lambda j: nr.sr.closure(B[j[0]], D[j[2]], "2026-12-25T20:00:00Z", j[1], 20), J)))
print("arm | cap 3 | cap 2 | half speed, cap 3 | part 0 merges, cap 3")
for n in A:
    print(n, *(R[n, c, v][0] for c, v in ((3, 1), (2, 1), (3, 2))), R[n, 3, 1][1][nr.PART0]["finish"], sep=" | ")
