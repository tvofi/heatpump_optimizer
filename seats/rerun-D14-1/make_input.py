import json, os
src = json.load(open(os.path.expanduser("~/FINDINGS.json")))
src = src if isinstance(src, list) else src["findings"]
# id -> (metric, perturb flag, null flag)
T = {"01": ("copy_minority", "--null", "--null"), "02": ("dup", "--perturb", None), "03": ("reddened", "--perturb", None),
     "04": ("posts_same_head", "--perturb", None), "71": ("total_outliers", "--perturb", "--null"),
     "72": ("loop_thread_simulate_step_calls", "--perturb", "--null"), "73": ("lost_kw", "--perturb", "--null"),
     "74": ("orphaned_handoff_stranded", "--perturb", "--null"), "75": ("day_counter_inflations", "--perturb", "--null")}
for f in src:
    m, p, n = T[f["id"][-2:]]
    cmd = f["evidence"]["command"]
    f["judge_batch"] = {"run": cmd, "perturb": f"{cmd} {p}", "metric": m, "tolerance": f["evidence"]["tolerance"]}
    if n:
        f["judge_batch"]["null"] = f"{cmd} {n}"
json.dump(src, open("INPUT.json", "w"), indent=1, ensure_ascii=False)
print(len(src))
