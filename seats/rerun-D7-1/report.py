import json, os
d = os.path.expanduser("~/rerun-D7-1")
a = json.load(open(d + "/rows.json")); b = json.load(open(d + "/rows-twin.json"))
def rows_of(x): return x if isinstance(x, list) else x["rows"]
got = {r["id"]: r for r in rows_of(a)}
got.update({r["id"]: r for r in rows_of(b)})
SIDE = "batch on the tree exited 1: the harness reads the tree's ._*.py sidecar files as UTF-8; re-run from a copy of the tree with those 5 files removed. Expected compared by hand (header has no RESULT line)"
H = "expected compared by hand (header has no RESULT line)"
# id: expected, got, perturbation, perturbed, null, null_value, loo, how, command-suffix, note
R = {
 "01": (5, 5, "moved", "module_reach_ratchet 9 -> 6; observed pairs 8, unlisted 5", "holds", "observed_outside_pairs=0", "1 of 5 with reader CoordinatorDiagnostics.of (4) dropped", "hand", "s1/reach_runtime.py --perturb; null: same without --perturb", H + "; perturbation and null read by hand, their RESULT names differ from the metric"),
 "02": (24, 24, "moved", "24 -> 25 (rows 33 -> 34)", "holds", "0 (rows 7 with Protocol bodies stripped)", "8 of 24 with _Horizon (16) dropped", "batch", "s1/protocol_rows.py base|declare|strip; loo: loo02.py", H),
 "03": (19, "19 (10 record fields + 9 instance attributes)", "moved", "unread record fields 10 -> 9; ten more fields moved ratchet dead rows by 0, unread fields 20", "holds", "reads_of_unread_members=0 (6 cycles with a plan, 7 of 8 owners driven)", "12 of 19 with owner class ThermalModel (7) dropped", "batch", "s1/unread.py --perturb --ratchet; null: s1/read_sentinel.py", H + "; the batch metric is the record-field half, 10"),
 "04": (37, 37, "moved", "37 -> 38; private_reach_ratchet 0 -> 0", "holds", "private_reach_ratchet=0", "18 of 37 with owner class DhwPlanner (19) dropped", "batch", "s1/foreign_private.py", H),
 "71": (9, 9, "moved", "9 -> 16", "not stated", "finding states no null control; harness prints loop_setattr_writers=2", "delta 3 of 7 (total 12) with the 4 LEARNERS sites dropped", "batch", "s1-twin/h_onespelling_indirection.py", SIDE),
 "72": (1, 1, "moved", "misbound 1 -> 0; synthetic secret reach 0 -> 3, benign 3 -> 0", "not stated", "finding states no null control", "not an aggregate: one live misbound parameter", "batch", "s1-twin/h_static_callee_skip.py", SIDE),
 "73": (306, 306, "moved", "306 -> 411", "not stated", "finding states no null control; dotted plain-only arm prints 306", "273 -> 351 (delta 78) with seam dhw (delta 27) dropped", "batch", "s1-twin/h_dotted_view_seam.py", SIDE),
 "74": (4, 4, "moved", "4 -> 5; debugger.py const names 7 -> 321", "not stated", "finding states no null control", "4 modules over 50 in the expanded arm with debugger.py dropped", "batch", "s1-twin/h_const_dynamic_reads.py", SIDE),
 "75": (70, 70, "moved", "70 -> 74 (75 with MUTATOR_METHODS)", "not stated", "finding states no null control", "73 with one of the 4 added attributes dropped", "batch", "s1-twin/h_multiassigned_mutators.py", SIDE),
}
out = []
for k, (e, g, p, pv, n, nv, loo, how, cmd, note) in R.items():
    i = "D7-s1-" + k; r = got[i]
    load = r["load1"] if k != "01" else "1.47 (main), 0.83 (null)"
    out.append({"id": i, "reproduced": "yes", "expected": e, "got": g, "tolerance": "exact", "perturbation": p, "perturbed": pv,
                "null": n, "null_value": nv, "leave_one_out": loo, "load1": load, "thread_factor": r["thread_factor"], "how": how,
                "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/" + cmd, "note": note})
json.dump({"unit": "rerun-D7-1", "rows": out}, open(d + "/REPORT.json", "w"), indent=1)
for r in out: print(r["id"], r["got"], r["perturbation"], r["null"], r["load1"], r["thread_factor"])
