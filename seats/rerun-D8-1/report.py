"""Merge the three shards into rows.json, rows.md and REPORT.json."""
import ast, json, os, re
H = os.path.expanduser("~")
D = H + "/rerun-D8-1/"
inp = json.load(open(D + "INPUT.json"))
rows = {}
for i in (1, 2, 3):
    for r in json.load(open(D + f"rows{i}.json")):
        r = dict(r)
        if i == 2 and r["id"] == "D8-s2-72":
            continue  # the run that crashed; rows2.json keeps it
        rows[r["id"]] = r
ordered = [rows[f["id"]] for f in inp]
json.dump(ordered, open(D + "rows.json", "w"), indent=1)
md = [open(D + f"rows{i}.md").read().splitlines() for i in (1, 2, 3)]
byid = {l.split("|")[1].strip(): l for m in md for l in m[2:] if not (m is md[1] and l.startswith("| D8-s2-72 "))}
open(D + "rows.md", "w").write("\n".join(md[0][:2] + [byid[f["id"]] for f in inp]) + "\n")

loo = {}
for line in open(D + "loo.txt"):
    m = re.match(r"LOO (\S+) total=(\d+) per=(\{.*\}) dropped=(\S+) rest=(\d+)", line)
    if m:
        loo[m[1]] = f"{m[5]} (total {m[2]}, dropped {m[4]}; cells {ast.literal_eval(m[3])})"
loo.update({
    "D8-s1-01": "480 (harness line: 6 topologies, min 96, max 96)",
    "D8-s1-02": "180 (harness line: 6 topologies, min 36, max 36)",
    "D8-s1-03": "13 (harness line: 6 topologies, min 1, max 3)",
    "D8-s1-71": "not an aggregate: one difference of two readings",
    "D8-s1-72": "2 (total 4: 2 cases of 2 entities; one case dropped)",
    "D8-s1-73": "not an aggregate: one sensor value",
    "D8-s1-74": "not an aggregate: one 0/1 mismatch",
    "D8-s1-75": "not run: a count of steps in one 96-step horizon; the other heat-loss arm prints 58",
})
null_src = {
    "D8-s1-01": "expired_auto", "D8-s1-02": "control_auto+control_heatdhw",
    "D8-s1-03": "control_two_tank+control_half_full_advice",
    "D8-s1-04": "invented_cop_thermometer+invented_cop_forecast", "D8-s1-71": "cop_gap_null",
    "D8-s1-72": "disagreeing_attrs_null", "D8-s1-73": "gap_sek_at_two", "D8-s1-74": "mismatch_null_no_horizon",
    "D8-s1-75": "preheat_weather_hl135", "D8-s2-01": "null_limit_worded_as_limit",
    "D8-s2-71": "null_control_default_shown_splits", "D8-s2-72": "null_control_missed_splits",
    "D8-s2-73": "null_control_en+null_control_min_power", "D8-s2-74": "null_control_siblings+null_control_en",
}
out = []
for f in inp:
    i, r = f["id"], rows[f["id"]]
    exp, stated_null = f["evidence"]["value"], f["null_control"]["value"]
    note = (f"metric {r['metric']}; null read from {null_src[i]} (finding states {stated_null}); "
            "harness header states no RESULT value, so expected is the finding's evidence.value, compared by hand")
    if i == "D8-s1-73":
        note += "; gap_sek_at_zero equals gap_sek_at_45 in the finding's header"
    if i == "D8-s2-72":
        note += ("; on the measured tree main, perturbation and null all ended rc=1 (UnicodeDecodeError: "
                 "macOS '._*.py' metadata files in the package directory); row measured on a copy of the tree "
                 "without '._*' files")
    out.append({
        "id": i, "reproduced": "yes" if float(r["got"]) == float(exp) else "no", "expected": exp, "got": r["got"],
        "tolerance": "exact", "perturbation": r["perturbation"], "perturbed": r["perturbed"],
        "null": "holds" if float(r["null_value"]) == float(stated_null) else "fails", "null_value": r["null_value"],
        "leave_one_out": loo[i], "load1": r["load1"], "thread_factor": r["thread_factor"], "how": "batch",
        "command": f["judge_batch"]["run"], "note": note,
    })
assert len(out) == 14
json.dump({"unit": "rerun-D8-1", "rows": out}, open(D + "REPORT.json", "w"), indent=1)
for o in out:
    print(o["id"], o["reproduced"], o["got"], o["perturbation"], o["perturbed"], o["null"], o["null_value"], o["load1"], o["thread_factor"])
