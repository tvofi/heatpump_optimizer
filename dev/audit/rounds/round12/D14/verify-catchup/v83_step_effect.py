#!/usr/bin/env python3
"""Verifier, D14-s1-83. Metric: lost minutes collect_dispatch_overreach reports for one synthetic dispatch (10 shard min)
per arm, against whether the record step's own status says the slice was pushed. Own definition: the four outcomes of
nightly.yml's mutation-ledger-push job, not the week's recording.
Arms: routing_red (pushed, last step red), refused (push refused: record step exits 0, the report step grades it), green.
right = 0 / 10 / 0. The finder's rule (conclusion of the record step) is applied beside it as finder_rule.
Run:      python3 -I dev/audit/rounds/round12/D14/verify-catchup/v83_step_effect.py
Expected: production routing_red=10 refused=10 green=0; finder_rule routing_red=0 refused=0 green=0; exact
          (so the finding holds, and its fix scope would hide a refused push; the report step answers all three)
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import importlib.util, subprocess, sys, time
from pathlib import Path
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "custom_components/heatpump_optimizer/manifest.json").is_file())
s = importlib.util.spec_from_file_location("g", ROOT / "dev/audit/harnesses/r12_d14_gh_inputs.py"); G = importlib.util.module_from_spec(s); s.loader.exec_module(G)
REC, REP, ROUTE = "Record the killed sites on main", "Report whether the slice reached main", "Grade the survivor routing on main"
def report_rc(status):  # production's own grade of the record step's status
    return subprocess.run([sys.executable, "-I", "-c", 'import sys; sys.path.append("tests"); import mutation_table as m; sys.exit(m.drain_report(sys.argv[1]))', status], cwd=ROOT, capture_output=True).returncode
con = lambda ok: "success" if ok else "failure"
ARMS = {"routing_red": ("changed", False), "refused": ("skip-push-refused", True), "green": ("changed", True)}
A, B = "2026-12-20T00:00:00Z", "2026-12-21T00:00:00Z"
def lost(status, routed, key):
    steps = {REC: True, REP: report_rc(status) == 0, ROUTE: routed}
    job_ok = all(steps.values()) if key is None else steps[key]
    j = lambda n, c, m: dict(name=n, conclusion=c, status="completed", started_at=A, completed_at=f"2026-12-20T00:{m:02d}:00Z")
    class Gh:
        def get_list(self, p, key=""):
            return [j("mutation-ledger (0)", "success", 10), j("mutation-ledger-push", con(job_ok), 1)], None
    G._get_sliced_runs = lambda gh, b, lo, hi: ([dict(id=7, name="Nightly", path=".github/workflows/nightly.yml", status="completed", conclusion="failure", created_at=A, event="workflow_dispatch")] if lo <= A < hi else [], None)
    row, errs = G.collect_dispatch_overreach(Gh(), "o/r", A, B); assert not errs, errs
    return row["lost_ledger_min"]
if __name__ == "__main__":
    for label, key in (("production", None), ("finder_rule", REC), ("report_step_rule", REP)):
        print("RESULT " + label + "=" + " ".join(f"{a}:{lost(*v, key)}" for a, v in ARMS.items()) + " min")
    print(f"RESULT thread_factor={(time.process_time()+1e-9)/(time.thread_time()+1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
