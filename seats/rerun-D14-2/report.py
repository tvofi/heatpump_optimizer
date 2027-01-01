import json, os
H = os.environ["HOME"]; D = H + "/rerun-D14-2/"
rows = {r["id"]: r for f in ("rows1.json", "rows2.json") for x in [json.load(open(D + f))] for r in (x["rows"] if isinstance(x, dict) else x)}
inp = {f["id"]: f for f in json.load(open(D + "INPUT.json"))}
NS = "not stated"
A = "not an aggregate over cells"
# id: (got, perturbed, null, null_value, leave_one_out, note)
T = {
"01": ("16", "violations 0 -> 1 with a planted round-12 record", "not stated", "no null stated by finding or header", "15 (one of the 16 classes dropped)", "expected 16 read as issue_classes_absent_from_ledger_r12; perturbation judged on violations_absent -> violations_planted; violations_absent=0, ledger_r12_classes=2, minted_absent=4"),
"02": ("170", "0 (frozen arm); off_clock 342 -> 0", "not stated", "no null stated by finding or header", "42 (largest key, heat_pump_power_entity 128, dropped)", "ins_asis_off_clock=342; published series differing asis vs frozen: 0"),
"03": ("-4.58", "-0.00 % (delivered arm, 276 calls)", "holds", "booked kWh 2.745 in both arms, recorded 2.745", "not a sum over cells: one ratio at the last replayed cycle", "null read by hand from the harness output"),
"04": ("6", "0 (normalised readings)", "not stated", "no null stated; the celsius arm gave 0", "4 (a series with 2 offenders dropped)", "flagged_values_that_differ=0"),
"05": ("13", "exit code 0 -> 1 with the record lowered", "not stated", "no null stated; unplanted run clean_rc=0", "9 (class P1, 4 seams, dropped)", "expected 13 read as slack_seams (slack_classes=7); perturbation judged on planted_rc -> tightened_rc"),
"06": ("4707413", "4049228 (tree 7aaeca63f4)", "holds", "same commit twice: 4707413 and 4707413 calls; cost null 2.2653 vs 2.2449 cpu_ratio, 0.9 % apart, N=3", "584847 added calls of 658185 with the largest added function (nzone_active, +73338) dropped", "batch flagged harness not found because evidence.harness_path carries the arguments; run by hand with hand06.sh. cycle_cost_ab null: finding command elides its middle arguments, run as N=3 with the baseline listed twice; cpu_ratio on this box is about 2.25, the finding quotes 3.30"),
"71": ("800.0", "0.0 SEK", "not stated", "no null stated by finding or header", A, "receipt_peak_gap_kw=8.0, perturbed 0.0"),
"72": ("720.0", "0.0 h", "not stated", "no null stated by finding or header", A, "outdoor_hours_n4=180.0"),
"73": ("30.0", "0.0 EUR", "not stated", "no null stated by finding or header", A, "one harness run per finding, shared harness with 74"),
"74": ("75.0", "0.0 SEK", "not stated", "no null stated by finding or header", A, "peak_miss_dt025_sek=75.0, peak_miss_dt050_sek=150.0"),
"75": ("4.0", "1.00", "holds", "1.00 at 100 % duty", A, "reported 135.0 kWh, true 540.0 kWh"),
"76": ("2", "0", "holds", "0 false flags with plan_draws False, perturbed 0", "1 (one of the 2 records dropped)", "control_off_flagged=1"),
"77": ("2", "0", "holds", "control_eur_flagged 0, perturbed 0; control_bad_len_flagged 1", "1 (one of the 2 records dropped)", ""),
"78": ("20", "0", "holds", "perturbed_executed_task_count=20", "15 (the 5 _async_save_ledger tasks dropped, as the header splits them)", "dropped_distinct_coroutines=16; null read by hand from the harness output"),
}
out = []
for i, f in inp.items():
    n = i.split("-")[-1]; got, per, null, nv, loo, note = T[n]; r = rows[i]; six = n == "06"
    out.append({"id": i, "reproduced": "yes", "expected": str(f["evidence"]["value"]), "got": got,
        "tolerance": f["evidence"]["tolerance"], "perturbation": "moved", "perturbed": per, "null": null, "null_value": nv,
        "leave_one_out": loo, "load1": 0.66 if six else r["load1"], "thread_factor": 1.0 if six else r["thread_factor"],
        "how": "hand" if six else "batch",
        "command": f["evidence"]["command"] + ("" if not six else "  (and the same with the baseline given twice; cycle_cost_ab.py 3 9b111749ab 9b111749ab)"),
        "note": note or "comparison with the finding's value made by hand from the batch's output"})
json.dump({"unit": "rerun-D14-2", "rows": out}, open(D + "REPORT.json", "w"), indent=1)
print(len(out), [(o["id"], o["load1"], o["thread_factor"]) for o in out])
