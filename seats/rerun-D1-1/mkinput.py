import json, os
H = os.environ["HOME"]
f = json.load(open(H + "/FINDINGS.json"))
metric = {"D1-s1-01": "stale_step", "D1-s1-02": "on_solves_in_setup", "D1-s1-03": "reload_lost",
          "D1-s1-71": "clobbered_mutations", "D1-s1-72": "race_failures", "D1-s1-73": "unguarded_seams",
          "D1-s1-74": "missed_executor_sites", "D1-s1-75": "failed_setup_coord_alive",
          "D1-s1-76": "early_cutoff_released_wiring_leaked", "D1-s1-77": "fault_log_due_after_release_spawns",
          "D1-s1-78": "legionella_post_unload_action", "D1-s1-79": "unreaped_after_shutdown"}
for e in f:
    run = e["evidence"]["command"]
    if "/D1/s1-twin/" in run:
        pert = run.replace("PYTHONPATH=tests/hastub ", "PYTHONPATH=tests/hastub HPO_PERTURB=1 ")
    else:
        pert = run + " --perturb"
    e["judge_batch"] = {"run": run, "perturb": pert, "metric": metric[e["id"]], "tolerance": e["evidence"]["tolerance"]}
json.dump(f, open(H + "/rerun-D1-1/INPUT.json", "w"), indent=1)
