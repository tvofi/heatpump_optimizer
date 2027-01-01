import json, os
H = os.environ["HOME"] + "/rerun-D1-1/"
load = lambda n: json.load(open(H + n))
inp = {e["id"]: e for e in load("INPUT.json")}
rows = {r["id"]: r for r in load("rows1.json") + load("rows2.json")}
again = {r["id"]: r for r in load("rows-retake.json")}
json.dump([rows[i] for i in sorted(rows)], open(H + "rows.json", "w"), indent=1)
open(H + "rows.md", "w").write(open(H + "rows1.md").read() + "\n" + "".join(open(H + "rows2.md").readlines()[2:]) + "\nRe-take of rows with thread_factor > 1.05:\n\n" + open(H + "rows-retake.md").read())
null = {"D1-s1-01": "stale_main", "D1-s1-02": "off_solves_in_setup", "D1-s1-03": "quiet_lost",
        "D1-s1-71": "null_control_active", "D1-s1-72": "null_control_pairs",
        "D1-s1-73": "d1_s1_02_run_solver_auto_on_off", "D1-s1-79": "null_control_unreaped"}
loo = {"D1-s1-01": "1 of the 2 cells remains with one dropped",
       "D1-s1-71": "2 of the 3 mutations remain with one dropped",
       "D1-s1-72": "1 of the 2 failures remains with one dropped",
       "D1-s1-73": "3 of the 4 seams remain with one dropped",
       "D1-s1-74": "7 of the 8 functions remain with one dropped"}
out = []
for i in sorted(inp):
    f, r = inp[i], rows[i]
    t = again.get(i)
    last = t or r
    want = f["evidence"]["value"]
    got = float(last["got"])
    n = null.get(i)
    if n:
        nv = last["other"][n]
        nstate = "holds" if float(nv) == f["null_control"]["value"] else "fails"
        nval = f"{n}={nv}"
        if i == "D1-s1-02":
            g = last["other"]["offgap_solves_in_setup"]
            nval += f" offgap_solves_in_setup={g}"
            if float(g) != 0: nstate = "fails"
    else:
        nstate, nval = "not stated", "no null control in the finding record"
    note = "expected is the finding's evidence.value; the harness header yields no expected value to judge_batch. Null read by hand from the main run's other RESULT line. Tree is not a git worktree (tree unchecked)."
    if t:
        note += f" thread_factor {r['thread_factor']} on the first take, {t['thread_factor']} on the re-take; got {r['got']} then {t['got']}" + (", still over 1.05 (a count, not a timing)." if float(t["thread_factor"]) > 1.05 else ".")
    if i in loo:
        note += " Leave-one-out is arithmetic on the cells of the same run, not a separate run."
    out.append({"id": i, "reproduced": "yes" if got == want else "no", "expected": want, "got": last["got"],
                "tolerance": f["evidence"]["tolerance"], "perturbation": last["perturbation"],
                "perturbed": last["perturbed"], "null": nstate, "null_value": nval,
                "leave_one_out": loo.get(i, "not an aggregate: a single count"),
                "load1": last["load1"], "thread_factor": last["thread_factor"], "how": "batch",
                "command": f"{f['judge_batch']['run']} ; perturb: {f['judge_batch']['perturb']}", "note": note})
json.dump({"unit": "rerun-D1-1", "rows": out}, open(H + "REPORT.json", "w"), indent=1)
for x in out:
    print(x["id"], x["reproduced"], x["got"], x["perturbation"], x["null"], x["null_value"], x["load1"], x["thread_factor"])
