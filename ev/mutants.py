"""Second wrong values of the reviewer's: each is applied to a copy of the package, and the named script must fail."""
import os, pathlib, shutil, subprocess, sys
ROOT = pathlib.Path.cwd()
PKG = ROOT / "custom_components/heatpump_optimizer"
M = [
    ("flow_anchor.py", "if level_kw == 0.0 and low_kw is not None and kept:", "if level_kw == 0.0 and low_kw is not None:"),
    ("pump_arbiter.py", "rec is not None and rec.kept_at == now", "rec is not None and rec.kept_at is not None"),
    ("solve_lead.py", "series[k] = max(series[k], min(level, room))", "series[k] = min(level, room)"),
    ("solve_lead.py", "mean = np.where(held[_OVER] < 1.0, np.maximum(mean, np.minimum(least_kw, full_kw)), mean)", "mean = np.maximum(mean, np.minimum(least_kw, full_kw))"),
    ("solve_lead.py", "np.where(held[_SPACE] > 0.0, 0.0, least_kw)", "least_kw"),
    ("solve_lead.py", "modulation_floor=result.duty_floor_kw) else 0.0", "modulation_floor=None) else 0.0"),
    ("duty_switch.py", "if not kw or at < since or", "if not kw or"),
    ("duty_switch.py", "kept.heat_pump_on_schedule = [*runs[:i], True, *runs[i + 1:]]", "pass"),
    ("duty_switch.py", "leg_rule(rec, cfg).dhw_min * 60.0", "leg_rule(rec, cfg).heat_min * 60.0"),
    ("coordinator.py", "plan=duty_switch.carried(duty_switch.record_for(self), self._optimization_result, dt_util.now(), ctx._config)", "plan=self._optimization_result"),
]
tests = ["guard_pins", "features_plan"]
for n in [int(a) for a in sys.argv[1:]] or range(len(M)):
    name, old, new = M[n]
    path = PKG / name
    text = path.read_text()
    if text.count(old) != 1:
        print(n, name, "NOT APPLIED", text.count(old), flush=True)
        continue
    path.write_text(text.replace(old, new))
    try:
        for t in tests:
            r = subprocess.run([sys.executable, f"tests/{t}.py"], capture_output=True, text=True)
            fails = [x.strip()[:150] for x in (r.stdout + r.stderr).splitlines() if "FAIL" in x]
            print(n, name, "|", new[:60], "|", t, "exit", r.returncode, fails[:2], flush=True)
            if r.returncode:
                break
    finally:
        path.write_text(text)
