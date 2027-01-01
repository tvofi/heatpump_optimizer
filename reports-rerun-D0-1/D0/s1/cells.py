"""Shared builder: one d0-grid cell id -> optimizer + SolveInputs (no measurement of its own).

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Imported by race.py and probes; run those.
Plants are golden.py's own scenario configs: valve-storage = SCENARIOS["valve_storage"]'s overrides (750 l,
70 C, manual valve); wood = SCENARIOS["wood_two_tank"]'s with golden's fading burn; manual-valve-buffer = the
house's own 200 l tank behind a manual valve; flow-setpoint-behind-valve = valve-storage plus pump_duty_mode
control and a flow set-point unit.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import sys
for _p in ("tests", "tests/hastub", "custom_components"):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import golden  # noqa: E402
from profiles import solve_inputs  # noqa: E402
import heatpump_optimizer.optimizer as om  # noqa: E402

VALVE = {"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0}
PLANTS = {
    "plain": ({}, {}),
    "valve-storage": (VALVE, {"buffer_tank_temperature": 32.0}),
    "wood": ({**VALVE, "wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0},
             {"buffer_tank_temperature": 32.0, "wood_tank_temperature": 55.0}),
    "manual-valve-buffer": ({"mixing_valve_mode": "manual"}, {"buffer_tank_temperature": 32.0}),
    "flow-setpoint-behind-valve": ({**VALVE, "pump_duty_mode": "control", "space_setpoint_unit": "flow"},
                                   {"buffer_tank_temperature": 32.0}),
}


def build(cell):
    price, wx, topo, dhw, plant, hz = cell.split("/")
    cfg, st = PLANTS[plant]
    b = golden.make(two_zone=topo == "two-zone", dhw=dhw == "dhw", price_profile=price, weather_profile=wx,
                    hours=int(hz[:-1]), state_overrides=st, config_overrides=cfg)
    n = len(b["prices"])
    inp = solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
                       precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START,
                       external_heat_kw=golden.external_heat_for(n) if plant == "wood" else None)
    return b["optimizer"], inp


def total(r):
    """Production's ranking score (`_better_objective`): objective_value + ranked hot-water breach."""
    b = getattr(r, "_ranked_dhw_breach_cost", None)
    return float(r.objective_value) + float(r.dhw_breach_cost if b is None else b)


def _pswpin():
    return next(int(x.split()[1]) for x in open("/proc/vmstat") if x.startswith("pswpin "))


_SWAP0 = _pswpin()


def swapins():
    """Pages the machine swapped in since this process imported the builder (/proc/vmstat)."""
    return _pswpin() - _SWAP0
