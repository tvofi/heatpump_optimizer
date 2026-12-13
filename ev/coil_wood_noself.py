"""Reviewer's probe (not the finder's): the coil-wood pair of tests/features_model.py, with an optional
perturbation that forces the all-off arm to ship whenever it is not withdrawn."""
import os, sys
import numpy as np
import harness  # noqa: F401  (puts custom_components on the path)
import heatpump_optimizer.optimizer as M
import heatpump_optimizer.thermal_model as TM
from heatpump_optimizer.dhw_planner import DhwPlanner as P
import plants as pl
from plants import _wf_mk, _WF_START, _WF_SC, solve_inputs
FORCE = os.environ.get("FORCE_OFF") == "1"
arms = []
real_pw = M._published_walk
def pw(opt, h, planner, space_of, objective, p_max, plan, arm, wood):
    out = real_pw(opt, h, planner, space_of, objective, p_max, plan, arm, None if os.environ.get("NO_SELF")=="1" else wood)
    arms.append((arm, wood is not None, out is None))
    return out
M._published_walk = pw
if FORCE:
    M._off_breaches_hot_water = lambda off, d: False
    M._better_objective = lambda l, r: r
b = _wf_mk(**_WF_SC["wood_coil"])
ext = np.zeros(len(b["prices"])); ext[:96] = 8.0 * (1.0 - np.arange(min(96, ext.size)) / 96.0)
TM.ThermalModel.simulate_trajectory_with_dhw = pl._wf_sim_spy
TM.dhw_coil_draw_reduction = pl._wf_red_spy
P._dhw_planner_draws = pl._wf_pd_spy
P._build_dhw_requirements = pl._wf_build_spy
M._realize_joint = pl._wf_joint_spy
M._lowest_arm = pl._wf_lowest_spy
res = b["optimizer"].optimize(inputs=solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"],
    wind_speeds=b["wind"], precipitation=b["rain"], solar_radiation=b["solar"], start_time=_WF_START, external_heat_kw=ext))
ok1, ok2, why = pl._wf_verdict(pl._wf_builds, pl._wf_joints, pl._wf_walks, pl._wf_shipped[-1], len(np.asarray(res.dhw_power_schedule))) \
    if len(pl._wf_shipped) == 1 else (False, False, f"{len(pl._wf_shipped)} shipped")
sh = pl._wf_shipped[-1]
print("FORCE_OFF", FORCE, "arms", arms)
print("shipped space sum", float(np.sum(sh.space)), "shortfall", getattr(sh, "dhw_shortfall_k", None))
print("wood", "PASS" if ok1 else "FAIL", "draws", "PASS" if ok2 else "FAIL", why)
sys.exit(0 if ok1 and ok2 else 1)
