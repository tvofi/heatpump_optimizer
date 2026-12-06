import json, sys, pathlib
S = pathlib.Path(__file__).parent
MAIN = "main c6e70c0b9ca71d907797db0bc0810bc0f5a48e22"
BASE = "baseline 92d38ecb640bd462f2e19c0814d0f0b7df1ee692"
GATE = ("cd $HOME/rv-main && python3 tools/audit/seat/mutant_run.py --in-place --spec $HOME/rv-D3/seat/v2/spec.json "
        "--cmd 'bash $HOME/rv-D3/seat/v2/v2cmd.sh' --timeout 9000  (stage 1: guard_pins, features_model/actuation/surface/inputs, "
        "config_flow_steps, validate, doc_claims, block_duty, edge, stop at first red; stage 2: GATE_SCOPE=full GOLDEN_MODE=drift "
        "GOLDEN_REF=8a9c9a5e54b9a42fcc70d0baab4f765bfbeaee3a (main^1; GOLDEN_REF=main trips env_drift's and stress.py's self-comparison refusal) "
        "tests/run.sh, which runs env_drift.py --all and every script incl. stress.py). NULL: SURVIVED NULL (full gate rc=0, 3078 s, load1 1.14)")
def row(d):
    fid = d["id"]
    probe = d["probe"]
    cmd = f"PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D3/s1/{probe}"
    r = {"id": fid, "status_at_main": d["status"],
     "V1_reproduce": {"command": cmd + d.get("v1_cmd_note", ""), "tree": MAIN, "got": d["v1_main"], "load1": d.get("v1_load", 1.9),
        "thread_factor": 1.0, "outcome": d["v1_outcome"],
        "perturbation": {"change": d["pert"], "got": d["pert_got"], "moved_as_stated": d.get("moved", True)},
        "baseline_rerun": {"command": cmd + " (harness copied into $HOME/rv-base at its harness_path)", "tree": BASE, "got": d["v1_base"],
           "load1": 0.49, "thread_factor": 1.0, "outcome": d.get("base_outcome", "reproduced exactly"),
           "perturbation": {"change": d["pert"], "got": d["pert_got_base"], "moved_as_stated": True}}},
     "V2_independent": {"command": GATE + "; own probe: cd <clean main worktree> && PYTHONPATH=tests/hastub python3 $HOME/rv-D3/seat/rv_v2.py " + fid,
        "metric": "(decisive) mutant_run.py verdict for THIS finding's exact old->new line at main through the full CI gate; (beside it) cases of own inputs whose public output moves under the whole-module mutant, null case must be 0",
        "got": d["v2_got"], "load1": d["v2_load"], "difference": d["v2_diff"], "comparable": True},
     "V3_reach_class": {"attacks": d["attacks"], "null_control": d["null"], "test_gap_mutation": d["tgm"],
        "severity": d["sev"], "seam_rule": d["seam"], "class": d["cls"]},
     "vote": d["vote"], "vote_severity": d["vsev"], "metric_definition": d["mdef"]}
    (S / "rows" / f"{fid}.json").write_text(json.dumps(r, indent=1) + "\n")
if __name__ == "__main__":
    row(json.load(open(sys.argv[1])))
