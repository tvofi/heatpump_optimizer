import json, os
H = os.path.expanduser("~")
D = H + "/rerun-D16-3"
F = {f["id"]: f for f in json.load(open(D + "/INPUT.json"))}
rows = json.load(open(D + "/rows1.json")) + json.load(open(D + "/rows2.json"))
json.dump(rows, open(D + "/rows.json", "w"), indent=1)
open(D + "/rows.md", "w").write(open(D + "/rows1.md").read() + "\n" + open(D + "/rows2.md").read())
for n in ("rows1.json", "rows2.json", "rows1.md", "rows2.md", "s1.json", "s2.json"):
    os.remove(D + "/" + n)
NS = "no null control stated by the finding"
a = " (arithmetic on the printed counts, not a separate run)"
T = {
 "01": ("8", "8", "0", "0", "without one of 8 counted cells 7" + a, "left_gone 14 of 30; left_entities_live 3; space_rule_r_left 0"),
 "02": ("27", "27", "0", "0", "harness prints 25 with its most favourable cell dropped; cell min 0, max 2", "24 cells; --perturb-order"),
 "03": ("2", "2", "0", "0", "without one entity 1" + a, "--perturb-retry"),
 "04": ("24", "24", "0", "0", "not a multi-cell aggregate: one drive over 24 cycles", "latched 1"),
 "05": ("0", "0", "2294", "1353", "not a multi-cell aggregate: one run of cells.py", "site_calls 2294; blind_cells 42; script_error None"),
 "06": ("24", "24", "0", "0", "not a multi-cell aggregate: one drive over 24 cycles", "null_space_circuit_left 0; notices 0"),
 "71": ("2", "2", "0", None, "without one slot 1" + a, "unrestored_on_remove 2, perturbed 0"),
 "72": ("2", "2", "0", None, "without one slot 1" + a, "mode_off_immediate_unrestored 2 and clear_silent_unrestored 1, perturbed 0 each"),
 "73": ("3", "3", "0", None, "without one slot 2" + a, "value read as gchv_tail_unrestored; silent_unrestored_when_mode_fails 1, perturbed 0"),
 "74": ("1", "1", "0", None, "single write: dropping it leaves 0" + a, "old_entity_restored 0, perturbed 1"),
 "75": ("0", "0", "1", None, "count is zero: dropping a cell cannot change it", "fallback_tripped 1; restored_on_trip 0"),
 "76": ("0", "0", "1", None, "count is zero: dropping a cell cannot change it", "value read as mode_off_restored_after_recovery; unload_final_restored 0, perturbed 1"),
 "77": ("3", "3", "0", None, "without one case 2" + a, "switch ledger deltas 1 and 1; pump_mode_returned_true 1"),
 "78": ("2", "2", "0", None, "without one publish 1" + a, "baseline_sent_returned 1; baseline_arm_returned 0"),
}
out = []
for r in rows:
    e, g, p, nv, loo, note = T[r["id"].rsplit("-", 1)[1]]
    assert (r["got"], r["perturbed"]) == (g, p), r["id"]
    assert nv is None or r["null_value"] == nv, r["id"]
    assert g == str(F[r["id"]]["evidence"]["value"]), r["id"]
    out.append({"id": r["id"], "reproduced": "yes", "expected": e, "got": g, "tolerance": "exact",
        "perturbation": r["perturbation"], "perturbed": p,
        "null": "not stated" if nv is None else "holds", "null_value": NS if nv is None else nv,
        "leave_one_out": loo, "load1": r["load1"], "thread_factor": r["thread_factor"], "how": "batch",
        "command": F[r["id"]]["judge_batch"]["run"].replace(H, "$HOME"),
        "note": note + "; expected compared by hand with evidence.value; run in a copy of the export tree with the seat directory's dev/ laid over it and five ._ metadata files removed; tree check unavailable (no git directory)"})
json.dump({"unit": "rerun-D16-3", "rows": out}, open(D + "/REPORT.json", "w"), indent=1)
print(len(out), sorted({x["perturbation"] for x in out}))
