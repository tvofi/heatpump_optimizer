import json, os
src = json.load(open(os.path.expanduser("~/FINDINGS.json")))
src = src if isinstance(src, list) else src["findings"]
D = "dev/audit/rounds/round13/D6/s5"
P = f"PYTHONPATH=tests/hastub python3 {D}/"
metrics = {"D6-s5-01": "flow_units_denied", "D6-s5-02": "budget_overstatement[4]",
           "D6-s5-03": "fuse_guards_armed_by_default", "D6-s5-04": "wrong_answers"}
nulls = {"D6-s5-01": ("null_control_celsius_logs", "message_probes.py", "flow_units_denied"),
         "D6-s5-03": ("null_control_16A", "fuse_default.py", "fuse_guards_armed_by_default")}
for f in src:
    cmd = f["evidence"]["command"]
    i = f["id"]
    if i in metrics:
        jb = {"run": cmd, "perturb": cmd + " --perturb", "metric": metrics[i], "tolerance": "exact"}
        if i in nulls:
            name, h, m = nulls[i]
            jb["null"] = f"{P}{h} | sed -n 's/^RESULT {name}=/RESULT {m}=/p'"
    else:
        assert cmd.startswith(P + "run_checks.py --file "), (i, cmd)
        jb = {"run": cmd, "perturb": cmd + " --perturb", "metric": "contradicted_in_file", "tolerance": "exact"}
    f["judge_batch"] = jb
json.dump(src, open("INPUT.json", "w"), indent=1, ensure_ascii=False)
print(len(src))
