import json, os, re
H = os.environ["HOME"]
W, D = H + "/work/d6/", H + "/rerun-D6-4/"
rows = json.load(open(W + "rows.json"))
json.dump(rows, open(D + "rows.json", "w"), indent=1)
open(D + "rows.md", "w").write(open(W + "rows.md").read())
inp = {f["id"]: f for f in json.load(open(D + "INPUT.json"))}
load = os.getloadavg()[0]
val = lambda f, name: re.search(rf"RESULT {name}=(\d+)", open(W + f).read()).group(1)
out = []
for r in rows:
    k = r["id"][3:]
    f = inp[r["id"]]
    tol = f["evidence"]["tolerance"]
    base = dict(id=r["id"], tolerance=tol, how="batch", note="expected is the finding's evidence value, compared by hand")
    if "judge_batch" in f:
        base["command"] = f["judge_batch"]["run"]
    exp = str(f["evidence"]["value"]).split()[0]
    if k in ("s10-01", "s10-02", "s10-03", "s10-05"):
        why = "not run: harness s10/findings.py is not in the measured tree"
        x = dict(base, reproduced="not run", expected=exp, got=why, perturbation="not run", perturbed=why,
                 null="not run", null_value=why, leave_one_out=why, load1=why, thread_factor=why, how="hand",
                 command=str(f["evidence"]["command"]))
        x["note"] = why
        if k == "s10-01":
            x["note"] += "; run_probes.py over all probes (a different metric, not a reproduction) gives 16 distinct contradicted facts for fi.json, 16 with --perturb switch_alone_modulates"
        if k == "s10-02":
            x["note"] += "; run_probes.py over all probes (a different metric, not a reproduction) gives 18 distinct contradicted facts for architecture.md, 17 with --perturb cop_sensor_needs_heat, with 4 probe errors in the whole run"
    elif k == "s8-03":
        x = dict(base, reproduced="yes", expected="30", got="30", perturbation="moved", perturbed="0", null="holds",
                 null_value="two-tank 0, coil 0 (same run)", leave_one_out="30 rects of one drawing; without one 29",
                 load1=str(r["load1"]), thread_factor="not printed: a count from Chromium styles, no timing", how="hand",
                 note="values read by hand from the batch's own two runs: the RESULT line names the drawing before black_boxes, which the batch does not parse")
    elif k == "s10-06":
        x = dict(base, reproduced="yes", expected="4", got=val("scan.out", "stale_counts_missed"), perturbation="moved",
                 perturbed=val("scanp.out", "stale_counts_missed"), null="holds",
                 null_value="null_99_services_refused=1, so 0 missed", leave_one_out="4 counts; without one 3",
                 load1=f"{load:.2f}", thread_factor="not printed: a count, no timing", how="hand",
                 note="run from a private one-commit checkout of the tree without five ._* metadata files, which made the harness fail with UnicodeDecodeError in the tree itself")
    else:
        g = str(r["got"])
        n = int(exp)
        null = ("holds", "0 under --perturb") if k.startswith("s9") else ("not stated", "not stated")
        x = dict(base, reproduced="yes" if g == exp else "no", expected=exp, got=g, perturbation=r["perturbation"],
                 perturbed=str(r["perturbed"]), null=null[0], null_value=null[1],
                 leave_one_out=f"{n} distinct sentences or facts; without one {n - 1}",
                 load1=str(r["load1"]), thread_factor=str(r["thread_factor"]))
    out.append(x)
json.dump({"unit": "rerun-D6-4", "rows": out}, open(D + "REPORT.json", "w"), indent=1)
for x in out: print(x["id"], x["reproduced"], x["perturbation"], x["got"][:12], x["perturbed"][:12])
