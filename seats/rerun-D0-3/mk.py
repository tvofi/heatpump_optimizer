import json, os
h = os.path.expanduser("~")
F = json.load(open(h + "/FINDINGS.json"))
D = "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/"
def tee(tag, cmd):
    return f'{cmd} | tee "$HOME/work/{tag}.out"'
S = {"D0-s3-01": ("s3/minrun.py", "--prune", "surplus_sek", "+-3 %"),
     "D0-s3-71": ("s3-twin/finding_neg_refill_price.py", "--perturb-clamp-zero", "vs_09h_energy_lost_kwh", "exact"),
     "D0-s3-72": ("s3-twin/finding_deferred_survival.py", "--perturb-apply-survival", "max_gap_sek", "exact"),
     "D0-s3-73": ("s3-twin/finding_closed_loop_regret.py", "--perturb-horizon-48h", "st_wc_regret_sek", "exact")}
for f in F:
    s, flag, m, tol = S[f["id"]]
    f["judge_batch"] = {"metric": m, "tolerance": tol,
        "run": tee(f["id"] + "-run", D + s), "perturb": tee(f["id"] + "-perturb", D + s + " " + flag)}
json.dump(F, open(h + "/rerun-D0-3/INPUT.json", "w"), indent=1)
