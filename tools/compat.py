"""compat.py HARNESS ARGS...: a round-13 finder's harness, unchanged, on a tree whose solver hands plans on as records.
The harness sees `_played_plan` in the form of its baseline: (opt, h, objective, weather, draws, space, dhw, heat)."""
import functools, runpy, sys, os, multiprocessing
multiprocessing.set_start_method("fork")
sys.path[:0] = ["."]
import numpy as np
from types import SimpleNamespace
from heatpump_optimizer import optimizer as om, dhw_charges, dhw_planner as dp
REAL = om._played_plan
def old_form(opt, h, objective, weather, draws, space, dhw, heat, whole=True):
    plan = om._PlanRecord(space=np.asarray(space), dhw=np.asarray(dhw), status="optimal", objective_value=0.0, avail=opt._space_avail, requirement=opt._dhw_requirement)
    score, breach, walk, trail = REAL(opt, h, objective, weather, draws, plan, np.asarray(heat), whole)
    return SimpleNamespace(walk=walk, end=trail.states[-1] if whole else None, objective_value=float(score.total), dhw_breach_cost=breach, score=score, raw=(score, breach, walk, trail))
class part(functools.partial):
    """functools.partial, but a bound ``_played_plan`` is called in the old form."""
    def __call__(self, *args, **k):
        if self.func not in (old_form, om._played_plan):
            return super().__call__(*args, **k)
        plan, heat, *rest = args; opt = self.args[0]
        opt._space_avail, opt._dhw_requirement = plan.avail, plan.requirement
        return om._played_plan(*self.args, plan.space, plan.charge, heat, *rest, **k).raw
om._played_plan, om.partial = old_form, part
real_inputs = om._walk_inputs
def inputs(opt, *a):
    if isinstance(a[0], om._PlanRecord):
        return real_inputs(opt, *a)
    return real_inputs(opt, om._PlanRecord(space=np.asarray(a[0]), dhw=np.asarray(a[1]), status="optimal", objective_value=0.0, avail=opt._space_avail, requirement=opt._dhw_requirement), a[2])
om._walk_inputs = inputs
for n in ("hot_water_breach_cost", "owed_gaps"):
    if not hasattr(dp, n): setattr(dp, n, getattr(dhw_charges, n))
real_with = om._with_dhw_power
if os.environ.get("H72"):
    def with_old(weather, dhw, model, space=None):
        n = len(dhw); start = {96: 58.0}.get(n, 35.0)
        return real_with(weather, dhw, model, (start, np.full(n, 0.2)), 0.25, space)
    om._with_dhw_power = with_old
if not hasattr(dhw_charges, "_cop_column"): dhw_charges._cop_column = None
sys.argv = sys.argv[1:]; sys.path.insert(0, os.path.dirname(sys.argv[0]))
runpy.run_path(sys.argv[0], run_name="__main__")
