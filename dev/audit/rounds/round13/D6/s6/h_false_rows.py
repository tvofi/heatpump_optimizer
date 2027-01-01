#!/usr/bin/env python3
"""D6-s6 harness: how many mechanisms one documentation file states that the code contradicts.

Metric: count of stated mechanisms whose own harness (next to this file) measures the opposite of the sentence.
  how: stalled disinfection retry, system-identification fit, snapshot bias alarm, fuse advisor cadence, recovery lead cap.
  de:  setup-check title, buffer cooling-rate learning, what-if tile per solve, valve target written, automatic compressor mode.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_false_rows.py how|de [--perturb]
Expected (exact): how false_mechanisms=5 of 5; de false_mechanisms=5 of 5.
Perturbation: --perturb passes each harness its own production perturbation, under which the sentence holds; 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, Linux, CPython 3.14.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
FALSE = {
    "how": [("h_stalled_cycle_due", "stall retry", lambda r: r["due_after_stall_h"] > 30),
            ("h_sysid_fit_route", "sysid fit", lambda r: r["documented_fit_runs"] == 0),
            ("h_snapshot_alarm_primitive", "snapshot alarm", lambda r: r["snapshot_cusum_updates"] == 0),
            ("h_docs_cadences", "fuse cadence", lambda r: r["fuse_questions_per_month"] > 1),
            ("h_docs_cadences", "recovery cap", lambda r: r["recovery_longest_lead_h"] > 24)],
    "de": [("h_building_title_direction", "setup-check title", lambda r: r["german_title_contradicts"] > 0),
           ("h_de_conditions", "buffer rate", lambda r: r["buffer_modes_that_never_learn"] > 0),
           ("h_de_conditions", "tile per solve", lambda r: r["tiles_taken"] < r["tile_turns"]),
           ("h_valve_recommendation", "valve target", lambda r: r["written_minus_recommended"] != 0),
           ("h_modulation_auto", "compressor mode", lambda r: r["auto_disagreements"] > 0)],
}
which = "de" if "de" in sys.argv[1:] else "how"
extra = [a for a in sys.argv[1:] if a == "--perturb"]


def run(name):
    done = subprocess.run([sys.executable, f"{HERE}/{name}.py", *extra], capture_output=True, text=True, timeout=200)
    got = {k: float(v) for k, v in re.findall(r"^RESULT (\w+)=(-?[\d.]+)", done.stdout, re.M)}
    if done.returncode or not got:
        sys.exit(f"{name} failed: {done.stderr[-800:]}")
    return got


names = list(dict.fromkeys(n for n, _, _ in FALSE[which]))
with ThreadPoolExecutor(2) as pool:
    results = dict(zip(names, pool.map(run, names)))
hits = [label for name, label, false in FALSE[which] if false(results[name])]
print("INFO contradicted:", hits)
print(f"RESULT false_mechanisms={len(hits)} count")
print(f"RESULT mechanisms_checked={len(FALSE[which])} count")
print(f"RESULT thread_factor={max(r['thread_factor'] for r in results.values()):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")) + " count")
