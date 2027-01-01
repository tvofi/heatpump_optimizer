#!/usr/bin/env python3
"""D3-s1 round 13: what a surviving mutant changes in a value the production function delivers.

METRIC  per case, the function's answer on the unmutated tree and with the mutant in force.
RUN     PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1/effects.py
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux, 4 cores
HOOKS   optimizer:_better_arrived, dhw_planner:DhwPlanner._build_dhw_requirements,
        thermal_model:ThermalModel.simulate_trajectory_with_dhw, flow_lift:ChargeOffset.observe.
PERTURB the named one-line production edit, swapped in memory; RESULT <case>_mutant must differ from
        RESULT <case>_original. Null: the same case with recompiled original code equals the original.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, sys
from types import SimpleNamespace as NS
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "tests", "custom_components"]
import numpy as np
from fork_drive import Mutator
import harness  # noqa: F401
from heatpump_optimizer import optimizer as O, thermal_model as T, flow_lift as F
P = "custom_components/heatpump_optimizer/"
MU = Mutator()


def line_of(f, old, nth=1):
    hits = [k for k, t in enumerate(open(P + f), 1) if t.strip() == old]
    return hits[nth - 1]


def measure(name, f, old, new, case):
    """Fork per arm, so a swapped function never reaches the next one."""
    n = line_of(f, old); raw = open(P + f).read().split("\n")[n - 1]; out = {}
    for arm, text in (("original", None), ("null", raw), ("mutant", raw[:len(raw) - len(raw.lstrip())] + new)):
        r, w = os.pipe(); pid = os.fork()
        if not pid:
            if text is not None:
                why = MU.apply(P + f, n, None if arm == "null" else text, MU.live())
                assert why is None, why
            try: v = case()
            except Exception as e: v = f"raises {type(e).__name__}"
            os.write(w, json.dumps(v).encode()); os._exit(0)
        os.close(w); out[arm] = json.loads(os.read(r, 65536)); os.waitpid(pid, 0)
        print(f"RESULT {name}_{arm}={out[arm]}")
    print(f"RESULT {name}_moves={int(out['mutant'] != out['original'])} null_moves={int(out['null'] != out['original'])}  {f}:{n}")


def arrived():
    """Two solved plans: `left` refuses 4 kWh at a lower score, `right` refuses none. The contract
    ("a plan sending less refused heat into a full store beats one whose lower score credits refused
    draw") picks `right`. Delivered: the refused kWh of the chosen plan."""
    left = NS(status="optimal", objective_value=10.0, dhw_breach_cost=0.0); right = NS(status="optimal", objective_value=11.0, dhw_breach_cost=0.0)
    return 4.0 if O._better_arrived(left, right, 4.0, 0.0) is left else 0.0


def offset():
    """A charging sample whose supply reading is missing is dropped."""
    c = F.ChargeOffset(10.0); c.observe(None, 45.0); return len(c.samples)


measure("better_arrived_refused_kwh", "optimizer.py", "if abs(ref_right - ref_left) > 1e-9:", "if False:", arrived)
measure("charge_offset_missing_supply", "flow_lift.py", "if supply is None or store is None or not np.isfinite(supply) or not np.isfinite(store):", "if False:", offset)


def reauth():
    """Delivered: how often one refused token opens Home Assistant's sign-in flow from this path."""
    from datetime import datetime  # noqa: F401
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import coordinator as C
    from heatpump_optimizer.price_model import PriceFailure
    started = []
    hass = FakeHass(); entry = FakeEntry(data={"tibber_token": "x", "name": "HP", "weather_entity": "weather.home",
                                               "indoor_temp_entity": "sensor.i", "outdoor_temp_entity": "sensor.o"})
    c = C.HeatPumpOptimizerCoordinator(hass, entry)
    c.config_entry = NS(entry_id="e", data={}, options={}, async_start_reauth=lambda _h: started.append(1))
    try: c._tibber_fetch_failed(PriceFailure("refused"), auth=True)
    except Exception: pass
    return len(started)


def horizon():
    """48 h of prices beside 24 h of weather: the plan covers the 24 h both reach. Delivered: its steps."""
    from datetime import datetime
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    o = HeatPumpOptimizer(T.ThermalModel(T.ThermalParameters()), OptimizationConfig())
    st = T.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=48.0)
    n = o.config.n_steps // 2; z = np.zeros(n)
    r = o.optimize(inputs=O.SolveInputs(state=st, start_time=datetime(2026, 1, 15), forecast=O.ForecastSeries(prices=np.linspace(0.5, 1.5, o.config.n_steps), outdoor_temps=z, wind_speeds=z, precipitation=z, solar_radiation=z)))
    return f"{r.status}: {len(r.power_schedule)} steps of {n}"


import homeassistant  # noqa: E402,F401
from heatpump_optimizer import coordinator as _C  # noqa: E402,F401  (loaded before the arms fork)
measure("refused_token_starts_sign_in", "coordinator.py", "if auth:  # D10-s1-03: Home Assistant stops retrying and asks for a token", "if False:", reauth)
measure("plan_steps_short_weather", "optimizer.py", "n_steps = min(len(prices), len(outdoor_temps), self.config.n_steps)", "n_steps = (len(prices))", horizon)


def causes():
    """A 0.6 kW supply cap on a -15 C day breaches the comfort floor. Delivered: the published
    predictive_info keys that name the room breach's cause."""
    from datetime import datetime
    o = O.HeatPumpOptimizer(T.ThermalModel(T.ThermalParameters()), O.OptimizationConfig())
    st = T.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=48.0)
    n = o.config.n_steps; z = np.zeros(n)
    r = o.optimize(inputs=O.SolveInputs(state=st, start_time=datetime(2026, 1, 15),
        forecast=O.ForecastSeries(prices=np.linspace(0.5, 1.5, n), outdoor_temps=z - 15.0, wind_speeds=z, precipitation=z, solar_radiation=z),
        limits=O.SolveLimits(power_caps_extra=np.full(n, 0.6))))
    return {k: (v if isinstance(v, (int, float, str)) else str(v)[:80]) for k, v in r.predictive_info.items() if "breach" in k}


measure("breach_causes_published", "optimizer.py", "return gaps", "pass", causes)


def prices():
    """A row whose total is NaN. Delivered: rows left for the plan."""
    from heatpump_optimizer import price_model as M
    return len(M.apply_price_adjustments([{"total": float("nan"), "startsAt": "a"}, {"total": 1.0, "startsAt": "b"}], 1.0, 0.0))


measure("price_rows_kept_nan", "price_model.py", "if not np.isfinite(total):", "if False:", prices)
