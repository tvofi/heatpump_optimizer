import json, os
H = os.environ["HOME"]; O = H + "/rerun-D2-2"
rows = {r["id"]: r for r in json.load(open(O + "/rows.json"))}
inp = {f["id"]: f for f in json.load(open(O + "/INPUT.json"))}
arm = "The harness runs both arms at once: batch run = control arm, batch perturbed = the finding's perturbed arm, which carries the stated value. "
hard = " thread_factor 1.0 is a constant the harness prints, not a measurement."
spec = {
 "01": ("10.487", "0.05 points (finding and header)", "10.013 (harness line understated_max_drop_most_favourable; 6 cells)", "Null: null_dry_max=0, null_empty_learner=0. understated_min=3.997. Reproduction-step harness h1_cop_identities.py by hand: derate_jump_max=0.224596 in shoulder and winter_mild, 0.0 with --perturb."),
 "71": ("1.2631", "±0.001", "single ratio, no aggregate", arm + "Control eta_control=0.5227."),
 "72": ("2", "exact", "1 (one of the 2 probes dropped; arithmetic)", arm + "Control nonfinite_nameplate=0."),
 "73": ("2", "exact", "1 (one of the 2 COP outputs, scalar and batch, dropped; arithmetic)", arm + "Control poisoned_cop_control=0."),
 "74": ("1.6098", "±0.005", "single ratio per tank; dhw_65_ratio=1.8877, buf_55_ratio=1.6098", "Perturbation by hand (lift74.py patches _max_pump_rise to the marginal_cop ceiling, so ratio 1.0 follows by construction): dhw_55 1.0000, dhw_65 1.0000, buf_55 1.0000, detected_bug 0 to 1. The batch's own perturb attempt failed on a module-name clash in the wrapper, repaired before the hand run."),
 "75": ("0.3549", "±0.005", "single difference, no aggregate", arm + "Control abs_err_control=0.0000."),
 "76": ("1.1182", "±0.02", "single difference, no aggregate", arm + "cap_drop_dry_pl0_kw printed 0.0000, cap_drop_dry_pl25_kw 0.0000, cap_drop_humid_kw 0.0000; INFO stored=17.325 (pl0), 12.994 (pl0.25), cap_dry 6.0. Same output under python3 and venv-ci python. Box clock date 2027-01-01."),
 "77": ("3.6", "exact", "single ceiling, no aggregate", arm + "Control silent_cap_power_kw=0.0000."),
 "78": ("1", "exact", "single sample, no aggregate", arm + "Control samples_high_rejected=0."),
}
out = []
for fid, f in inp.items():
    k = fid.split("-")[-1]; r = rows[fid]; exp, tol, loo, note = spec[k]; e = float(exp)
    if k == "01" or k == "74": got = float(r["got"])
    else: got = float(r["perturbed"])
    t = 0 if tol == "exact" else float(tol.split()[0].lstrip("±"))
    per, pv = r["perturbation"], r["perturbed"]
    if k == "74": per, pv = "moved", 1.0
    cmd = f["judge_batch"]["perturb"] if k not in ("01", "74") else f["judge_batch"]["run"] + " ;; perturb: " + f["judge_batch"]["perturb"]
    out.append({"id": fid, "reproduced": "yes" if abs(got - e) <= t + 1e-9 else "no", "expected": e, "got": got, "tolerance": tol,
        "perturbation": per, "perturbed": float(pv), "null": "holds" if k == "01" and float(r["null_value"]) == 0 else "not stated",
        "null_value": float(r["null_value"]) if k == "01" else "finding states no null control", "leave_one_out": loo,
        "load1": float(r["load1"]), "thread_factor": float(r["thread_factor"]), "how": "hand" if k == "74" else "batch",
        "command": cmd.replace(H, "$HOME"), "note": note + ("" if k == "01" else hard) + " judge_batch flagged 'tree unchecked' (tree is not a git worktree)."})
json.dump({"unit": "rerun-D2-2", "rows": out}, open(O + "/REPORT.json", "w"), indent=1)
for x in out: print(x["id"], x["reproduced"], x["got"], x["perturbation"], x["perturbed"])
