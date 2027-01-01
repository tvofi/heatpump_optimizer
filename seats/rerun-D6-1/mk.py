import json, os
H = os.path.expanduser("~")
D = H + "/rerun-D6-1"
fs = json.load(open(H + "/FINDINGS.json"))
W = "$HOME/venv-ci/bin/python3 $HOME/rerun-D6-1/w.py"
PY = "$HOME/venv-ci/bin/python3"
for f in fs:
    i = f["id"]
    h = f["evidence"]["harness_path"]
    env = "PYTHONPATH=tests/hastub"
    def c(name, prog, env=env):
        return f"{env} {W} {name} {prog}"
    s1 = {"D6-s1-01": ("README_md_contradicted", "cycle_above"), "D6-s1-02": ("docs_configuration_md_contradicted", "fee_bound"),
          "D6-s1-04": ("ROADMAP_md_contradicted", "group_cap"), "D6-s1-05": ("topology_py_contradicted", "zones_only")}
    P2 = "PYTHONPATH=tests/hastub:tools/audit:$HOME/work/pylib"
    pr = {"D6-s2-01": ("disinfection_retries", "disinfection_writes_in_10_updates", "disinfection_writes_perturbed_cap_100"),
          "D6-s2-03": ("stale_setup_screens", "setup_screens_with_a_sentence_gone", "setup_screens_with_a_sentence_gone_perturbed_current_wording"),
          "D6-s2-04": ("headroom", "headroom_without_house_meter", "headroom_with_house_meter_9kW"),
          "D6-s2-05": ("notification_texts", "receipt_names_a_saving_it_did_not_state", "receipt_names_a_saving_control"),
          "D6-s2-08": ("service_wood_price", "prices_outside_the_selector_the_action_accepts", "prices_accepted_perturbed_schema_1_to_10000"),
          "D6-s2-09": ("soft_floors", "tank_min_inside_frame_1kW_pump", "tank_min_inside_frame_perturbed_9kW_pump")}
    if i in s1:
        n, flag = s1[i]
        run, pert = c(n, f"{PY} {h}"), c(n, f"{PY} {h} --perturb {flag}")
    elif i == "D6-s1-03":
        n = "release_bullets_contradicted"
        e = "REPO=$HOME/work/full"
        run, pert = c(n, f"{PY} {h}", e), c(n, f"{PY} {h} --perturb", e)
    elif i in pr:
        arg, n, pn = pr[i]
        run, pert = c(n, f"{PY} {h} {arg}", P2), c(pn, f"{PY} {h} {arg}", P2)
    elif i == "D6-s2-02":
        n = "black_single-buffer"
        run, pert = f"{W} {n} node {h}", f"{W} {n} node {h} --fix"
    elif i in ("D6-s2-06", "D6-s2-07"):
        n = "manual_reload" if i.endswith("06") else "wood_followups"
        run, pert = c(n, f"{PY} {h}", P2), c(n, f"{PY} {h} --fix", P2)
    elif i == "D6-s2-10":
        n = "solar_painted_after_price"
        run = c(n, f"{PY} {h} solar_paint_order", P2)
        pert = c(n, f"{PY} {h} solar_paint_order", "HPO_ANATOMY_SVG=$HOME/rerun-D6-1/chart-anatomy.reversed.svg " + P2)
    else:
        raise SystemExit(i)
    f["judge_batch"] = {"run": run, "perturb": pert, "metric": "v", "tolerance": f["evidence"]["tolerance"]}
json.dump(fs, open(D + "/INPUT.json", "w"), indent=1)
json.dump(fs[:8], open(D + "/s1.json", "w"))
json.dump(fs[8:], open(D + "/s2.json", "w"))
print([f["id"] for f in fs])
