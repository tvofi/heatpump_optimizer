import json, os
H = os.environ["HOME"]
f = json.load(open(H + "/FINDINGS.json"))
spec = {"D1-s2-01": ("empty_first", "--perturb"), "D1-s2-02": ("lost_at_close", "--perturb"),
        "D1-s2-03": ("held_paths", "--clear-target"), "D1-s2-71": ("clobbered_savers", "--perturb wait_before_payload"),
        "D1-s2-72": ("double_load_early_unblock", "--perturb track_all_reads"),
        "D1-s2-73": ("valve_target_after_loss", "--perturb clear_valve_target"),
        "D1-s2-74": ("bwd_future_clamped_zero", "--perturb bwd_age_none"),
        "D1-s2-75": ("uninjected_clock_readers", "--perturb inject_arbiter_clock")}
for e in f:
    run = e["evidence"]["command"]
    m, p = spec[e["id"]]
    tol = e["evidence"]["tolerance"]
    e["judge_batch"] = {"run": run, "perturb": run + " " + p, "metric": m, "tolerance": tol}
json.dump(f, open(H + "/rerun-D1-2/INPUT.json", "w"), indent=1)
