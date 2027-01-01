import json, os
H = os.environ["HOME"]
F = json.load(open(H + "/FINDINGS.json"))
M = {"01": ("violations", "violations_absent", "violations_planted", None),
     "02": ("false_stale", "ins_asis_false_stale", "ins_frozen_false_stale", None),
     "03": ("cost_error", "asis_cost_error", "delivered_cost_error", None),
     "04": ("no_default", "fahrenheit_no_default", "fahrenheit_normalised_no_default", None),
     "05": ("rc", "planted_rc", "tightened_rc", None),
     "06": ("calls", "9b111749ab_calls", "7aaeca63f4_calls", None),
     "71": ("receipt_ledger_gap_sek", "receipt_ledger_gap_sek", "perturbed_receipt_ledger_gap_sek", None),
     "72": ("outdoor_hours_n1", "outdoor_hours_n1", "perturbed_outdoor_hours_n1", None),
     "73": ("phantom_peak_cost_eur", "phantom_peak_cost_eur", "perturbed_phantom_peak_cost_eur", None),
     "74": ("dt_hours_underestimate_sek", "dt_hours_underestimate_sek", "perturbed_dt_hours_underestimate_sek", None),
     "75": ("understate_factor_duty25", "understate_factor_duty25", "perturbed_understate_factor_duty25", "null_100pct_duty_factor"),
     "76": ("missed_agreement_offenders", "missed_agreement_offenders", "perturbed_missed_agreement_offenders", "null_plan_draws_false_flagged"),
     "77": ("missed_monetary_offenders", "missed_monetary_offenders", "perturbed_missed_monetary_offenders", "control_eur_flagged"),
     "78": ("dropped_task_count", "dropped_task_count", "perturbed_dropped_task_count", None)}
for f in F:
    n = f["id"].split("-")[-1]
    metric, run, per, null = M[n]
    def cmd(arm, src):
        c = f["evidence"]["command"].replace("'", "'\\''")
        return f"python3 $HOME/rerun-D14-2/sel.py raw-{f['id']}-{arm} {metric} {src} '{c}'"
    jb = {"run": cmd("run", run), "perturb": cmd("perturb", per), "metric": metric,
          "tolerance": f["evidence"]["tolerance"]}
    if null:
        jb["null"] = cmd("null", null)
    f["judge_batch"] = jb
d = H + "/rerun-D14-2/"
first = [f for f in F if f["id"].split("-")[-1] not in ("06", "76", "77", "78")]
json.dump(F, open(d + "INPUT.json", "w"), indent=1)
json.dump(first, open(H + "/work/shard1.json", "w"))
json.dump([f for f in F if f not in first], open(H + "/work/shard2.json", "w"))
for f in F:
    for k in f:
        if "null" in k:
            print(f["id"], k, json.dumps(f[k]))
print(len(first), len(F) - len(first))
