"""Reviewer's own: does a plan let the room fall below the day target in the last hours before the night? Flat price, 0 C outside.
usage: PYTHONPATH=tests:tests/hastub python3 coast.py <checkout>"""
import numpy as np
import sys, dataclasses; sys.path.insert(0, sys.argv[1] + "/custom_components")
from datetime import datetime, timedelta, timezone
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig, SolveInputs
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
req = [f.name for f in dataclasses.fields(SolveInputs) if f.default is dataclasses.MISSING and f.default_factory is dataclasses.MISSING]
t0 = datetime(2026, 1, 15, 12, tzinfo=timezone.utc); n = 96
for em in ("floor", "radiators"):
  for night in (21.0, 19.0):
    p = ThermalParameters.from_config({"upper_floor_emitter": em, "dhw_enabled": False}); m = ThermalModel(p)
    cfg = OptimizationConfig(horizon_hours=24, time_step_minutes=15, comfort_temp_day=21.0, comfort_temp_night=night, target_temp=21.0, min_temp=18.0)
    from heatpump_optimizer import optimizer as O; C = next(getattr(O, k) for k in dir(O) if isinstance(getattr(O, k), type) and {"prices", "outdoor_temps"} <= {g.name for g in (dataclasses.fields(getattr(O, k)) if dataclasses.is_dataclass(getattr(O, k)) else ())} and k != "OptimizationResult" and "series" in k.lower())
    sr = C(**{g.name: np.full(n, 1.0 if "price" in g.name else 0.0) for g in dataclasses.fields(C) if g.default is dataclasses.MISSING and g.default_factory is dataclasses.MISSING})
    v = {"forecast": sr, "state": ThermalState(room_temperature=21.0, slab_temperature=25.0, outdoor_temperature=0.0), "start_time": t0}
    for k in req:
        if k not in v: v[k] = t0 if "time" in k or "start" in k else [t0 + timedelta(minutes=15 * i) for i in range(n)] if "stamp" in k else [1.0] * n if "price" in k else [0.0] * n
    r = HeatPumpOptimizer(m, cfg).optimize(inputs=SolveInputs(**v)); T = list(r.room_temp_trajectory)
    e = cfg.day_end_hour; print(em, "day/night target 21/%g, day ends %s:" % (night, e), {f"{h}:00": round(T[(h - 12) * 4], 2) for h in range(e - 5, e + 3) if 0 <= (h - 12) * 4 < len(T)})
