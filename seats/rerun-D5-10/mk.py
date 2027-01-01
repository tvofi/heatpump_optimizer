import json, os
h = os.path.expanduser("~"); F = json.load(open(h + "/FINDINGS.json"))
D = "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/"
ALIAS = {"01": ("dead_check", "dead_checks", "dead_checks_after_dedent"), "02": ("vacuous_pins", "vacuous_pins", "vacuous_after"),
         "04": ("drive", "cases_never_run", "cases_after")}
for f in F:
    i, k = f["id"], f["id"][-2:]
    jb = {"tolerance": f["evidence"]["tolerance"]}
    if k in ALIAS:
        h_, m, p = ALIAS[k]
        w = lambda tag, new, old: f"python3 \"$HOME/rerun-D5-10/w.py\" {i}-{tag} {new} {old} '{D}{h_}.py'"
        jb.update(metric=m, run=w("run", m, "__none__"), perturb=w("perturb", m, p))
    elif k == "03":
        jb.update(metric="unnamed_rosters", run='python3 "$HOME/rerun-D5-10/roster.py" before', perturb='python3 "$HOME/rerun-D5-10/roster.py" after')
    else:
        jb.update(metric="contradicted_units", run=f["evidence"]["command"], perturb=f["evidence"]["command"] + " --perturb")
    f["judge_batch"] = jb
json.dump(F, open(h + "/rerun-D5-10/INPUT.json", "w"), indent=1)
