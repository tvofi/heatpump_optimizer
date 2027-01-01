"""Hand mutants of the reheat estimate and signal, each against the #4749 block of tests/features_dhw.py (cut.py). Run from a throwaway checkout of the head: mut3.py <cut.py>"""
import subprocess, sys, os
f = "custom_components/heatpump_optimizer/away.py"; src = open(f).read()
R = "run_levels(p.max_electrical_power, p.min_electrical_power, False, None, None)[0]"
M = {"none (control)": ("", ""), "full power": (R, "max(float(p.max_electrical_power), 1e-3)"), "0.8 alone": (R, "max(p.max_electrical_power * 0.8, 1e-3)"),
 "0.8 and the 0.1 floor, no minimum": (R, "max(p.max_electrical_power * 0.8, 0.1)"), "lowest level for run level": (R, R[:-3] + "[1]"),
 **{f"{f} of nameplate, floors kept": (R, f"max(0.1, p.max_electrical_power * {f}, p.min_electrical_power)") for f in (0.70, 0.74, 0.76, 0.78, 0.82, 0.85, 0.9)},
 "min power only": (R, "max(0.1, p.min_electrical_power)"), "heat guard off": ("    if not heat > 0.0:", "    if False:"), "COP floor dropped": ("cop = max(float(model.compute_cop_dhw(thermal_state.outdoor_temperature, floor)), 1.0)", "cop = float(model.compute_cop_dhw(thermal_state.outdoor_temperature, floor))"),
 "24 h limit dropped": ("return min(MAX_RECOVERY_HOURS, power_for_heat_kw(p, cop, heat) / run_kw)", "return power_for_heat_kw(p, cop, heat) / run_kw"),
 "return deleted": ("return min(MAX_RECOVERY_HOURS, power_for_heat_kw(p, cop, heat) / run_kw)", "pass"),
 "heating part's share dropped": ("    heat += charge_below_kw(p, heat)", "    heat += 0.0"),
 "hold's and -> or": ("held.dhw_recovery_active and held.return_time", "held.dhw_recovery_active or held.return_time"), "start <= -> <": ("or left <= tank_recovery", "or left < tank_recovery")}
try:
    for n, (a, b) in M.items():
        assert not a or src.count(a) == 1, n
        open(f, "w").write(src.replace(a, b) if a else src)
        r = subprocess.run([sys.executable, sys.argv[1]], capture_output=True, text=True, env={**os.environ, "PYTHONPATH": "tests/hastub:custom_components:tests"})
        print(f"{n}: rc {r.returncode}", "|", "; ".join(l[:90] for l in r.stdout.splitlines() if "FAIL" in l) or (r.stderr.strip().splitlines() or r.stdout.strip().splitlines())[-1][:100], flush=True)
finally: open(f, "w").write(src)
