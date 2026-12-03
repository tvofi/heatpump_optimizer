import subprocess, sys, os
W = os.path.expanduser("~/wt-mut")
OPT = "custom_components/heatpump_optimizer/optimizer.py"
TAR = "custom_components/heatpump_optimizer/tariff.py"
muts = {
 "M1_batch_operand_revert": (OPT, "capacity_batch(grid_power, descent), start_cost", "capacity_batch(grid_power), start_cost"),
 "M2_scalar_operand_revert": (OPT, "capacity(combined, descent), start_cost", "capacity(combined), start_cost"),
 "M3_peak_excess_hard": (TAR, "    excess = threshold_excess(windows, bill.threshold_kw, hinge_kw)\n    if not np.any(excess > 0):\n        return None", "    excess = threshold_excess(windows, bill.threshold_kw, None)\n    if not np.any(excess > 0):\n        return None"),
 "M4_batch_hard": (TAR, "    excess = threshold_excess(windows, bill.threshold_kw, hinge_kw)\n    out = np.zeros(n_rows)", "    excess = threshold_excess(windows, bill.threshold_kw, None)\n    out = np.zeros(n_rows)"),
 "M6_forced_true_scalar": (OPT, "return peak_cost_smooth(total_power, baseline, bill, DESCENT_HINGE_KW if descent else None)", "return peak_cost_smooth(total_power, baseline, bill, DESCENT_HINGE_KW)"),
 "M7_forced_true_both": None,
}
sel = sys.argv[1:]
for name in sel:
    subprocess.run(["git", "-C", W, "checkout", "-q", "--", "."], check=True)
    if name == "M7_forced_true_both":
        edits = [muts["M6_forced_true_scalar"], (OPT, "return peak_cost_batch(matrix, baseline, bill, DESCENT_HINGE_KW if descent else None)", "return peak_cost_batch(matrix, baseline, bill, DESCENT_HINGE_KW)")]
    else:
        edits = [muts[name]]
    for f, old, new in edits:
        p = os.path.join(W, f); s = open(p).read()
        assert s.count(old) == 1, (name, old)
        open(p, "w").write(s.replace(old, new))
    r = subprocess.run(["python3", "tests/features_plan.py"], cwd=W, env={**os.environ, "PYTHONPATH": "tests/hastub:custom_components:tests"}, capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if "FAIL" in l or "PASSED" in l or "FEATURE CHECKS" in l]
    print(f"MUTANT {name}: features_plan rc={r.returncode}")
    for l in lines[-6:]: print("   ", l[:220])
    sys.stdout.flush()
subprocess.run(["git", "-C", W, "checkout", "-q", "--", "."], check=True)
print("restored")
