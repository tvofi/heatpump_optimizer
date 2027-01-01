import json, os
H = os.environ["HOME"]; O = H + "/rerun-D10-1"
rows = json.load(open(H + "/work/rows1.json")) + json.load(open(H + "/work/rows2.json"))
json.dump(rows, open(O + "/rows.json", "w"), indent=1)
open(O + "/rows.md", "w").write(open(H + "/work/rows1.md").read() + "\n" + open(H + "/work/rows2.md").read())
inp = {f["id"].split("-")[-1]: f for f in json.load(open(O + "/INPUT.json"))}
loo = {"01": "47 (one of 48 cycles dropped; arithmetic on a per-cycle count; space pump alone gives the same 48)",
       "02": "1 (one of the 2 missed reply shapes dropped; arithmetic)",
       "71": "1 (one of the 2 screens dropped; arithmetic)", "72": "single presence flag, no aggregate",
       "73": "single flag, no aggregate", "74": "single flag, no aggregate",
       "75": "2 (one of the 3 shape violations dropped; arithmetic)", "76": "1 (one of the 2 requirements dropped; arithmetic)",
       "77": "1 (one of the 2 entities dropped; arithmetic)", "78": "single flag, no aggregate"}
note = {
 "01": "Null 0 (healthy pump). Space pump: 48, perturbed 1, healthy 0. Reproduction-step runs by hand: outage.py return_warnings_Cooling=48 (writes 48), return_warnings_Heating=0; retry_log.py ignored_warnings=48, 4 distinct texts, taken_warnings=0. Harness header states no RESULT-form expected; expected taken from the finding.",
 "02": "Null: 503 gives control_503_auth=0. refused_shapes=4, flow_disagrees=1. Expected taken from the finding.",
 "71": "coordinator_update_interval_follows_option=1. Expected taken from the finding.",
 "72": "Expected taken from the finding.",
 "73": "Expected taken from the finding.",
 "74": "reauth_context_fallback_wrong_entry=1 on the same run (unchanged by this perturbation). Expected taken from the finding.",
 "75": "Expected taken from the finding.",
 "76": "Expected taken from the finding. Perturbation substitutes pins inside the harness, manifest unedited.",
 "77": "entities_instantiated=87. Expected taken from the finding.",
 "78": "Typing env built here: tests/requirements-typing.txt installed with --no-deps (pip resolution failed with deps), plus homeassistant-stubs 2026.9.3. Second perturbation reject-shadow-stubs: check_pins_ok 1 to 0, accepts_shadowed_env 1 to 0. The measured tree holds 5 AppleDouble files (._*); one, custom_components/heatpump_optimizer/._comfort_band.py, makes typing_ruler.py --mypy die with UnicodeDecodeError (rc=1). A first drop-shadow --run-mypy in that tree therefore read 0 errors with mypy_rc=1, which is a crash, not a result. Taken again from a copy without ._* files: shadowed 29 errors rc=1; drop-shadow 0 errors rc=0; ruler in a stub-free venv 10 of 10 passed rc=0; stubs installed 29 errors, 4 of 13 checks failed rc=1. The metric itself (check_pins) does not depend on that copy."}
out = []
for r in rows:
    k = r["id"].split("-")[-1]; f = inp[k]; j = f["judge_batch"]
    exp = f["evidence"]["value"]; got = float(r["got"])
    out.append({"id": r["id"], "reproduced": "yes" if got == exp else "no", "expected": exp, "got": got, "tolerance": "exact",
        "perturbation": r["perturbation"], "perturbed": float(r["perturbed"]),
        "null": ("holds" if float(r["null_value"]) == f["null_control"]["value"] else "fails") if k in ("01", "02") else "not stated",
        "null_value": float(r["null_value"]) if k in ("01", "02") else "finding states no null control",
        "leave_one_out": loo[k], "load1": float(r["load1"]), "thread_factor": float(r["thread_factor"]), "how": "batch",
        "command": j["run"] + " ;; perturb: " + j["perturb"] + ((" ;; null: " + j["null"]) if "null" in j else ""),
        "note": note[k] + " judge_batch flagged 'tree unchecked' (tree is not a git worktree)."})
json.dump({"unit": "rerun-D10-1", "rows": out}, open(O + "/REPORT.json", "w"), indent=1)
for r in out: print(r["id"], r["reproduced"], r["got"], r["perturbation"], r["perturbed"], r["null"])
