"""Harness: fold_ledger.fold on planted roots; one arm per refusal the self-test does not drive.
RESULT <arm> refused=<0|1>. Key: whether fold raises SystemExit('REFUSE: ...') before writing."""
import sys, os, json, tempfile, io, contextlib
sys.path.insert(0, "tools/audit"); import fold_ledger as F
base = F._settle({"P1": F._entry([]), "P2": F._entry([]), "_rca": {}})
arms = {
 "round-mismatch (JUDGE round 3 folded as 2)": ({"round": 3, "verdicts": [{"id": "D1-01", "verdict": "verified", "class": "P1"}]}, None),
 "new class with no class_mechanism": ({"round": 2, "verdicts": [{"id": "D1-01", "verdict": "verified", "class": "P7", "nearest": "P2", "differs": "d"}]}, None),
 "sweep of a class not in the ledger (all seams false)": ({"round": 2, "verdicts": []}, {"class": "P9", "instance_list": [{"file": "a.py", "symbol": "f", "beyond_finding": False}]}),
}
for name, (judge, sweep) in arms.items():
    with tempfile.TemporaryDirectory() as t:
        F._plant(t, json.loads(json.dumps(base)), judge, sweep)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                F.fold(t, 2)
            refused, why = 0, "written: " + ",".join(k for k in json.load(open(os.path.join(t, F.LEDGER))) if not k.startswith("_"))
        except SystemExit as e:
            refused, why = int(str(e).startswith("REFUSE")), str(e)[:90]
        except Exception as e:
            refused, why = 0, f"crash {type(e).__name__}: {e}"
    print(f"RESULT {name}: refused={refused} ({why})")
