import subprocess, sys, os, pathlib
WT = os.path.expanduser("~/wt")
FL = "custom_components/heatpump_optimizer/fabric_learning.py"
PM = "custom_components/heatpump_optimizer/price_model.py"
M = [
 ("M1 buffer min-hours < -> <=", FL, "if dt_h < BUFFER_COOLING_MIN_SAMPLE_HOURS:", "if dt_h <= BUFFER_COOLING_MIN_SAMPLE_HOURS:", "surface"),
 ("M2 buffer returns old rate", FL, "return observed, (1.0 - alpha) * rate + alpha * observed", "return observed, rate", "surface"),
 ("M3 ALPHA_UP 0.03", FL, "BUFFER_COOLING_ALPHA_UP = 0.02", "BUFFER_COOLING_ALPHA_UP = 0.03", "surface"),
 ("M4 gains in-place write", FL, "else list(profile)", "else profile", "surface"),
 ("M5 gains clip dropped", FL, "folded[hour] = float(\n        np.clip(g, 0.0, INTERNAL_GAINS_MAX_FACTOR * max(g0, 0.05))\n    )", "folded[hour] = float(g)", "surface"),
 ("M6 HOUSE_LOSS_ALPHA 0.04", FL, "HOUSE_LOSS_ALPHA = 0.02", "HOUSE_LOSS_ALPHA = 0.04", "surface"),
 ("M7 trust region 1.0", FL, "trust_region=LEARNER_TRUST_REGION,", "trust_region=1.0,", "surface"),
 ("M8 void zeroing off", FL, "    if void:\n        scale_samples = ratio_samples = 0", "    if False:\n        scale_samples = ratio_samples = 0", "surface"),
 ("M9 confidence max dropped", FL, "** max(0, int(samples))", "** int(samples)", "surface"),
 ("M10 anchor two-zone off", FL, "    if params.two_zone_enabled:\n        return float(", "    if False:\n        return float(", "surface"),
 ("M11 anchor rounding 3", FL, "round(house_heat_loss_anchor(params, ratio), 6)", "round(house_heat_loss_anchor(params, ratio), 3)", "surface"),
 ("M12 scale-reset zeroing dropped", FL, "        scale_samples, phi = 0, (0.0, phi[1])", "        phi = (0.0, phi[1])", "surface"),
 ("M13 _newest_days identity", PM, "return set(sorted(days)[-DAYS_SEEN_RETENTION:])", "return set(days)", "plan"),
 ("M14 fold prune dropped", PM, "        if learned:\n            self.days_seen = _newest_days(self.days_seen)", "        if False:\n            self.days_seen = _newest_days(self.days_seen)", "plan"),
 ("M15 restore prune dropped (days)", PM, "self.days_seen = _newest_days(str(d) for d in days)", "self.days_seen = {str(d) for d in days}", "plan"),
 ("M16 retention 89", PM, "DAYS_SEEN_RETENTION = 90", "DAYS_SEEN_RETENTION = 89", "plan"),
 ("NULL comment", FL, "_LOGGER = logging.getLogger(__name__)", "_LOGGER = logging.getLogger(__name__)  # null", "surface"),
]
env = dict(os.environ, PYTHONPATH="tests/hastub")
for name, f, old, new, script in M:
    p = pathlib.Path(WT, f); src = p.read_text()
    assert src.count(old) == 1, (name, src.count(old))
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run([sys.executable, f"tests/features_{script}.py"], cwd=WT, env=env, capture_output=True, text=True, timeout=600)
        out = r.stdout + r.stderr
        fails = [l for l in out.splitlines() if l.startswith("FAIL")]
        last = [l for l in out.splitlines() if l.strip()][-1] if out.strip() else ""
        verdict = "KILLED" if r.returncode != 0 else "SURVIVED"
        print(f"RESULT {verdict} {name} rc={r.returncode} fails={len(fails)} first={fails[0][:140] if fails else last[:140]}")
    finally:
        p.write_text(src)
print("restored:", subprocess.run(["git","status","--porcelain","custom_components"],cwd=WT,capture_output=True,text=True).stdout or "clean")
