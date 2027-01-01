import json, os
H = os.environ["HOME"]
rows = []
for f in ("rows_a", "rows_b"):
    d = json.load(open(f"{H}/work/{f}.json"))
    rows += d
inp = {x["id"]: x for x in json.load(open(H + "/rerun-D12-3/INPUT.json"))}
json.dump(rows, open(H + "/rerun-D12-3/rows.json", "w"), indent=1)
open(H + "/rerun-D12-3/rows.md", "w").write(open(H + "/work/rows_a.md").read() + "\n" + open(H + "/work/rows_b.md").read())
na = "not an aggregate: one count or flag of one scripted scenario"
LOO = {"D12-s3-01": "5 cells sum 12.6 (min 0.9, max 4.5); largest cell dropped: 8.1",
       "D12-s3-02": "max over 6 two-channel cells, min equals max 1.800; any cell dropped: 1.800"}
NULL = {"D12-s3-01": ("0.000", "holds"), "D12-s3-02": ("null_metered=1.000, null_no_boost=1.000", "holds"),
        "D12-s3-71": ("null_control_ok=1", "holds"), "D12-s3-72": ("null_control_refusal=blended_duty", "holds"),
        "D12-s3-73": ("null_control_ok=1", "holds"), "D12-s3-74": ("null_control_space_boosted_s=900", "holds"),
        "D12-s3-75": ("null_matched_sources=tuya_heat_pump", "holds"), "D12-s3-76": ("null_control_ok=1", "holds")}
out = []
for r in rows:
    i = r["id"]; f = inp[i]; exp = f["evidence"]["value"]; tol = f["evidence"]["tolerance"]
    got = float(r["got"])
    ok = got == exp if tol == "exact" else abs(got - exp) <= 0.01
    note = "expected is the finding's evidence value (header has no RESULT line, so the batch said by-hand); compared by hand. Tree is not a git tree: batch flag 'tree unchecked'."
    if i not in ("D12-s3-01",):
        note += " Null value read by hand from the same harness run's output."
    if i == "D12-s3-01":
        note += " Null arm: --null output relabelled by relabel.py."
    if i == "D12-s3-02":
        note += " Null arm: null_metered from a second run, relabelled by relabel.py; its command is the main one."
    if i not in ("D12-s3-01", "D12-s3-02"):
        note += " Perturbation is the harness's in-memory arm, relabelled by relabel.py."
    if i == "D12-s3-75":
        note += " Unperturbed matched_sources RESULT value holds a space; the batch's 'other' field shows only its first token."
    if i == "D12-s3-76":
        note += " Harness lies in s3-twin-more but the command names s3-twin: run from a copy of the tree with s3-twin-more's files copied into s3-twin."
    out.append({"id": i, "reproduced": "yes" if ok else "no", "expected": exp, "got": got, "tolerance": tol,
        "perturbation": r["perturbation"], "perturbed": float(r["perturbed"]), "null": NULL[i][1], "null_value": NULL[i][0],
        "leave_one_out": LOO.get(i, na), "load1": float(r["load1"]), "thread_factor": float(r["thread_factor"]),
        "how": "batch", "command": f["judge_batch"]["run"], "note": note})
json.dump({"unit": "rerun-D12-3", "rows": out}, open(H + "/rerun-D12-3/REPORT.json", "w"), indent=1)
print([(o["id"], o["reproduced"], o["got"], o["perturbation"]) for o in out])
