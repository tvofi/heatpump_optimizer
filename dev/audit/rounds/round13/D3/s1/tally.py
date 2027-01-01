#!/usr/bin/env python3
"""D3-s1 round 13: the tally over verdicts.json, this seat's one row per mutant.

METRIC  false_kill_records = disk-confirmed mutants on which the script their own killed_by row names
        stays green, rows whose reason already sets this mutant apart left out.
RUN     python3 dev/audit/rounds/round13/D3/s1/tally.py            (reads verdicts.json and the live ledger)
        re-derive a row: disk_confirm.py inventory.json OUT.jsonl --scripts <killer> --ids <i>
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux. Exact counts.
HOOKS   tests/mutation_table.py:disposition_matches, which accepts each of these rows.
PERTURB correct one row (its killed_by names a script that does fail): false_kill_records falls by 1.
        Null: a row whose named script kills (control id 1560, guard_pins.py) is not counted.
"""
import collections, glob, json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(H + "/verdicts.json")); L = {}
for p in glob.glob("tests/mutation_ledger/*/**/*.json", recursive=True):
    d = json.load(open(p)); L[(d["anchor"], "killed_by" in d)] = d
if "--perturb" in sys.argv:
    k = next(v for v in V if v.get("disk_green")); L[(k["anchor"], True)]["killed_by"] = "tests/corrected.py"
false, said = [], []
for v in V:
    r = L.get((v["anchor"], True))
    if r and r["killed_by"] in v.get("disk_green", []) and r["old"] == v["old"]:
        (said if "equivalent" in r["reason"].lower() or "The anchor's other" in r["reason"] else false).append(v)
c = collections.Counter(v["verdict"] for v in V)
print(f"RESULT mutants={len(V)}"); [print(f"RESULT {k}={n} mutants") for k, n in sorted(c.items())]
print(f"RESULT false_kill_records={len(false)} mutants ({len({v['anchor'] for v in false})} rows)")
print("   by script", dict(collections.Counter(L[v["anchor"], True]["killed_by"] for v in false)))
print(f"RESULT documented_equivalent_twins={len(said)} mutants")
print(f"RESULT false_and_unnoticed={sum(v['verdict'] != 'killed' for v in false)} of {len(false)}")
[print("  ", v["i"], v["file"].split("/")[-1], v["line"], v["kind"], L[v["anchor"], True]["killed_by"], "|", v["verdict"], v.get("by") or "", "|", v["new"].strip()[:90]) for v in false]
t = [v for v in V if v["state"][0] == "triaged"]
print(f"RESULT gap_rows_still_unnoticed={sum(v['state'][1] == 'gap' and v['verdict'] != 'killed' for v in t)} of {sum(v['state'][1] == 'gap' for v in t)} mutants")
print(f"RESULT triaged_equivalent_but_killed={sum(v['state'][1] == 'equivalent' and v['verdict'] == 'killed' for v in t)} of {sum(v['state'][1] == 'equivalent' for v in t)} mutants")
