"""Producer half of why_texts.mjs, JSON on stdout. Hooks optimizer:HeatPumpOptimizer.optimize/get_current_action,
slot_drivers:judge_runs, heat_energy:HeatEnergyMeter.observe_counters."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import sys, json; sys.path.insert(0, "."); sys.path.insert(0, "tests"); import harness  # noqa: F401,E402
from datetime import datetime, timedelta, timezone  # noqa: E402
import numpy as np  # noqa: E402
from profiles import solve_inputs  # noqa: E402
from custom_components.heatpump_optimizer import heat_energy as he  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
P = "--perturb" in sys.argv
T0 = datetime(2026, 1, 15, 11, tzinfo=timezone.utc); n = 48
prices = np.where(np.arange(n) < 8, 0.5, 2.0)
opt = HeatPumpOptimizer(ThermalModel(ThermalParameters()), OptimizationConfig(
    horizon_hours=n // 4, time_step_minutes=15, target_temp=21.0, min_temp=19.0, max_temp=23.0, pv_export_price=0.3 if P else -0.3))
res = opt.optimize(inputs=solve_inputs(
    initial_state=ThermalState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0, slab_temperature=22.0, outdoor_temperature=-2.0, dhw_temperature=55.0),
    prices=prices, outdoor_temps=np.full(n, -2.0), start_time=T0, pv_surplus=np.full(n, 8.0)))
why = opt.get_current_action(res, T0).get("why_now")
energy = [d for c in (why or {}).get("channels", []) for d in c.get("drivers", []) if d["code"] == "energy"]

def refusal(reads):
    m = he.HeatEnergyMeter(); out = []
    for i, kwh in enumerate(reads):
        m.observe_counters(T0 + timedelta(minutes=30 * i), kwh, 100.0 + i, configured=True, cadence_h=0.5, bounds_h=(0.25, 2.0), max_heat_kw=12.0)
        out.append(m.refusal)
    return next((r for r in out if r), None)
wrap = refusal([99999.0, 99999.9, 0.6, 1.4] if not P else [10.0, 11.0, 12.0])
jump = refusal([100.0, 101.0, 601.0, 602.0] if not P else [10.0, 11.0, 12.0])
json.dump({"price_now": float(res.prices[0]), "energy": energy, "power0": float(res.power_schedule[0]), "wrap": wrap, "jump": jump}, sys.stdout, default=str)
