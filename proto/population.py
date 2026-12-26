"""The rows of d12_no_worse (91d79c7303), cut from its solve.py: `problem` builds one."""
import dataclasses
from datetime import datetime

import numpy as np
from profiles import prices as price_day, weather
from heatpump_optimizer import optimizer as O, thermal_model as TM

START = datetime(2026, 1, 15)


def day(kind, n):
    t = np.arange(n) / 4
    return {"steps": np.where(t % 24 < 4, 0.5, 1.5), "wide steps": np.where(t % 24 < 4, 0.1, 6.0), "wave": 1.0 + 0.6 * np.sin(2 * np.pi * (t - 3) / 12),
            "two dips": np.where((t % 12 > 2) & (t % 12 < 5), 0.4, 1.4), "flat": np.full(n, 1.2)}[kind]


def problem(kind, w):
    """The model, the optimizer's config, the state and the series of one row."""
    if kind == "table":
        from plant_cells import cell_plant, cell_state
        volume, loss, out, prices, hours, ceiling, outlet = w
        n = hours * 4
        params = cell_plant("pump outlet 55 C, combi", buffer_tank_volume=volume, buffer_max_temp=70.0, pump_max_outlet_c=outlet, heat_loss_coefficient=loss)
        cfg = O.OptimizationConfig(horizon_hours=hours, time_step_minutes=15, target_temp=21.0, min_temp=20.7, max_temp=ceiling)
        return params, cfg, cell_state(50.0, None), day(prices, n), np.full(n, out), np.zeros(n), np.zeros(n), np.zeros(n)
    c = w["config"]
    add = w.get("add", {})
    params = dataclasses.replace(TM.ThermalParameters.from_config(c), **add.get("params", {}))
    cfg = dataclasses.replace(O.OptimizationConfig.from_mapping(c), horizon_hours=24, time_step_minutes=15, **add.get("cfg", {}))
    ot, wi, ra, so = (np.asarray(x, dtype=float)[:96] for x in weather(w["climate"], START))
    combi = bool(getattr(params, "combi_tank_active", False))
    state = TM.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(ot[0]), dhw_temperature=50.0,
                            dhw_hours_since_legionella=add.get("hours", 20.0), upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                            buffer_tank_temperature=50.0 if combi else 40.0, wood_tank_temperature=45.0 if params.wood_tank_configured else None)
    px = np.asarray(price_day(w["price"], START), dtype=float)[:96]
    if "fee" in add.get("bring", ()):
        px = px + np.where((np.arange(96) >= 24) & (np.arange(96) < 88), 0.75, 0.15)
    return params, cfg, state, px, ot, wi, ra, so
