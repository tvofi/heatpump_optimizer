#!/usr/bin/env python3
"""R12-SIMPLIFY-P09: followed-plant and single-solve comparison against another tree's solver.

    python3 dev/audit/harnesses/r12_simplify_p09.py [--tree DIR] [--rows a,b|SET] [--seeds 0,1,2]
        [--loop LOSS] [--every MIN] [--settle-days DAYS]

Metric: with ``--loop LOSS``, ``r12_simplify_p08.py``'s followed-day score (using the house's
actual hot-water flag, re-plan interval ``--every`` in 10..120 min and multiple of 15, default
the tree's ``DEFAULT_OPTIMIZATION_INTERVAL``, and a steady thermostat-settled start of
``--settle-days`` days, default 1 = 24 h), plus compressor start cost at the product's own
``start_price``. Without ``--loop``, the shipped plan's own objective.
All row settings enter through the stored configuration dict (``ThermalParameters.from_config``,
``EntryConfig.from_mapping``, ``OptimizationConfig.from_mapping``), mirroring coordinator wiring
for ``compressor_cycling_cost``, and are asserted effective before solving.
Perturbation: ``--tree`` a worktree of the base, whose descents first run with the supply ceiling
lifted: the ``*_one_mild`` and ``ceil35_*`` rows exercise M03. ``free_*`` prices no start and is
the null row.
Null: the draws' spread, as in ``r12_simplify_p08.py``.
"""
from __future__ import annotations

import os

for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")

import argparse
import sys
import time
from dataclasses import replace
from pathlib import Path

import r12_simplify_p08 as p08

TWO, VALVE = {"two_zone": True}, p08.VALVE
VALVE_WRITE = {"buffer_tank_volume": 500.0, "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve_write"}
COMBI_DIRECT = {**p08.COMBI, "topology_layout": "valve_upper_direct_slab", "store_c": 55.0}
COMBI_VALVE = {**p08.COMBI, "store_c": 35.0}
LOW_CEIL = {"heat_pump_max_outlet_temp": 35.0, "mixing_valve_mode": "none"}
WOOD_NARROW = {
    "two_zone": True,
    "mixing_valve_mode": "manual",
    "buffer_tank_volume": 750.0,
    "buffer_max_temperature": 70.0,
    "wood_tank_top_entity": "sensor.wood_top",
    "wood_tank_volume": 50.0,
    "dhw_wood_coil_enabled": True,
    "dhw_schedule_enabled": True,
    "dhw_daily_consumption": 600.0,
    "dhw_windows": "06:00-07:00",
    "dhw_setpoint": 55.0,
}

#: name: (price profile, weather profile, hot water, plant figures, cycling cost, clamped)
PLANTS = {"one": {}, "two": TWO, "one_valve": VALVE, "two_valve": {**TWO, **VALVE}}
DAYS = {"cold": ("winter_typical", "winter_cold"), "mild": ("flat", "winter_mild"), "shoulder": ("shoulder", "shoulder")}
STARTS = {"clamped": (0.0, True), "wear1": (1.0, False), "wear3": (3.0, True)}

ROWS: dict[str, tuple[str, str, bool, dict, float, bool]] = {
    f"{s}_{p}_{d}": (*day, False, figures, *start)
    for s, start in STARTS.items()
    for p, figures in PLANTS.items()
    for d, day in DAYS.items()
}
ROWS |= {f"free_two_{d}": (*day, False, TWO, 0.0, False) for d, day in DAYS.items()}

