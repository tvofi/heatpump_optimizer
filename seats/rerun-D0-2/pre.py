"""Installs a finding's perturbation in memory as the production function, then runs its harness's main(). Harness unchanged.
Usage: pre.py ID harness_path [harness args]. With the perturbation installed the harness's prod arm is the perturbed one."""
import importlib.util, sys
from pathlib import Path
from unittest import mock
fid, path, args = sys.argv[1], Path(sys.argv[2]).resolve(), sys.argv[3:]
sys.path.insert(0, str(path.parent))
spec = importlib.util.spec_from_file_location(path.stem, path)
m = importlib.util.module_from_spec(spec); sys.modules[path.stem] = m; spec.loader.exec_module(m)
from heatpump_optimizer import optimizer as om
if fid == "71":
    orig = om.HeatPumpOptimizer._derive_hold_schedule
    def derive(self, power, prices, temp_min_bounds):
        out = orig(self, power, prices, temp_min_bounds)
        return out if out is not None else m.price_only_hold_schedule(self, power, prices, temp_min_bounds)
    mock.patch.object(om.HeatPumpOptimizer, "_derive_hold_schedule", derive).start()
elif fid == "72":
    orig_rp = om._run_plans
    def run_plans(o, h, space, other, lo, hi, cycled):
        plans = orig_rp(o, h, space, other, lo, hi, cycled)
        z = m._make_zero_candidate(o, space, other, lo, hi, cycled)
        if z is not None:
            plans.append(z)
        return plans
    mock.patch.object(om, "_run_plans", run_plans).start()
elif fid == "73":
    m._patch_resolved_runs().__enter__()
elif fid == "74":
    m._patch_descend_continuation().__enter__()
sys.argv = [str(path), *args]
m.main()
