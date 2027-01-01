import json, os
H = os.environ["HOME"]
W = H + "/work/"
load = lambda n: {r["id"]: r for r in json.load(open(W + n + ".json"))}
rows = {**load("d14_rows_a"), **load("d14_rows_c"), **load("d14_rows_d")}
inp = {x["id"]: x for x in json.load(open(H + "/rerun-D14-3/INPUT.json"))}
ids = sorted(inp)
json.dump([rows[i] for i in ids], open(H + "/rerun-D14-3/rows.json", "w"), indent=1)
md = "".join(open(W + n + ".md").read() + "\n" for n in ("d14_rows_a", "d14_rows_c", "d14_rows_d"))
open(H + "/rerun-D14-3/rows.md", "w").write(
    "Three batches. For 01, 03, 04, 05 the later table (ids 01,03,04,05 only) supersedes the first.\n\n" + md)
k = lambda i: i[-2:]
NOTLOO = "not an aggregate: one count of one planted case"
LOO = {
 "01": "13 seams over 7 classes; largest class (P1, 4) dropped: 9 (from the per-class output, not re-run)",
 "02": NOTLOO,
 "03": "2 missed of 4 edits; one missed edit dropped: 1 of 3 (from the per-arm output, not re-run)",
 "04": "3 dead commands of 3 classes; one dropped: 2 of 2 (from the per-class output, not re-run)",
 "05": NOTLOO,
 "71": "5 retained of 5, one per coordinator; one dropped: 4 of 4 (from the count, not re-run)",
 "72": "3 = 1 early return + 2 exception; the exception branch dropped: 1 (from the per-branch output, not re-run)",
 "73": "25 attempts; one dropped: 24; the runner-minutes (260.3) were not recomputed leave-one-out",
 "74": "8 = 2 open_but_ratcheted + 6 stale_count; the larger group dropped: 2 (from the per-group output, not re-run)",
 "75": "3 stale of 5 anchors; one stale anchor dropped: 2 of 4 (from the per-anchor output, not re-run)",
}
NULL = {
 "01": ("holds", "unplanted run: base_rc=0, classes_read=27"),
 "02": ("holds", "null_bot=0"),
 "03": ("holds", "ARM null full=0 ratchet_form=0 card_mjs_rc=0"),
 "04": ("holds", "null_dead=0"),
 "05": ("holds", "null_accepted=0"),
 "71": ("holds", "--null torn_alive=0"),
 "72": ("holds", "--null leaked_attrs=0"),
 "73": ("holds", "--null-head class_count=0"),
 "74": ("not stated", "the finding carries no null_control"),
 "75": ("holds", "--null stale_plants=0"),
}
COPY = ("Run tree: a copy of audit-r13-baseline with the seat directory's dev/ laid over it and committed to a new "
        "local git repo (the seat directory holds dev/ only, and two harnesses need git HEAD). ")
EXTRA = {
 "01": "got is recorded_slack, the finding's value; the perturbation is planted_accepted 2 -> 0 (the harness's tight-record arm, relabelled). First run had five AppleDouble ._* files and gave base_rc=1 and a KeyError; they were removed from the copy and it was run again.",
 "02": "Perturbation and null are arms of the same run, relabelled by relabel.py.",
 "03": "First run with the ._* files present gave missed_by_gate=0 (flagged_by_full=0); re-run without them. The null arm's line was read from a further plain run of the harness. perturbed is the harness's own formula over full and card.mjs rc.",
 "04": "Batch said not-moved (perturbed 3) in the run tree: the added --py-json program failed there for lack of tags and history. Perturbation re-run by hand: ledger_commands.py in a clone of origin checked out at the finding's baseline_sha, same dev/ overlay, ._* removed: dead_commands=3, null_dead=0, perturbed_dead=2.",
 "05": "First run crashed on the ._* files (UnicodeDecodeError); re-run without them.",
 "74": "",
 "75": "harness_path names s2-twin but the file lies in s2-twin-more; it was copied into s2-twin in the run tree. control_rc=1 on the baseline arm; the harness reports void_families without checking their anchors.",
}
out = []
for i in ids:
    r, f, n = rows[i], inp[i], k(i)
    exp = f["evidence"]["value"]
    got = float(r["got"])
    if n == "01":
        got = float(r["other"]["recorded_slack"])
    perturbed, moved, how = float(r["perturbed"]), r["perturbation"], "batch"
    if n == "04":
        perturbed, moved, how = 2.0, "moved", "hand"
    cmd = f["judge_batch"]["run"]
    if n == "04":
        cmd += " ; perturbation by hand: bash i4_hist.sh"
    tf = r.get("thread_factor")
    tf = float(tf) if tf else "not printed by the harness"
    out.append({"id": i, "reproduced": "yes" if got == float(exp) else "no", "expected": exp, "got": got,
        "tolerance": f["evidence"]["tolerance"], "perturbation": moved, "perturbed": perturbed,
        "null": NULL[n][0], "null_value": NULL[n][1], "leave_one_out": LOO[n], "load1": float(r["load1"]),
        "thread_factor": tf, "how": how, "command": cmd,
        "note": (COPY + EXTRA.get(n, "") + " Expected is the finding's evidence value (no RESULT line in the header).").strip()})
json.dump({"unit": "rerun-D14-3", "rows": out}, open(H + "/rerun-D14-3/REPORT.json", "w"), indent=1)
print([(o["id"], o["reproduced"], o["got"], o["perturbation"], o["null"]) for o in out])
