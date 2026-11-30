import subprocess, sys, pathlib, json
root = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
C = "custom_components/heatpump_optimizer/"
M = [
 ("NULL", None, None, None),
 ("M1_combi_kept_lt", C+"optimizer.py", "<= short(dhw_power, space_net) + _COMBI_COMMIT_SLACK_K", "< short(dhw_power, space_net) + _COMBI_COMMIT_SLACK_K"),
 ("M2_charge_runs_none", C+"optimizer.py", "    if not _engaged(opt):\n        return None\n    return ChargeRuns", "    return None\n    return ChargeRuns"),
 ("M3_whole_charges_mask", C+"dhw_charges.py", "    if charge_runs is None:\n        return mask\n    on, kept", "    return mask\n    on, kept"),
 ("M4_planner_drops_running", C+"dhw_planner.py", "forced_off, start_below, space_demand, running)", "forced_off, start_below, space_demand)"),
 ("M5_commit_returns_plan", C+"dhw_charges.py", "    charge, floor = planner.charge_runs, runs.floor_kw(planner.model.params.min_electrical_power)\n    ctx, tank", "    return plan\n    charge, floor = planner.charge_runs, runs.floor_kw(planner.model.params.min_electrical_power)\n    ctx, tank"),
 ("M6_may_start_ignored", C+"runs.py", "        if may_start or not free:", "        if True:"),
 ("M7_rounds_commit", C+"optimizer.py", "        plan = build(levels, space_net)", "        plan = build(planner, space_net)"),
 ("M8_kept_always", C+"optimizer.py", "    return committed if kept else dhw_power", "    return committed"),
]
res = []
for name, f, old, new in M:
    p = root / f if f else None
    orig = p.read_text() if p else None
    if p:
        assert orig.count(old) == 1, (name, orig.count(old))
        p.write_text(orig.replace(old, new))
    try:
        r = subprocess.run(["python3", "tests/features_plan.py"], cwd=root, env={**__import__("os").environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True, timeout=900)
        lines = (r.stdout + r.stderr).splitlines()
        fails = [l[:300] for l in lines if l.startswith("FAIL")]
        summ = [l for l in lines if "FEATURE CHECKS" in l] or lines[-3:]
        res.append({"mutant": name, "rc": r.returncode, "summary": summ, "fails": fails[:6]})
    finally:
        if p: p.write_text(orig)
    (out).write_text(json.dumps(res, indent=1))
    print(name, res[-1]["rc"], res[-1]["summary"], flush=True)
