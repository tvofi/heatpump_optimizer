import json, os
H = os.path.expanduser("~")
R = {r["id"]: r for r in json.load(open("rows.json"))}
F = {f["id"]: f for f in json.load(open("INPUT.json"))}
S = {
 "D0-s1-01": dict(tol="±0.01", null="holds",
  loo="grid re-run (1200 hot-water cells, 4 shards): 393 parity-ok 24 h cells mean 0.2826 SEK, min -0.4005, max 1.5084; mean without the most favourable cell 0.2795 (400 cells incl. 7 parity-fail: mean 0.2977, max 3.8782)",
  note="Second stated perturbation --floor-power 2.0: 4.8992 SEK (printed line: shipped hot-water bill 19.051, plan bill 45.394). Grid: 309 of 1200 hot-water cells have shipped shortfall > 0; --close-shortfall re-run of 309: 309 parity-ok with zero DP breach price, 301 with positive gain. Null: the flat twin cell gives 0.2118 (stated 0.2118; the finding says it does not vanish). Closed-loop step (dhw_loop.py) not run. The batch column 'reproduced' reads by-hand because the header has no RESULT line; compared here with evidence.value."),
 "D0-s1-02": dict(tol="±0.01", null="holds",
  loo="grid re-run of all 800 24 h cells: max gap 0.8296, mean 0.0099, 17 cells over 0.1; mean without the most favourable cell 0.0089; 1 of 100 flat cells over 0.1",
  note="48 h grid claim (39 of 800, largest 2.11), which_seed.py and the 30 min re-planned loop not run. Compared with evidence.value (no header RESULT line)."),
 "D0-s1-71": dict(tol="+/-0.15 SEK", null="holds",
  loo="7 non-flat cells: mean 0.566745, without the most favourable cell 0.483149",
  note="Perturbation is the env switch DESCEND_WITH_CONT=0 restoring baseline. Flat-null mean 0.106220 (stated 0.10622), flat max 0.276908; the effect is not zero at flat prices. Printed MPC: winter_extreme cost saving -2.286836 SEK, violation delta 0.001991; flat saving 3.118467 SEK, violation delta 0; all_feasible=1."),
 "D0-s1-72": dict(tol="+/-0.15 SEK", null="holds",
  loo="7 non-flat cells: mean 0.830552, without the most favourable cell 0.642983",
  note="RESOLVED_CAP_PERTURB=2 gives 0.000000. Flat-null mean 0.124196 (max 0.174753); not zero at flat prices. step0_moves=9, all_feasible=1."),
 "D0-s1-73": dict(tol="exact", null="holds", perturbation="moved", perturbed=0.0, how="hand",
  loo="7 pinned/capped cases: dropping the largest (space_only_pins_off_flat, 55906.629) leaves a maximum of 55305.473 (dhw_pins_off_flat)",
  note="Batch perturbation column is by-hand (no perturb command). By hand: ran the harness once and read its clip=1 CASE lines, max_distort=0.000 in every case; unclipped_candidates 24 -> 0, rank_inversions 3 -> 0. top1_changed_baseline=1, max_budgeted_obj_gain=0.000000. Null (no pins) distortion 0."),
 "D0-s1-74": dict(tol="+/-0.20 SEK", null="holds",
  loo="8 non-flat cells: mean 0.641991, without the most favourable cell 0.311364",
  note="PEAK_HINGE_PERTURB=0 gives 0.000000. Flat-null mean 0.071014 (max 0.142029); step0_moves=8. Closed-loop money not measured by the harness."),
}
rows = []
for i, f in F.items():
    r, s, jb = R[i], S[i], f["judge_batch"]
    exp = f["evidence"]["value"]
    got = float(r["got"])
    tol = 0.0 if s["tol"] == "exact" else float(s["tol"].split()[0].lstrip("±+/-"))
    ok = got == exp if s["tol"] == "exact" else abs(got - exp) <= tol
    cmd = "run: " + jb["run"] + " | perturb: " + jb.get("perturb", "read clip=1 CASE lines of the run command") + " | null: " + jb["null"]
    rows.append({"id": i, "reproduced": "yes" if ok else "no", "expected": exp, "got": got, "tolerance": s["tol"],
        "perturbation": s.get("perturbation", r["perturbation"]), "perturbed": s.get("perturbed", r["perturbed"]),
        "null": s["null"], "null_value": float(r["null_value"]), "leave_one_out": s["loo"],
        "load1": float(r["load1"]), "thread_factor": float(r["thread_factor"]), "how": s.get("how", "batch"),
        "command": cmd.replace(H, "$HOME"), "note": s["note"]})
json.dump({"unit": "rerun-D0-1", "rows": rows}, open("REPORT.json", "w"), indent=1)
for x in rows:
    print(x["id"], x["reproduced"], x["expected"], x["got"], x["perturbation"], x["perturbed"], x["null_value"])
