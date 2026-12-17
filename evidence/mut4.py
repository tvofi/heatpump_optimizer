"""Reviewer's targeted mutants for #4295 round 4 at the head; run from a worktree at the head."""
import os, subprocess, sys, time
W = sys.argv[1]; CC = "custom_components/heatpump_optimizer/"
SURF = "env PYTHONPATH=tests/hastub python3 tests/features_surface.py"
PRED = 'not pending or "when" not in pending or opening is None or opening_at is None or not pairs_interval(_utc_age_seconds(now, pending["when"]) / 3600.0) or (dt_h := utc_elapsed_seconds(now, opening_at) / 3600.0) <= 0.0'
M = [
 ("R1 fix reverted: learners' window bound", "coordinator.py", PRED,
  'not pending or opening is None or opening_at is None or not 0.0 < (dt_h := utc_elapsed_seconds(now, opening_at) / 3600.0) <= HOUSE_LOSS_MAX_SAMPLE_HOURS'),
 ("R2 pairing guard off", "coordinator.py", ' or not pairs_interval(_utc_age_seconds(now, pending["when"]) / 3600.0)', ""),
 ("R3 pairing on the opening's age, not the pending's", "coordinator.py", 'pairs_interval(_utc_age_seconds(now, pending["when"]) / 3600.0) or (dt_h', 'pairs_interval(_utc_age_seconds(now, opening_at) / 3600.0) or (dt_h'),
 ("R4 zero-length span allowed", "coordinator.py", "/ 3600.0) <= 0.0:", "/ 3600.0) < 0.0:"),
 ("K5 span at space+DHW", "coordinator.py", "_planned_split(pending)[0])", "sum(_planned_split(pending)))"),
 ("K3 take_settled does not clear", "hybrid_source.py", "    observe(coord, settled=None)\n", "    pass\n"),
 ("R5 settled reuse and->or", "coordinator.py", "settled = replayed if interval is not None and settled_step == step", "settled = replayed if interval is not None or settled_step == step"),
 ("R6 span dropped from settled replay", "coordinator.py", "(interval or _settlement_span(coord._pending_prediction, opening, opening_at))", "interval"),
]
sel = sys.argv[2:]
for name, f, old, new in M:
    if sel and not any(s in name for s in sel): continue
    p = os.path.join(W, CC, f); src = open(p).read()
    if src.count(old) != 1: print(f"MUTANT {name}: NOT APPLIED (count {src.count(old)})", flush=True); continue
    open(p, "w").write(src.replace(old, new)); t = time.time()
    try:
        r = subprocess.run(SURF, shell=True, cwd=W, capture_output=True, text=True, timeout=900); rc = r.returncode; out = r.stdout + r.stderr
    except subprocess.TimeoutExpired: rc, out = "TIMEOUT", ""
    open(p, "w").write(src)
    fails = [l.strip()[:220] for l in out.splitlines() if "FAIL" in l or "Error" in l][:3]
    print(f"MUTANT {name}: {'KILLED' if rc != 0 else 'SURVIVED'} rc={rc} {time.time()-t:.0f}s :: " + " | ".join(fails), flush=True)
print("status:", subprocess.run(["git", "-C", W, "status", "--porcelain"], capture_output=True, text=True).stdout or "clean")
