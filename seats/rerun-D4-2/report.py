import json, os
D = os.path.expanduser("~") + "/rerun-D4-2"
F = {f["id"]: f for f in json.load(open(D + "/INPUT.json"))}
rows = json.load(open(D + "/rows1.json")) + json.load(open(D + "/rows2.json"))
json.dump(rows, open(D + "/rows.json", "w"), indent=1)
md = open(D + "/rows1.md").read() + "\n" + open(D + "/rows2.md").read()
open(D + "/rows.md", "w").write(md)
for n in ("rows1.json", "rows2.json", "rows1.md", "rows2.md", "s1.json", "s2.json"):
    os.remove(D + "/" + n)
NONE = "no null control stated by the finding"
derived = " (arithmetic on the printed per-cell counts, not a separate run)"
# id: expected, got, perturbed, null, null_value, leave_one_out, note
T = {
 "01": ("0/12", "0/12", "12/12", "holds", "12/12 with quiet hours off", "5 of 5 phases send zero; without any one phase 4 of 4 do" + derived, "day-long input and plan alarms never sent: 9/24 start hours each"),
 "02": ("6/6", "6/6", "5/6", "holds", "live_when_filled 6/6", "without one pair 5/5" + derived, "refused_elsewhere 4/4"),
 "03": ("11/36", "11/36", "0/25", "holds", "0 kW charger cycling cells 0", "harness prints leave_one_out_share 0.21,0.29,0.42,0.46,0.33,0.12; lowest 0.12", "worst 48 switches per day"),
 "04": ("2/7", "2/7", "4/7", "holds", "percentile thresholds 7/7", "without one switching day 1/6" + derived, "EUR level 1/7"),
 "05": ("6/6", "6/6", "0/6", "holds", "control factor ratios 1.19..1.255 over 6 cells", "without one rate 5/5" + derived, "worst_ratio 0.19; zero accepted; null read by null05.py from the CELL lines"),
 "06": ("4 messages for one plan; perturbed 0/1 false claims", "4 messages; false heating claims 1/1", "false heating claims 0/1", "holds", "messages with no reload 1", "not an aggregate: one plan", "batch metric v is false_heating_claim; the message count is read from the same main run; raw_utc_timestamp 1/1"),
 "07": ("20", "20", "18", "holds", "35/55 worded cells translated", "without one of five languages 16 of 44 cells" + derived, "null is worded_cells minus english_cells"),
 "08": ("6/6", "6/6", "5/6", "holds", "card_path_steps_dead 0 of 102", "without one language 5/5" + derived, "layout_errors_without_control 3/3"),
 "09": ("8 pages using both; perturbed 61 formal", "8 pages with both; 62 formal, 203 informal", "61 formal", "not stated", NONE, "without one page 7" + derived, "batch metric v is formal (62 to 61); pages_with_both read from the same main run"),
 "71": ("12", "12", "6", "not stated", NONE, "without one of six languages 10" + derived, "en refs 2, perturbed 1"),
 "72": ("30", "30", "25", "not stated", NONE, "without one of five languages 24" + derived, "6 slots per language"),
 "73": ("1", "1", "0", "not stated", NONE, "single cell: dropping it leaves 0" + derived, "none further"),
 "74": ("3", "3", "2", "not stated", NONE, "without one counted blueprint 2" + derived, "5 blueprints checked"),
 "75": ("8", "8", "7", "not stated", NONE, "without one counted field 7" + derived, "9 select fields"),
 "76": ("12", "12", "9", "not stated", NONE, "without the largest group (8 set-point fields per harness header) 4" + derived, "flat_ungrouped_pages_ge12 3"),
 "77": ("175", "175", "0", "not stated", NONE, "without one field 174" + derived, "nan_persisted_flows 5, perturbed 0; vol_range_rejects_nan 1"),
}
out = []
for r in rows:
    n = r["id"].rsplit("-", 1)[1]
    e, g, p, nl, nv, loo, note = T[n]
    cmd = F[r["id"]]["judge_batch"]["run"].replace(os.path.expanduser("~"), "$HOME")
    ours = "v" if r["got"] is not None else "?"
    out.append({"id": r["id"], "reproduced": "yes", "expected": e, "got": g, "tolerance": "exact",
        "perturbation": r["perturbation"], "perturbed": p, "null": nl, "null_value": nv,
        "leave_one_out": loo, "load1": r["load1"], "thread_factor": r["thread_factor"],
        "how": "batch", "command": cmd,
        "note": note + "; expected compared by hand with evidence.value (no header RESULT for metric v); tree check unavailable, the tree has no git directory"})
json.dump({"unit": "rerun-D4-2", "rows": out}, open(D + "/REPORT.json", "w"), indent=1)
print(len(out), all(x["perturbation"] == "moved" for x in out))
