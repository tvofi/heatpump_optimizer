import json, os
H = os.path.expanduser("~")
D = H + "/rerun-D6-1"
F = {f["id"]: f for f in json.load(open(D + "/INPUT.json"))}
rows = json.load(open(D + "/rows1.json")) + json.load(open(D + "/rows2.json"))
json.dump(rows, open(D + "/rows.json", "w"), indent=1)
open(D + "/rows.md", "w").write(open(D + "/rows1.md").read() + "\n" + open(D + "/rows2.md").read())
for n in ("rows1.json", "rows2.json", "rows1.md", "rows2.md", "s1.json", "s2.json"):
    os.remove(D + "/" + n)
EXTRA = {
 "D6-s1-03": "REPO is a full clone; companion release_entry_version.py not run (not the evidence command)",
 "D6-s2-05": "perturbed value read from receipt_names_a_saving_control, the harness's month with savings_sek 120",
 "D6-s2-08": "printed as 3 of 3",
 "D6-s2-10": "HPO_ANATOMY_SVG drawn by reverse_svg.sh with reverse_paint.patch in a scratch copy; band part run with probes_e.py band_width_by_lead: 4 narrowing steps, 0 with a running maximum, half width 2.0 K at 1 h and 0.4 K at 24 h",
}
out = []
for r in rows:
    f = F[r["id"]]
    e, g, p = str(f["evidence"]["value"]), r["got"], r["perturbed"]
    tol = f["evidence"]["tolerance"]
    gv = float(g)
    ok = abs(gv - float(str(e).split()[0])) <= (1 if tol.startswith("±") else 0)
    if r["id"] == "D6-s2-02":
        loo = "not a count over cells: a pixel share of one figure"
    elif r["id"] in ("D6-s2-04", "D6-s2-09"):
        loo = "not a count over cells: a single physical value"
    elif r["id"] == "D6-s2-10":
        loo = "not a count over cells: one yes/no flag"
    else:
        n = int(gv)
        loo = ("single unit: dropping it leaves 0" if n == 1 else f"without one unit {n-1}") + " (arithmetic on the printed count, not a separate run)"
    tf = r["thread_factor"] or "not printed by the harness"
    out.append({"id": r["id"], "reproduced": "yes" if ok else "no", "expected": e, "got": g, "tolerance": tol,
        "perturbation": r["perturbation"], "perturbed": p, "null": "not stated", "null_value": "no null control stated by the finding",
        "leave_one_out": loo, "load1": r["load1"], "thread_factor": tf, "how": "batch",
        "command": f["judge_batch"]["run"].replace(H, "$HOME"),
        "note": (EXTRA.get(r["id"], "") + "; " if r["id"] in EXTRA else "") + "expected compared by hand with evidence.value; tree check unavailable (no git directory)"})
json.dump({"unit": "rerun-D6-1", "rows": out}, open(D + "/REPORT.json", "w"), indent=1)
print(len(out), sorted({x["reproduced"] for x in out}), sorted({x["perturbation"] for x in out}))
