import json, os, re
H = os.path.expanduser("~")
D = H + "/rerun-D5-6"
REPO = os.path.expanduser("~") + "/clone"  # a clone holding the baseline commit
fs = json.load(open(H + "/FINDINGS.json"))
TXT = open(H + "/work/ct.log").read()
MECH = {"39": ("bare_carry_units", "bare"), "40": ("restated_units", "restated"),
        "41": ("dead_string_paths", "strings"), "42": ("false_reason_strings", "reasons")}
for f in fs:
    n = f["id"].rsplit("-", 1)[1]
    h = f["evidence"]["harness_path"]
    py = "PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 $HOME/rerun-D5-6/w.py"
    if n in MECH:
        name, fix = MECH[n]
        tail = f"{h} --repo {REPO} --ref {f['evidence']['baseline_sha']}"
        pert = f"{tail} --fix {fix}"
    else:
        cmd = f["perturbation"]["change"]
        files = [x for x in re.findall(r"tools/[\w/.]+\.(?:py|sh|mjs)", json.dumps(f)) if f"false_units[{x}]=" in TXT]
        assert len(set(files)) == 1, (n, files, cmd)
        name, tail = f"false_units[{files[0]}]", h
        pert = f"{h} --fix {files[0]}"
    f["judge_batch"] = {"run": f"{py} main '{name}' {tail}", "perturb": f"{py} perturb '{name}' {pert}", "metric": "v", "tolerance": "exact"}
json.dump(fs, open(D + "/INPUT.json", "w"), indent=1)
for i in range(4):
    json.dump(fs[i * 11:(i + 1) * 11], open(f"{D}/s{i+1}.json", "w"))
print(len(fs), [len(fs[i*11:(i+1)*11]) for i in range(4)])
