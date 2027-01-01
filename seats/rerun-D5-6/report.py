import json, os, collections
H = os.path.expanduser("~")
D = H + "/rerun-D5-6"
REPO_PATH = os.environ.get("CLONE", "clone-unset")
F = {f["id"]: f for f in json.load(open(D + "/INPUT.json"))}
rows = sum((json.load(open(f"{D}/rows{i}.json")) for i in range(1, 5)), [])
json.dump(rows, open(D + "/rows.json", "w"), indent=1)
open(D + "/rows.md", "w").write("\n".join(open(f"{D}/rows{i}.md").read() for i in range(1, 5)))
for i in range(1, 5):
    for n in (f"rows{i}.json", f"rows{i}.md", f"s{i}.json"):
        os.remove(f"{D}/{n}")
out = []
for r in rows:
    f = F[r["id"]]
    e = str(f["evidence"]["value"])
    g, p = r["got"], r["perturbed"]
    n = int(float(g)) if g is not None else None
    ok = g is not None and float(g) == float(e)
    loo = ("not run: no value" if n is None else "single unit: dropping it leaves 0" if n == 1
           else f"without one unit {n-1}" if n else "count is zero")
    if n:
        loo += " (arithmetic on the printed count, not a separate run)"
    note = "expected compared by hand with evidence.value; tree check unavailable (no git directory), file hashes compared before and after all shards"
    if int(r["id"].rsplit("-", 1)[1]) >= 39:
        note += "; --repo is a clone of the repository holding the baseline commit, as the export has no git directory"
    out.append({"id": r["id"], "reproduced": "yes" if ok else "no" if g is not None else "not run",
        "expected": e, "got": g if g is not None else "no value printed", "tolerance": "exact",
        "perturbation": r["perturbation"] if r["perturbation"] in ("moved", "not-moved", "wrong-direction") else "not run",
        "perturbed": p if p is not None else "no value printed",
        "null": "not stated", "null_value": "no null control stated by the finding",
        "leave_one_out": loo, "load1": r["load1"] or "none printed", "thread_factor": r["thread_factor"] or "none printed",
        "how": "batch", "command": f["judge_batch"]["run"].replace(H, "$HOME").replace(REPO_PATH, "<clone>"), "note": note})
json.dump({"unit": "rerun-D5-6", "rows": out}, open(D + "/REPORT.json", "w"), indent=1)
c = collections.Counter
print(len(out), c(x["reproduced"] for x in out), c(x["perturbation"] for x in out), c(str(r["rc"]) for r in rows), max(float(r["thread_factor"] or 0) for r in rows))
for name in ("INPUT.json", "rows.json", "rows.md"):
    s = open(f"{D}/{name}").read().replace(REPO_PATH, "<clone>").replace(H, "$HOME")
    open(f"{D}/{name}", "w").write(s)
