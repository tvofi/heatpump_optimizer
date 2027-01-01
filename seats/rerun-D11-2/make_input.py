import json, os
home = os.path.expanduser("~")
src = json.load(open(home + "/FINDINGS.json"))
src = src if isinstance(src, list) else src["findings"]
def ren(cmd, old, new):
    return f"{cmd} | sed -n 's/^RESULT {old}=/RESULT {new}=/p'"
# id -> (metric, perturbed result name or None, null result name or None)
T = {"s4-01": ("silent_unprotected", "perturbed", "null"), "s4-02": ("arms_as_expected", "arms_as_expected_by_id", None),
     "s4-03": ("moved_behind", "moved_perturbed", "moved_null"), "s4-04": ("no_control", "no_control_perturbed", "wiring_exit_planted_unwired"),
     "s4-05": ("survived", "survived_with_assertion", "null_survived"), "s4-06": ("uncounted_kinds", None, "null_failures"),
     "s5-01": ("exit_survivors", None, None), "s5-02": ("read_survivors", None, None), "s5-03": ("uncontrolled", None, None),
     "s5-04": ("verify_rc_when_features_timeout", "verify_rc_when_features_clean", None),
     "s5-05": ("row_failed_reads_graded_as_facts", None, None),
     "s5-06": ("unread_escalations_unwritable_state", "unread_escalations_writable_state", None),
     "s5-07": ("self_test_rc_guard_deleted", "self_test_rc_guard_deleted_arm_fixed", "starts_under_live_pid_unedited")}
for f in src:
    k = f["id"][4:]
    m, p, n = T[k]
    for d in (f["evidence"], f.get("null_control") or {}):
        if "command" in d:
            d["command"] = d["command"].replace(home, "$HOME")
    cmd = f["evidence"]["command"]
    jb = {"run": cmd, "metric": m, "tolerance": str(f["evidence"]["tolerance"]) if str(f["evidence"]["tolerance"]) != "0" else "exact"}
    if p:
        jb["perturb"] = ren(cmd, p, m)
    if k in ("s5-01", "s5-02"):
        jb["perturb"] = 'bash "$HOME/rerun-D11-2/pert.sh"'
    if k == "s5-03":
        jb["perturb"] = cmd + " --plant --repair"
    if n:
        jb["null"] = ren(cmd, n, m)
    f["judge_batch"] = jb
text = json.dumps(src, indent=1, ensure_ascii=False).replace(home + "/", "$HOME/")
open("INPUT.json", "w").write(text)
print(len(src))
