import json, os, re
h = os.path.expanduser("~"); d = h + "/rerun-D0-3"
x = json.load(open(d + "/rows.json")); got = {r["id"]: r for r in (x if isinstance(x, list) else x["rows"])}
def res(tag): return dict(re.findall(r"RESULT (\w+)=(\S+)", open(f"{h}/work/{tag}.out").read()))
m73 = res("D0-s3-73-run"); p73 = res("D0-s3-73-perturb"); t71 = res("D0-s3-71-retake")
TREE = "run from the baseline tree: the D0-s3 worktree holds dev/ only, its report directories identical to the baseline's; expected compared by hand (no RESULT line in the header)"
D = "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/"
R = {
 "01": (5.0823, 5.0823, "+-3 %", "5.0823 -> 1.6609", "holds", "surplus_flat=0.0000 on 4 flat cells", "3.8135 (surplus_drop_best, 29 cells)", "s3/minrun.py [--prune]",
        TREE + "; redundant_steps 91, breached_cells 7 in both arms; the closed-loop arm quoted in the null note (loop.py, dhwsum.py) was not run"),
 "71": (13.5, 13.5, "exact", "13.5000 -> 0.0000 (bill lost 1.6200 -> 0)", "holds", "flat arm energy lost 0.000000 kWh, MPC bill diff 0.000000 SEK", "8.2500 mean over 6 cells with the largest dropped (7 cells)", "s3-twin/finding_neg_refill_price.py [--perturb-clamp-zero]",
        TREE + f"; thread_factor over 1.05 taken again: {t71['thread_factor']}, same numbers (vs_09h_energy_lost_kwh={t71['vs_09h_energy_lost_kwh']}); mpc_max_bill_lost_sek=0.0000"),
 "72": (3.437679, 3.437679, "exact", "3.437679 -> 0.000000", "holds", "plain_null_gap_sek=0.000000; flat arm gap 0.927120 as the finding states", "1.402575 mean with the largest gap dropped (8 cases)", "s3-twin/finding_deferred_survival.py [--perturb-apply-survival]", TREE),
 "73": (0.28655, 0.28655, "exact", f"0.286550 -> 0.015000; sn_wm regret 0.266256 -> {p73['sn_wm_regret_sek']}, sn_wm obj gap {m73['sn_wm_both_obj_gap']} -> {p73['sn_wm_both_obj_gap']}", "holds", f"null_flat_regret_sek={m73['null_flat_regret_sek']} (48 h: {p73['null_flat_regret_sek']})",
        "0.013236 mean regret over 39 cells with summer_typical/winter_cold dropped (40-cell grid mean 0.0201)", "s3-twin/finding_closed_loop_regret.py [--perturb-horizon-48h]; tools/audit/regret_oracle.py grid --repo . --plane price-weather",
        TREE + f"; st_wc both_obj_gap {m73['st_wc_both_obj_gap']}"),
}
out = []
for k, (e, g, tol, pv, n, nv, loo, cmd, note) in R.items():
    i = "D0-s3-" + k; r = got[i]
    out.append({"id": i, "reproduced": "yes", "expected": e, "got": g, "tolerance": tol, "perturbation": "moved", "perturbed": pv, "null": n, "null_value": nv,
                "leave_one_out": loo, "load1": r["load1"], "thread_factor": r["thread_factor"], "how": "batch", "command": D + cmd, "note": note})
json.dump({"unit": "rerun-D0-3", "rows": out}, open(d + "/REPORT.json", "w"), indent=1)
for r in out: print(r["id"], r["got"], r["perturbed"], r["load1"], r["thread_factor"])
