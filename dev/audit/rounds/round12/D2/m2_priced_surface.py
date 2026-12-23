"""D2 M2 priced-inputs-surface: each input of the priced COP/power formula,
derived from the device's control surface, per (space_setpoint_unit x
compressor_modulation) cell, executed through production.

Metric (one line): per cell, over the five climates' 24 h weather series and
their season's price profile, (a) the priced-input fingerprint
(ThermalParameters.from_config + OptimizationConfig.from_mapping fields that
differ from the indoor/auto cell), and (b) `subfloor_steps` = count of shipped
steps whose total draw (power_schedule + dhw_power_schedule) lies in
(MIN_RUNNING_DRAW_KW, p_min - 1e-6) or above p_max + 1e-6 on a cell whose
levels are clamped (`levels_clamped(cfg)` True: the device surface cannot
duty-cycle), and (c) `cost_gap` = max |predicted_cost - sum(price *
shipped_total * dt)| / sum(...) (the priced power is the shipped power).
Count key: the shipped schedules `HeatPumpOptimizer.optimize` returns (the
value the seam delivers), never a config attribute.

Instrumented symbols: heatpump_optimizer.thermal_model:ThermalParameters.from_config,
heatpump_optimizer.optimizer:OptimizationConfig.from_mapping,
heatpump_optimizer.thermal_model:levels_clamped,
heatpump_optimizer.optimizer:HeatPumpOptimizer.optimize.

Command:  PYTHONPATH=tests/hastub:. python3 dev/audit/rounds/round12/D2/m2_priced_surface.py
          (--perturb swaps optimizer.levels_clamped for a constant False in memory,
           so clamped cells must start shipping sub-floor steps: subfloor rises from 0)
Expected: subfloor_steps == 0 on every clamped cell (tolerance 1e-6 kW);
          cost_gap <= 1e-6; fingerprint differs only in clamp_planned_levels.
Baseline SHA 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared linux sandbox.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import sys
import time
import dataclasses
sys.path[:0] = ["tests/hastub", "tests", "custom_components", "."]

import numpy as np

from heatpump_optimizer import optimizer as optmod
from heatpump_optimizer import thermal_model as tm
from heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState
from heatpump_optimizer.optimizer import OptimizationConfig, HeatPumpOptimizer
from profiles import house, weather, prices, solve_inputs
from golden import START

PERTURB = "--perturb" in sys.argv
CLIMATES = {"winter_cold": "winter_typical", "winter_mild": "winter_typical",
            "shoulder": "shoulder", "summer_cool": "summer_typical", "summer_warm": "summer_typical"}
UNITS = ("flow", "indoor", "return")
MODS = ("auto", "modulating", "on_off")
ENTITIES = {"heat_pump_switch_entity": "switch.hp", "space_setpoint_entity": "number.sp",
            "heat_pump_power_entity": "sensor.p", "heat_pump_supply_temp_entity": "sensor.s",
            "heat_pump_return_temp_entity": "sensor.r", "pump_duty_mode": "control"}
TOL = 1e-6


def cell_cfg(unit, mod):
    cfg = house()
    cfg.update(ENTITIES)
    cfg.update(space_setpoint_unit=unit, compressor_modulation=mod)
    return cfg


def fingerprint(cfg):
    tp = ThermalParameters.from_config(cfg)
    oc = OptimizationConfig.from_mapping(cfg)
    return ({f.name: repr(getattr(tp, f.name)) for f in dataclasses.fields(tp)},
            {f.name: repr(getattr(oc, f.name)) for f in dataclasses.fields(oc)}, tp, oc)


def solve(tp, oc, climate):
    params = dataclasses.replace(tp)
    params.dhw_enabled = True
    oc = dataclasses.replace(oc, horizon_hours=24, time_step_minutes=15)
    opt = HeatPumpOptimizer(ThermalModel(params), oc)
    outdoor, wind, rain, solar = weather(climate, START)
    pr = prices(CLIMATES[climate], START)
    n = oc.n_steps
    st = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(outdoor[0]),
                      upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=50.0,
                      dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0)
    res = opt.optimize(inputs=solve_inputs(initial_state=st, prices=np.asarray(pr[:n], float),
                                           outdoor_temps=np.asarray(outdoor[:n], float),
                                           wind_speeds=np.asarray(wind[:n], float),
                                           precipitation=np.asarray(rain[:n], float),
                                           solar_radiation=np.asarray(solar[:n], float), start_time=START))
    return opt, res, np.asarray(pr[:n], float), oc.dt_hours


def main():
    t0, c0 = time.time(), time.process_time()
    th0 = time.thread_time()
    if PERTURB:
        optmod.levels_clamped = lambda cfg: False  # in-memory perturbation
    ref = fingerprint(cell_cfg("indoor", "auto"))
    for unit in UNITS:
        for mod in MODS:
            cfg = cell_cfg(unit, mod)
            d, o, tp, oc = fingerprint(cfg)
            diff = [k for k in d if d[k] != ref[0][k]] + [k for k in o if o[k] != ref[1][k]]
            clamped = bool(oc.clamp_planned_levels)
            p_min, p_max = tp.min_electrical_power, tp.max_electrical_power
            sub = 0
            subfloor_any = 0
            gap = 0.0
            steps = 0
            for climate in CLIMATES:
                opt, res, pr, dt = solve(tp, oc, climate)
                space = np.asarray(res.power_schedule, float)
                dhw = np.asarray(res.dhw_power_schedule or np.zeros_like(space), float)
                tot = space + dhw
                steps += len(tot)
                low = (tot > tm.MIN_RUNNING_DRAW_KW) & (tot < p_min - TOL)
                high = tot > p_max + TOL
                subfloor_any += int(np.sum(low))
                if clamped:
                    sub += int(np.sum(low | high))
                else:
                    sub += int(np.sum(high))
                paid = float(np.sum(pr * tot * dt))
                if paid > 0:
                    gap = max(gap, abs(float(res.predicted_cost) - paid) / paid)
            tag = f"{unit}_{mod}"
            print(f"RESULT {tag}_priced_diff={','.join(diff) or 'none'}")
            print(f"RESULT {tag}_clamped={clamped}")
            print(f"RESULT {tag}_steps={steps} count")
            print(f"RESULT {tag}_subfloor_or_over_violations={sub} count")
            print(f"RESULT {tag}_subfloor_steps_any={subfloor_any} count")
            print(f"RESULT {tag}_cost_gap={gap:.3e} ratio")
    # The auto cell's resolution on the three write surfaces the options text names:
    # switch + setpoint (no frequency) -> on/off; + a frequency sensor -> modulating;
    # setpoint alone -> modulating (duty-cycle reading).
    for name, extra, drop in (("switch_setpoint", {}, ()),
                              ("switch_setpoint_freq", {"compressor_freq_sensor": "sensor.hz"}, ()),
                              ("setpoint_only", {}, ("heat_pump_switch_entity",))):
        for unit in UNITS:
            cfg = cell_cfg(unit, "auto")
            cfg.update(extra)
            for key in drop:
                cfg.pop(key)
            print(f"RESULT auto_surface_{name}_{unit}_clamped={tm.levels_clamped(cfg)}")
    cpu = time.process_time() - c0
    th = time.thread_time() - th0
    print(f"RESULT wall={time.time()-t0:.1f} s")
    print(f"RESULT thread_factor={cpu / max(th, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = [l for l in open('/proc/vmstat') if l.startswith('pswpin')][0].split()[1]
    except Exception:
        sw = "na"
    print(f"RESULT swapins={sw}")


if __name__ == "__main__":
    main()
