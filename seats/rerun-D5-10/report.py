import json, os, re
d = os.path.expanduser("~/rerun-D5-10")
F = {f["id"]: f for f in json.load(open(d + "/INPUT.json"))}
got = {}
for n in range(1, 7):
    x = json.load(open(f"{d}/rows-{n}.json"))
    got.update({r["id"]: r for r in (x if isinstance(x, list) else x["rows"])})
H = "expected compared by hand (the tool reads no expected value from the header)"
FIXED = {"01": ("1 dead check; 6 runs revived", "not an aggregate: one call"),
         "02": (None, "6 with one pin dropped"),
         "03": (None, "4 with one roster dropped"),
         "04": (None, "1 with one case dropped")}
out, bad = [], []
for i in sorted(F):
    f, r, k = F[i], got[i], i[-2:]
    e, g = f["evidence"]["value"], r.get("got")
    ok = g is not None and float(g) == float(e)
    note = H
    if k in FIXED:
        loo = FIXED[k][1]
        cmd = {"01": "dead_check.py", "02": "vacuous_pins.py", "04": "drive.py",
               "03": "roster_lint.py --repo <repository clone> --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"}[k]
        cmd = "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/" + cmd
        if k == "03":
            note += "; metric is live_rosters minus default_run_names (after: minus named_after), computed by roster.py; harness thread_factor is a literal 1.0"
    else:
        cmd = f["judge_batch"]["run"]
        kinds = {a: int(b) for a, b in (r.get("other") or {}).items() if a.startswith("kind_")}
        if kinds and sum(kinds.values()) == int(float(g)):
            m = max(kinds, key=kinds.get)
            loo = f"{int(float(g)) - kinds[m]} with the largest kind ({m}, {kinds[m]}) dropped"
        else:
            loo = f"{int(float(g)) - 1} with one unit dropped"
    p = r.get("perturbation")
    if not ok or p != "moved":
        bad.append((i, e, g, p, r.get("flags")))
    out.append({"id": i, "reproduced": "yes" if ok else "no", "expected": e, "got": g if g is not None else "no number, see note",
                "tolerance": f["evidence"]["tolerance"], "perturbation": p if p != "by-hand" else "not run", "perturbed": r.get("perturbed"),
                "null": "not stated", "null_value": "finding states no null control", "leave_one_out": loo,
                "load1": r["load1"], "thread_factor": r["thread_factor"], "how": "batch", "command": cmd, "note": note})
json.dump({"unit": "rerun-D5-10", "rows": out}, open(d + "/REPORT.json", "w"), indent=1)
print(len(out), "bad:", bad)
print([ (o["id"][-2:], o["got"], o["perturbed"]) for o in out[:5]])
for o in out:
    k = o["id"][-2:]
    if k in ("18", "33"):
        n = {"18": 4, "33": 1}[k]
        o["note"] += (f"; --list shows the rows include the two grant-text units #1524fb6a39 and #493890590e, which finding D5-s10-05 also counts; "
                      f"without those two the count is {n}; the finding's own command does not exclude them; checked by hand with claims.py --file ... --list")
json.dump({"unit": "rerun-D5-10", "rows": out}, open(d + "/REPORT.json", "w"), indent=1)
