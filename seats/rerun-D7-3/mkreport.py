import json, os
H = os.environ["HOME"]
W, D = H + "/work/d7/", H + "/rerun-D7-3/"
s3 = [r for i in (1, 2, 3) for r in json.load(open(W + f"rows{i}.json")) if int(r["id"].rsplit("-", 1)[1]) <= 11]
rows = s3 + json.load(open(W + "rows-twin.json"))
json.dump(rows, open(D + "rows.json", "w"), indent=1)
md = open(W + "rows1.md").read().splitlines()[:2]
for f, keep in (("rows1.md", 11), ("rows2.md", 11), ("rows-twin.md", 99)):
    md += [l for l in open(W + f).read().splitlines()[2:] if int(l.split("|")[1].strip().rsplit("-", 1)[1]) <= keep]
open(D + "rows.md", "w").write("\n".join(md) + "\n")
for i in (1, 2, 3):
    os.path.exists(D + f"rows{i}.md") and os.remove(D + f"rows{i}.md")
inp = {f["id"]: f for f in json.load(open(D + "INPUT.json"))}
exp = dict(zip("01 02 03 04 05 06 07 08 09 10 11 71 72 73 74 75 76 77 78 79 80 81".split(),
               "2 6 5 38 7 372 12 5 1 0 1 29 1 2 1 3 2 6 5 1 5 4".split()))
one = lambda n, what: f"{n} {what}; without one {n - 1}"
loo = {"01": one(2, "of 19 targets"), "02": one(6, "of 11 weights"), "03": one(5, "of 10 powers"),
       "04": one(38, "of 200 probes"), "05": one(7, "of 20 probes"),
       "06": "372 over 12 learners; without bucket (1,1) with 180: 192", "07": one(12, "attributes"),
       "08": one(5, "functions"), "09": "a distinct-value count, not a sum over cells", "10": "a single call count, not a sum over cells",
       "11": one(1, "function"), "71": one(29, "modules"), "72": one(1, "module"), "73": one(2, "fields"),
       "74": one(1, "attribute"), "75": one(3, "locals"), "76": one(2, "imports"), "77": one(6, "probes"),
       "78": one(5, "helpers"), "79": "a 1/0 indicator, not an aggregate", "80": one(5, "of 9 probes"), "81": one(4, "guards")}
out = []
for r in rows:
    n = r["id"].rsplit("-", 1)[1]
    f = inp[r["id"]]
    null, nv = "not stated", "not stated"
    if n == "02":
        null, nv = "holds", "learning off: 0 of 11 differ (CELL lines of the main run)"
    if n == "09":
        null, nv = "holds", "null_changed=0 (same run)"
    note = "expected is the finding's evidence value, compared by hand"
    if n == "10":
        note += "; perturbed arm runs features_actuation as the finding states"
    if int(n) >= 71:
        note += "; run from a copy of the tree without five ._* metadata files, which made this harness fail with UnicodeDecodeError in the tree itself"
    if 77 <= int(n) <= 80:
        note += "; the batch's 'no' came from an unfilled header placeholder read as expected"
    out.append({"id": r["id"], "reproduced": "yes" if str(r["got"]) == exp[n] else "no", "expected": exp[n],
        "got": str(r["got"]), "tolerance": f["evidence"]["tolerance"], "perturbation": r["perturbation"],
        "perturbed": str(r["perturbed"]), "null": null, "null_value": nv, "leave_one_out": loo[n],
        "load1": str(r["load1"]), "thread_factor": str(r["thread_factor"]), "how": "batch",
        "command": f["judge_batch"]["run"], "note": note})
json.dump({"unit": "rerun-D7-3", "rows": out}, open(D + "REPORT.json", "w"), indent=1)
for x in out: print(x["id"], x["reproduced"], x["perturbation"], x["got"], x["perturbed"])
print(len(out))