EXTRA_ROWS: dict[str, tuple[str, str, bool, dict, float, bool]] = {
    # DHW-on rows (including duty-leg arbitration)
    "dhw_clamped_one_cold": ("winter_typical", "winter_cold", True, {}, 0.0, True),
    "dhw_wear1_one_mild": ("flat", "winter_mild", True, {}, 1.0, False),
    "dhw_wear3_two_cold": ("winter_typical", "winter_cold", True, TWO, 3.0, True),
    "dhw_wear1_two_valve_shoulder": ("shoulder", "shoulder", True, {**TWO, **VALVE}, 1.0, False),
    "dhw_free_two_cold": ("winter_typical", "winter_cold", True, TWO, 0.0, False),
    "dhw_duty_two_cold": ("winter_typical", "winter_cold", True, {**TWO, "pump_duty_mode": "control"}, 0.0, True),
    # Combi rows (direct slab and valved)
    "combi_direct_wear1_cold": ("winter_typical", "winter_cold", True, COMBI_DIRECT, 1.0, False),
    "combi_direct_clamped_mild": ("flat", "winter_mild", True, COMBI_DIRECT, 0.0, True),
    "combi_valve_clamped_mild": ("flat", "winter_mild", True, COMBI_VALVE, 0.0, True),
    # Low supply ceiling (35 C, direct plant)
    "ceil35_one_nodhw_cold": ("winter_typical", "winter_cold", False, LOW_CEIL, 0.0, True),
    "ceil35_one_dhw_cold": ("winter_typical", "winter_cold", True, LOW_CEIL, 0.0, True),
    "ceil35_two_nodhw_cold": ("winter_typical", "winter_cold", False, {**TWO, **LOW_CEIL}, 0.0, True),
    "ceil35_two_dhw_cold": ("winter_typical", "winter_cold", True, {**TWO, **LOW_CEIL}, 0.0, True),
    # D12 matrix axes reached by M03 (one-speed pump, actuator write, summer/cooling-era negative tariff, extreme tariff, wood coil narrow window)
    "on_off_one_dhw_cold": ("winter_typical", "winter_cold", True, {"compressor_modulation": "on_off"}, 0.0, True),
    "valve_write_two_dhw_cold": ("winter_typical", "winter_cold", True, {**TWO, **VALVE_WRITE, "pump_duty_mode": "control"}, 0.0, False),
    "summer_one_neg": ("summer_negative", "summer_warm", True, {}, 0.0, False),
    "tariff_extreme_two_dhw_cold": ("winter_extreme", "winter_cold", True, TWO, 1.0, False),
    "wood_narrow_two_dhw_cold": ("winter_typical", "winter_cold", True, WOOD_NARROW, 0.0, False),
}
ROWS |= EXTRA_ROWS

SETS: dict[str, list[str]] = {
    "core": [
        "clamped_one_mild",
        "wear3_one_shoulder",
        "wear1_one_cold",
        "free_two_cold",
        *EXTRA_ROWS,
    ],
    "original": [k for k in ROWS if k not in EXTRA_ROWS],
    "extra": list(EXTRA_ROWS),
    "all": list(ROWS),
}


def _stored_figures(name: str) -> dict:
    _px, _wx, hot, figures, cyc, clamped = ROWS[name]
    out = {k: v for k, v in figures.items() if k != "store_c"}
    out["dhw_enabled"] = bool(hot)
    out["compressor_cycling_cost"] = float(cyc)
    out.setdefault("compressor_modulation", "on_off" if clamped else "modulating")
    return out


