import subprocess, sys, pathlib, time
W = pathlib.Path("/root/wt")
M = [
 ("M1 interval_space_heat_kw guard off", "custom_components/heatpump_optimizer/heat_energy.py",
  "        if self.unplanned_charge(plan_split):\n            return None\n        return space_heat_kw(", "        if False:\n            return None\n        return space_heat_kw("),
 ("M2 slab_space_split unplanned term dropped", "custom_components/heatpump_optimizer/heat_energy.py",
  "            not self.unplanned_charge(plan_split)\n            and (a.observed", "            True\n            and (a.observed"),
 ("M3 fold_flow_lift evidence on next plan", "custom_components/heatpump_optimizer/coordinator.py",
  "evidence=_space_evidence(coord, split)) is not None:", "evidence=_space_evidence(coord, coord._commanded_split())) is not None:"),
 ("M4 fold_flow_lift attribution on next plan", "custom_components/heatpump_optimizer/coordinator.py",
  "a = heat_energy.meter_of(coord).attribution(split)", "a = heat_energy.meter_of(coord).attribution(coord._commanded_split())"),
 ("M5 fold_flow_lift floor on next plan", "custom_components/heatpump_optimizer/coordinator.py",
  "if split[0] + split[1] < draw_range", "if coord._commanded_power() < draw_range"),
 ("M6 learning_freeze DELIVERED_RATIO dropped", "custom_components/heatpump_optimizer/learning_freeze.py",
  "Sample.METERED_SPACE_HEAT, Sample.DELIVERED_RATIO})", "Sample.METERED_SPACE_HEAT})"),
 ("M7 settle_defrost evidence unplanned False", "custom_components/heatpump_optimizer/coordinator.py",
  "Evidence(unplanned_charge=unplanned, ask_ignored", "Evidence(unplanned_charge=False, ask_ignored"),
 ("M8 accuracy sample ignores unplanned", "custom_components/heatpump_optimizer/coordinator.py",
  "    return not unplanned and (reason is None", "    return (reason is None"),
 ("M9 booked_dhw_share unplanned->plan", "custom_components/heatpump_optimizer/heat_energy.py",
  "        if self.unplanned_charge(plan_split):\n            return 1.0\n", ""),
 ("M10 pending_unplanned_charge always False", "custom_components/heatpump_optimizer/heat_energy.py",
  "return plan_split is not None and self.unplanned_charge(plan_split)", "return False"),
 ("M11 settle_defrost call drops unplanned", "custom_components/heatpump_optimizer/coordinator.py",
  "self._settle_defrost(sample, defrost_window, unplanned)", "self._settle_defrost(sample, defrost_window)"),
 ("M12 diag share old space_share", "custom_components/heatpump_optimizer/coordinator.py",
  "share = 1.0 - heat_energy.meter_of(coord).booked_dhw_share(_planned_split(pending))", "share = 1.0 - heat_energy.dhw_share(heat_energy.meter_of(coord).attribution(_planned_split(pending)))"),
]
scripts = sys.argv[1:] or ["tests/features_model.py"]
import os
env = dict(os.environ, PYTHONPATH="tests/hastub")
for name, f, old, new in M:
    p = W / f; src = p.read_text()
    assert src.count(old) == 1, (name, src.count(old))
    p.write_text(src.replace(old, new))
    try:
        for s in scripts:
            r = subprocess.run(["python3", s], cwd=W, env=env, capture_output=True, text=True, timeout=900)
            tail = (r.stdout + r.stderr).strip().splitlines()[-1:] 
            print(f"{name} | {s} | rc={r.returncode} | {tail}", flush=True)
    finally:
        p.write_text(src)
