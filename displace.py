"""The curve offset the tree really leaves in the pump, by its own function: the first step of each plan, over the plan's heat in that step. Run from the tree's root."""
import os, sys
ROOT = os.getcwd(); sys.path[:0] = [ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "hastub")]
import numpy as np
from types import SimpleNamespace as NS
from custom_components.heatpump_optimizer import optimizer as op, thermal_model as tm
par = tm.ThermalParameters(); cfg = op.OptimizationConfig(); print("dt_hours", cfg.dt_hours, "tau", par.ecl110_pid_tau_hours, "min/max", par.ecl110_displace_min, par.ecl110_displace_max)
S = [c for c in vars(op).values() if isinstance(c, type) and hasattr(c, "_power_to_displace_schedule")][0]
me = NS(model=NS(params=par), config=cfg); pmax = getattr(par, "max_electrical_power", None) or getattr(par, "heat_pump_max_power", None); print("max power", pmax)
for name, sched in (("no heat planned in this and the next hours", lambda n: np.zeros(n)), ("heat planned at 30 %", lambda n: np.full(n, .3 * pmax)), ("full heat", lambda n: np.full(n, float(pmax)))):
    d = S._power_to_displace_schedule(me, sched(48), np.full(48, -5.)); print(f"{name:45s} first steps of the plan: {d[:8]}")