def _assert_settings_effective(name: str, opt, stored: dict) -> None:
    from heatpump_optimizer import optimizer as om
    from heatpump_optimizer.entry_config import EntryConfig

    _px, _wx, hot, figures, cyc, clamped = ROWS[name]
    entry = EntryConfig.from_mapping(stored)
    cfg, p = opt.config, opt.model.params
    assert cfg.clamp_planned_levels is clamped, f"{name}: clamp_planned_levels={cfg.clamp_planned_levels} != {clamped}"
    assert entry.compressor_cycling_cost == cyc, f"{name}: entry cycling_cost={entry.compressor_cycling_cost} != {cyc}"
    assert cfg.cycling_cost == cyc, f"{name}: config.cycling_cost={cfg.cycling_cost} != {cyc}"
    expected_start = cyc if (cyc > 0 or not clamped) else om.CLAMPED_DEFAULT_START_PRICE
    assert cfg.start_price == expected_start, f"{name}: start_price={cfg.start_price} != {expected_start}"
    assert p.dhw_enabled is hot, f"{name}: dhw_enabled={p.dhw_enabled} != {hot}"
    if "heat_pump_max_outlet_temp" in figures:
        assert p.pump_max_outlet_c == figures["heat_pump_max_outlet_temp"], (
            f"{name}: pump_max_outlet_c={p.pump_max_outlet_c} != {figures['heat_pump_max_outlet_temp']}"
        )
    if figures.get("dhw_combi_tank_enabled"):
        assert p.combi_tank_active, f"{name}: combi_tank_active is False"
    if figures.get("mixing_valve_mode"):
        assert p.mixing_valve_mode == figures["mixing_valve_mode"], (
            f"{name}: mixing_valve_mode={p.mixing_valve_mode} != {figures['mixing_valve_mode']}"
        )
    if figures.get("pump_duty_mode") == "control":
        assert cfg.serves_duty_legs, f"{name}: serves_duty_legs is False"
    if figures.get("dhw_wood_coil_enabled"):
        assert p.dhw_coil_active, f"{name}: dhw_coil_active is False"
        assert p.dhw_schedule_enabled is True, f"{name}: dhw_schedule_enabled is False"
    if figures.get("two_zone"):
        assert p.two_zone_enabled, f"{name}: two_zone_enabled is False"
    if "topology_layout" in figures:
        assert p.topology_layout == figures["topology_layout"], (
            f"{name}: topology_layout={p.topology_layout} != {figures['topology_layout']}"
        )
    if figures.get("dhw_wood_coil_enabled"):
        import numpy as np
        raw_max = float(opt.model.dhw_draw_rates(np.arange(96) * 0.25).max())
        limit = p.wood_tank_thermal_mass * (p.dhw_setpoint - p.dhw_inlet_reference) / (0.25 * 0.5)
        assert raw_max > limit, f"{name}: wood coil not binding ({raw_max:.2f} <= {limit:.2f})"
    # Perturbation checks for settings whose configured value may match the tree's default.
    checks = {
        "compressor_cycling_cost": (cyc + 1.5, lambda s: EntryConfig.from_mapping(s).compressor_cycling_cost),
        "compressor_modulation": ("modulating" if clamped else "on_off", lambda s: om.OptimizationConfig.from_mapping(s).clamp_planned_levels),
        "dhw_enabled": (not hot, lambda s: om.ThermalParameters.from_config(s).dhw_enabled),
        "mixing_valve_mode": ("manual" if stored.get("mixing_valve_mode", "none") == "none" else "none",
                              lambda s: om.ThermalParameters.from_config(s).mixing_valve_mode),
    }
    if "buffer_max_temperature" in stored:
        checks["buffer_max_temperature"] = (stored["buffer_max_temperature"] - 10.0,
                                            lambda s: om.ThermalParameters.from_config(s).buffer_max_temp)
    if "dhw_schedule_enabled" in stored:
        checks["dhw_schedule_enabled"] = (not stored["dhw_schedule_enabled"],
                                            lambda s: om.ThermalParameters.from_config(s).dhw_schedule_enabled)
    for key, (alt_val, reader) in checks.items():
        base_v, alt_v = reader(stored), reader({**stored, key: alt_val})
        assert alt_v != base_v, f"{name}: {key} change ({stored.get(key)!r} -> {alt_val!r}) had no effect ({base_v!r})"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--rows", default="core")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--loop", type=float)
    ap.add_argument("--every", type=p08.minutes, help="minutes between plans (10..120, multiple of 15); default tree's own interval")
    ap.add_argument("--settle-days", type=int, default=1, help="steady thermostat pre-simulation days (default 1 = 24 h)")
    args = ap.parse_args()
    if args.settle_days < 1:
        ap.error("--settle-days must be >= 1")
    for part in ("tests", "custom_components", "tests/hastub"):
        sys.path.insert(0, str(Path(args.tree).resolve() / part))
    import numpy as np
    from heatpump_optimizer import const, optimizer as om, thermal_model as tm
    from heatpump_optimizer.entry_config import EntryConfig

    every = args.every or const.DEFAULT_OPTIMIZATION_INTERVAL
    step_k = every // 15
    raw_names = args.rows.split(",")
    names = [n for asked in raw_names for n in SETS.get(asked, [asked])]
    for name in names:
        if name not in ROWS:
            ap.error(f"unknown row {name!r}")

    real_build, real_settled, real_optimize = p08.build, p08.settled, om.HeatPumpOptimizer.optimize
    ran_space: list[float] = []
    ran_dhw: list[float] = []
    last_price: list[float] = []
    verified_rows: set[str] = set()

    def build_row(name: str, seed: int):
        px, wx, hot, figures, _cyc, _clamped = ROWS[name]
        stored_figs = _stored_figures(name)
        _skip = {"compressor_cycling_cost"}
        if not stored_figs["dhw_enabled"]:
            pass
        else:
            _skip.add("dhw_enabled")
        if stored_figs.get("compressor_modulation") == "modulating":
            _skip.add("compressor_modulation")
        if stored_figs.get("mixing_valve_mode") == "none":
            _skip.add("mixing_valve_mode")
        if stored_figs.get("buffer_max_temperature") == 70.0:
            _skip.add("buffer_max_temperature")
        if stored_figs.get("dhw_schedule_enabled") is True:
            _skip.add("dhw_schedule_enabled")
        p08_figs = {k: v for k, v in stored_figs.items() if k not in _skip}
        if "store_c" in figures:
            p08_figs["store_c"] = figures["store_c"]
        p08.ALL[name] = (px, wx, None, hot, p08_figs)
        opt, inputs = real_build(name, seed)
        full_stored = p08.stored_for({k: v for k, v in stored_figs.items()}, None)
        entry = EntryConfig.from_mapping(full_stored)
        # Mirror coordinator.py:5527: cycling_cost comes from EntryConfig.compressor_cycling_cost.
        opt.config = replace(opt.config, cycling_cost=entry.compressor_cycling_cost)
        _assert_settings_effective(name, opt, full_stored)
        verified_rows.add(name)
        last_price[:] = [opt.config.start_price]
        return opt, inputs

    def settled_with_days(plant, believed, config, inputs, _days: int, ev: int, learn: bool):
        return real_settled(plant, believed, config, inputs, args.settle_days, ev, learn)

    def recording_optimize(self, *a, **kw):
        plan = real_optimize(self, *a, **kw)
        if active_loop[0]:
            k = min(step_k, 96 - len(ran_space))
            if k > 0:
                ran_space.extend(np.asarray(plan.power_schedule[:k], dtype=float).tolist())
                dhw = np.asarray(plan.dhw_power_schedule[:k], dtype=float) if self.model.params.dhw_enabled else np.zeros(k)
                ran_dhw.extend(dhw.tolist())
        return plan

    active_loop = [False]
    p08.build = build_row
    p08.settled = settled_with_days
    om.HeatPumpOptimizer.optimize = recording_optimize
    try:
        for name in names:
            hot = ROWS[name][2]
            for seed in map(int, args.seeds.split(",")):
                ran_space.clear()
                ran_dhw.clear()
                began = time.perf_counter()
                if args.loop:
                    active_loop[0] = True
                    try:
                        bill, missed, scale = p08.followed(name, seed, args.loop, every, 0)
                    finally:
                        active_loop[0] = False
                    assert len(ran_space) == 96, f"{name}_{seed}: recorded {len(ran_space)} steps != 96"
                    on = np.array([False, *tm.planned_draws_run(ran_space, ran_dhw if hot else None)])
                    starts = int(np.sum(on[1:] & ~on[:-1]))
                    elapsed = time.perf_counter() - began
                    print(
                        f"RESULT followed_{name}_{seed}={bill + starts * last_price[0]:.4f} "
                        f"base_score={bill:.4f} starts={starts} missed_hot_water={missed:.4f} "
                        f"loss_scale={scale:.4f} seconds={elapsed:.1f} every={every} settle_days={args.settle_days}",
                        flush=True,
                    )
                else:
                    opt, inputs = build_row(name, seed)
                    plan = opt.optimize(inputs=inputs)
                    elapsed = time.perf_counter() - began
                    print(
                        f"RESULT objective_{name}_{seed}={plan.objective_value:.4f} "
                        f"missed_hot_water={plan.dhw_breach_cost:.4f} seconds={elapsed:.1f}",
                        flush=True,
                    )
        print(f"SETTINGS_VERIFIED rows={len(verified_rows)} every={every} settle_days={args.settle_days}", flush=True)
    finally:
        p08.build = real_build
        p08.settled = real_settled
        om.HeatPumpOptimizer.optimize = real_optimize


if __name__ == "__main__":
    main()
