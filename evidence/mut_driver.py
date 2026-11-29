"""Reviewer's mutant driver for PR #3930 round 4: apply one exact-text replacement, run a command, restore."""
import subprocess, sys, pathlib, os
tree = pathlib.Path(sys.argv[1]); muts = [
 ("M5 quiet filter off (stale_keys)", "custom_components/heatpump_optimizer/inputs.py",
  "if r.stale and not r.quiet)", "if r.stale)"),
 ("M5c details quiet skip off", "custom_components/heatpump_optimizer/inputs.py",
  "if reading.entity_id is None or reading.ok or reading.quiet:", "if reading.entity_id is None or reading.ok:"),
 ("M6 InputHealth.live returns None", "custom_components/heatpump_optimizer/inputs.py",
  "return reading.value if reading is not None and reading.ok else None", "return None"),
 ("M8 HA clock fallback", "custom_components/heatpump_optimizer/inputs.py",
  "        return datetime.now(UTC)\n\n    def _age_minutes", "        from homeassistant.util import dt as _d\n        return _d.utcnow()\n\n    def _age_minutes"),
 ("M2 PV age gate off", "custom_components/heatpump_optimizer/inputs.py",
  "        if not self.read(key, entity_id=entity_id).ok:\n            return None\n        return state_power_kw", "        return state_power_kw"),
 ("M6b hold whole series", "custom_components/heatpump_optimizer/plan_step.py",
  "if i < len(starts) and starts[i].timestamp() < end else v", "if True else v"),
 ("R1 scale deleted", "custom_components/heatpump_optimizer/inputs.py",
  "        scale=config.staleness_max_age_scale,\n", ""),
 ("R2 enabled deleted", "custom_components/heatpump_optimizer/inputs.py",
  "        enabled=config.staleness_watchdog_enabled,\n", ""),
]
cmd = sys.argv[2]; only = sys.argv[3:] 
for name, rel, old, new in muts:
    if only and not any(name.startswith(o) for o in only): continue
    p = tree / rel; src = p.read_text()
    if src.count(old) != 1: print(f"{name}: SITE NOT UNIQUE ({src.count(old)})"); continue
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run(cmd, shell=True, cwd=tree, capture_output=True, text=True, timeout=1500)
        out = r.stdout + r.stderr
        fails = [l.strip() for l in out.splitlines() if l.strip().startswith("FAIL")]
        summ = [l for l in out.splitlines() if "CHECKS" in l and ("PASSED" in l or "FAILED" in l)]
        print(f"{name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} {summ[-1:] } {fails[:3]}" + ("" if fails or r.returncode==0 else " tail=" + out[-300:].replace(chr(10),' | ')), flush=True)
    finally:
        p.write_text(src)
r = subprocess.run("git diff --quiet -- custom_components", shell=True, cwd=tree); print("restored-clean rc", r.returncode)
