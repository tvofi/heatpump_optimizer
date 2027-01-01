import json, os
H = os.environ["HOME"]
f = json.load(open(H + "/FINDINGS.json"))
a = {"D17-s3-01": "f1_heat_while_forced_off_first_4h", "D17-s3-02": "f2_release_below_economy_floor",
     "D17-s3-03": "f3_booked_energy", "D17-s3-04": "f4_modes_away_reads_on_without_effect",
     "D17-s3-05": "f5_receipts_fired_not_delivered", "D17-s3-06": "f6_repeat_notifications_one_override",
     "D17-s3-07": "f7_planned_day_room_shift"}
b = {"D17-s3-71": "f71_dhw_floor_base", "D17-s3-72": "f72_mixed_zones_base", "D17-s3-73": "f73_yaml_bounds_base",
     "D17-s3-74": "f74_manual_rearm_base", "D17-s3-75": "f75_bp_same_expiry_base", "D17-s3-76": "f76_simulate_prevalidate_base"}
for e in f:
    i = e["id"]
    run = e["evidence"]["command"]
    j = {"run": run, "metric": a.get(i) or b[i], "tolerance": e["evidence"]["tolerance"]}
    if i in a:
        j["perturb"] = run + " --perturb"
    if i in ("D17-s3-04", "D17-s3-05"):
        j["null"] = e["null_control"]["command"]
    e["judge_batch"] = j
json.dump(f, open(H + "/rerun-D17-2/INPUT.json", "w"), indent=1)
