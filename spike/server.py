"""Plans on request, from the tree it is started in: pickled jobs on stdin, pickled plans on stdout. The pipe joins two processes of one run; nothing else writes to it."""
import os, pickle, sys, traceback
from dataclasses import fields, replace
out = os.fdopen(os.dup(1), "wb"); os.dup2(2, 1)
sys.path[:0] = [".", "tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import tests.golden as g
from profiles import solve_inputs
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.thermal_model import ThermalModel


def known(obj, over):
    names = {f.name for f in fields(obj)}
    return replace(obj, **{k: v for k, v in over.items() if k in names}), sorted(set(over) - names)


made = g.make(**g.SCENARIOS["valve_storage"])
opt = None
arm = os.environ.get("ARM", "base")
while True:
    try:
        job = pickle.load(sys.stdin.buffer)
    except EOFError:
        break
    try:
        if job["params"] is not None:
            p, unknown = known(made["optimizer"].model.params, job["params"])
            opt = HeatPumpOptimizer(ThermalModel(p), made["optimizer"].config)
        st, _ = known(made["state"], job["state"])
        call = lambda: opt.optimize(inputs=solve_inputs(initial_state=st, prices=job["price"], outdoor_temps=job["outdoor"], start_time=job["start"]))
        if arm == "base":
            r = call()
        else:
            import arms2 as arms
            s = job["start"]
            arms._SOLVE["now"] = (st.dhw_temperature, (s.hour + s.minute / 60 + np.arange(len(job["price"])) * 0.25) % 24, 0.25)
            with arms.ARMS[arm]():
                r = call()
        need = getattr(opt, "_dhw_requirement", None)
        ans = dict(space=np.array(r.power_schedule, float), dhw=np.array(r.dhw_power_schedule, float), need=None if need is None else np.array(need, float),
                   unknown=unknown if job["params"] is not None else [], status=r.status)
    except Exception:
        ans = dict(error=traceback.format_exc()[-1500:])
    pickle.dump(ans, out); out.flush()
