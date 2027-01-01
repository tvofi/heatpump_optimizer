import json, os, shlex
home = os.path.expanduser("~")
d = json.load(open(f"{home}/FINDINGS.json"))
d = d if isinstance(d, list) else d["findings"]
def pick(metric, src, cmd):
    return f'python3 "$HOME/rerun-D8-1/pick.py" {metric} {src} {shlex.quote(cmd)}'
# id: metric, source of the main value, perturbed source (None: the --perturb arm), null source
M = {
 "D8-s1-01": ("expired_published", None, None, "expired_auto"),
 "D8-s1-02": ("space_heat_while_blocked", None, None, "control_auto+control_heatdhw"),
 "D8-s1-03": ("cold_tank_no_advice", None, None, "control_two_tank+control_half_full_advice"),
 "D8-s1-04": ("invented_cop_unknown", "invented_cop_nothing+invented_cop_never", None, "invented_cop_thermometer+invented_cop_forecast"),
 "D8-s1-71": ("cop_gap_missing", None, "cop_gap_perturbed", "cop_gap_null"),
 "D8-s1-72": ("disagreeing_attrs", None, "disagreeing_attrs_perturbed", "disagreeing_attrs_null"),
 "D8-s1-73": ("gap_sek_at_zero", None, "gap_sek_at_one", "gap_sek_at_two"),
 "D8-s1-74": ("mismatch_dhw_blocked", None, "mismatch_perturbed_both", "mismatch_null_no_horizon"),
 "D8-s1-75": ("cheap_on_flat", None, "cheap_on_flat_patched", "preheat_weather_hl135"),
 "D8-s2-01": ("limit_as_building_part", None, None, "null_limit_worded_as_limit"),
 "D8-s2-71": ("total_splits", None, "perturbed_total_splits", "null_control_default_shown_splits"),
 "D8-s2-72": ("missed_splits", None, "perturbed_missed_splits", "null_control_missed_splits"),
 "D8-s2-73": ("defective_strings", None, "perturbed_defective_strings", "null_control_en+null_control_min_power"),
 "D8-s2-74": ("defective_cells", None, "perturbed_defective_cells", "null_control_siblings+null_control_en"),
}
for f in d:
    metric, main, pert, null = M[f["id"]]
    cmd = f["evidence"]["command"]
    run = pick(metric, main, cmd) if main else cmd
    if pert:
        p = pick(metric, pert, cmd)
    else:
        flag = " --perturb words" if f["id"] == "D8-s2-01" else " --perturb"
        p = pick(metric, main, cmd + flag) if main else cmd + flag
    f["judge_batch"] = {"run": run, "perturb": p, "null": pick(metric, null, cmd), "metric": metric, "tolerance": "exact"}
json.dump(d, open("INPUT.json", "w"), indent=1, ensure_ascii=False)
open("shard1.json", "w").write(json.dumps(d[:9]))
open("shard2.json", "w").write(json.dumps(d[9:]))
