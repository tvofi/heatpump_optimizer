"""The settings the program plans a house with, from its own coordinator, and the check that a harness plans with nothing else.

``from_mapping`` alone is not enough: the coordinator adds the start price, the tariff, the least minutes on each side and the
charging offsets when it makes a solve. ``received`` asks it. ``refuse_other`` stops a run whose settings differ from those in
anything the harness did not name.
"""
import dataclasses
import sys

import numpy as np

#: What a house states, by the program's own name for it: checked against the house, not only against the coordinator.
STATED = {"compressor_cycling_cost": "cycling_cost", "price_weight": "price_weight", "comfort_weight": "comfort_weight", "target_temperature": "target_temp",
          "min_temperature": "min_temp", "max_temperature": "max_temp", "peak_tariff_price_per_kw": "peak_price_per_kw", "price_risk_lambda": "price_risk_lambda",
          "mode_leg_heat_min_minutes": "mode_leg_heat_min_minutes", "mode_leg_dhw_min_minutes": "mode_leg_dhw_min_minutes",
          "heat_pump_max_power": "max_electrical_power", "heat_pump_min_power": "min_electrical_power", "heat_pump_cop_nominal": "cop_nominal",
          "heat_pump_cop_partload_derate": "cop_partload_derate", "dhw_setpoint": "dhw_setpoint", "dhw_min_temperature": "dhw_min_temp",
          "dhw_tank_volume": "dhw_tank_volume", "buffer_tank_volume": "buffer_tank_volume", "buffer_max_temperature": "buffer_max_temp",
          "house_heat_loss_coefficient": "heat_loss_coefficient", "house_thermal_mass": "room_thermal_mass", "slab_thermal_mass": "slab_thermal_mass",
          "slab_heat_transfer": "slab_heat_transfer", "combi_dhw_effectiveness": "combi_dhw_effectiveness", "combi_potable_volume_l": "combi_potable_volume_l"}


def fields(*parts):
    return {f.name: getattr(p, f.name) for p in parts for f in dataclasses.fields(p)}


def same(a, b):
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        return np.array_equal(np.asarray(a, dtype=float), np.asarray(b, dtype=float))
    return repr(a) == repr(b) or a == b


def received(config, at, steps=96):
    """``(OptimizationConfig, ThermalParameters)`` as this tree's coordinator hands them to a solve of a new install with ``config`` on the day ``at``."""
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    from homeassistant.util import dt

    dt.freeze(at)  # the water main's temperature follows the day of the year
    try:
        cfg, params, _state = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=dict(config)))._solve_hubs(steps, banded=False)
    finally:
        dt.freeze(None)
    return cfg, params


def refuse_other(config, cfg, params, at, named=("horizon_hours", "time_step_minutes"), show=True):
    """Print what the house states beside what the program plans with, and stop where a setting not ``named`` differs."""
    ours, theirs = fields(cfg, params), fields(*received(config, at))
    wrong = [(k, theirs[k], ours[k]) for k in ours if k not in named and not same(ours[k], theirs[k])]
    line = []
    for key, name in STATED.items():
        if key in config and name in ours and name not in named:
            line.append("%s %s/%s" % (key, config[key], ours[name]))
            if abs(float(config[key]) - float(ours[name])) > 1e-9:
                wrong.append((name, config[key], ours[name]))
    if show:
        print("SETTINGS house/program: " + ", ".join(line))
    if wrong:
        sys.exit("REFUSED, the program does not get the house's settings: " + "; ".join("%s should be %r, is %r" % w for w in wrong))
    return ours


def refuse_unstated(config, cfg, params, named=()):
    """Stop where the program plans with another value than the house states, for the settings both name."""
    ours = fields(cfg, params)
    wrong = ["%s is %r, the program has %r" % (k, config[k], ours[n]) for k, n in STATED.items()
             if k in config and n in ours and n not in named and abs(float(config[k]) - float(ours[n])) > 1e-9]
    if wrong:
        sys.exit("REFUSED, the program does not get the house's settings: " + "; ".join(wrong))
