from __future__ import annotations
import asyncio as _asyncio
from dataclasses import replace as _dh_replace
from datetime import datetime, timedelta
import numpy as np
from homeassistant.util import dt as _dh_dt
from harness import FakeEntry, FakeHass, FakeState, Results, UTC, with_config
from heatpump_optimizer import away as _dh_away
from heatpump_optimizer import disinfection as _dh_dis
from heatpump_optimizer import dhw_planner as _lim_pl
from heatpump_optimizer import inputs as _lim_in
from heatpump_optimizer import legionella as _dh_leg_mod
from heatpump_optimizer.const import (
    CONF_DHW_DISINFECTION_MODE as _DH_MODE,
    CONF_DHW_DISINFECTION_SWITCH_ENTITY as _DH_ENTITY,
    DHW_LEGIONELLA_BOOST_MAX_HOURS,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _DhCoord
from heatpump_optimizer.freq_control import FREQ_MODE_CONTROL as _DH_CONTROL
from heatpump_optimizer.optimizer import (
    ForecastSeries,
    HeatPumpOptimizer,
    OptimizationConfig,
    SolveInputs,
    SolveLimits,
    REASON_LEGIONELLA as _DH_LEG,
    _legionella_block as _dh_block,
    classify_dhw_steps as _dh_classify,
)
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, dhw_step_target_c
from heatpump_optimizer import optimizer as _lim_om, thermal_model as _lim_tm, valve_store as _lim_vs
from heatpump_optimizer.valve_store import tank_charge_rate
from heatpump_optimizer.zone_groups import ZoneGroupSpec
R = Results("Feature modules: the dhw seam")
_DH_SWITCH = "switch.pump_disinfection"
_DH_CFG = {_DH_ENTITY: _DH_SWITCH, _DH_MODE: _DH_CONTROL}
_DH_BASE = {
    "tibber_token": "x",
    "weather_entity": "weather.home",
    "dhw_temp_entity": "sensor.tank",
    "dhw_tank_volume": 300.0,
    "dhw_setpoint": 52.0,
    "dhw_legionella_temperature": 60.0,
}
def _dh_coord(**over):
    """A coordinator on a plain fake bus, its last cycle eight days old."""
    coord = _DhCoord(FakeHass(), FakeEntry(data={**_DH_BASE, **over}))
    coord._legionella.last_cycle = _dh_dt.now() - timedelta(days=8)
    return coord
def _dh_without_probe(coord):
    with_config(coord, {"dhw_temp_entity": None})
    coord._legionella._config = coord._config
_dh_why = _dh_classify(
    np.array([0.0, 2.0, 2.0, 2.0, 0.0, 2.0]), np.zeros(6, dtype=bool), np.zeros(6), 2, 6,
)
def _dh_judge(unhonoured, held=False) -> tuple[_dh_leg_mod.LegionellaGuard, list]:
    coord = _dh_coord(**(_DH_CFG if unhonoured else {}))
    guard = coord._legionella
    for temp in (50.0, 52.0, 54.0):
        coord._current_action = {"dhw_reason": _DH_LEG}
        _asyncio.run(guard.async_track_cycle(temp))
        if unhonoured:
            guard.disinfect.on_attempts = _dh_dis.ON_ATTEMPTS_PER_BOOST
            guard.disinfect.reverted = True
        if held:
            guard.disinfect.memo = True
    if held:
        real_now = _dh_dt.now
        t0 = real_now()
        _dh_dt.now = lambda: t0 + timedelta(hours=DHW_LEGIONELLA_BOOST_MAX_HOURS + 0.1)
    coord._current_action = {"dhw_reason": "idle"}
    try:
        _asyncio.run(guard.async_track_cycle(54.0))
    finally:
        if held:
            _dh_dt.now = real_now
    issues = [i[1] for i in getattr(coord.hass, "issues", [])]
    return guard, issues
_dh_g, _dh_iss = _dh_judge(True)
_dh_g, _dh_iss = _dh_judge(False)
_dh_g, _dh_iss = _dh_judge(True, held=True)
def _dh_run(probe, steps, control=False, memo=True):
    """steps: (hours from t0, plan reason or 'credit', tank temp)."""
    coord = _dh_coord(**(_DH_CFG if control else {}))
    if not probe:
        _dh_without_probe(coord)
    guard = coord._legionella
    real_now = _dh_dt.now
    t0 = real_now()
    seen = []
    try:
        for hours, reason, temp in steps:
            _dh_dt.now = lambda h=hours: t0 + timedelta(hours=h)
            if reason == "credit":
                _asyncio.run(guard.async_track(temp))
                continue
            coord._current_action = {"dhw_reason": reason}
            _asyncio.run(guard.async_track_cycle(temp))
            if control and memo:
                guard.disinfect.memo = True
            seen.append((guard.boost_active, guard.attempt, guard.boost_peak))
    finally:
        _dh_dt.now = real_now
    issues = [i[1] for i in getattr(coord.hass, "issues", [])]
    return guard, seen, issues
_dh_first = [(0.0, _DH_LEG, 47.0)]
_dh_moved = [(0.25 * (i + 1), "idle", 48.0 + i) for i in range(4)]
_dh_g, _dh_seen, _ = _dh_run(True, _dh_first + _dh_moved, control=True)
_dh_g, _dh_seen, _dh_iss = _dh_run(
    True, _dh_first + _dh_moved + [(2.0, "credit", 65.0), (2.25, "idle", 55.0)],
    control=True,
)
_dh_g, _dh_seen, _ = _dh_run(False, _dh_first + _dh_moved)
_dh_g, _dh_seen, _ = _dh_run(True, _dh_first + [
    (1.0, "idle", 50.0), (2.0, "idle", 53.0),
    (DHW_LEGIONELLA_BOOST_MAX_HOURS + 0.1, "idle", 54.0),
], control=True)
_dh_g, _dh_seen, _ = _dh_run(True, _dh_first + _dh_moved, control=True, memo=False)
_dh_g, _dh_seen, _ = _dh_run(True, _dh_first + _dh_moved)
_aw_away = _dh_away.AwayState(active=True, target_temperature=16.0, dhw_min_temperature=20.0)
_aw_floors = {"dhw_min_temp", "dhw_idle_min_temp"}
_aw_p = ThermalParameters(dhw_min_temp=45.0, dhw_window_ready_energy={"x": (3.0, 9)}, dhw_ready_margin_c=2.0)
_aw_bands = {
    name: _dh_away.solve_bands(OptimizationConfig(), _aw_p, state)[1]
    for name, state in (("away", _aw_away), ("home", None), ("recovering", _dh_replace(_aw_away, recovery_active=True)))
}
_aw_base = dict(
    dhw_enabled=True, dhw_tank_volume=200.0, dhw_min_temp=45.0, dhw_setpoint=55.0,
    dhw_windows=[(6.0, 9.0), (17.0, 22.0)], dhw_daily_consumption=150.0, dhw_legionella_enabled=True,
)
_aw_valve = {"mixing_valve_mode": "smart_write", "cop_flow_carnot": True}  # as ``from_config`` sets it beside a valve
_aw_setups = {
    "separate tank, one zone": {},
    "separate tank, two zones": {"two_zone_enabled": True},
    "combi store": {**_aw_valve, "dhw_combi_tank_enabled": True, "combi_potable_volume_l": 40.0,
                    "buffer_tank_volume": 500.0},
    "wood tank with coil": {**_aw_valve, "two_zone_enabled": True, "wood_tank_configured": True,
                            "dhw_wood_coil_enabled": True, "buffer_tank_volume": 200.0, "wood_tank_volume": 500.0},
}
def _aw_plan(setup, state, tank=40.0, hours_since=48.0):
    """One production solve under ``state``'s bands; mild weather, so a combi
    store's space side asks for nothing. Returns (params, kWh, hottest tank)."""
    params, cfg, result = _aw_solve(setup, state, tank, hours_since)
    kwh = float(np.sum(result.dhw_power_schedule)) * cfg.dt_hours
    return params, kwh, float(max(result.dhw_temp_trajectory))
def _aw_solve(setup, state, tank=40.0, hours_since=48.0):
    cfg = OptimizationConfig()
    params = ThermalParameters(**_aw_base, **_aw_setups[setup])
    cfg_bands, dhw_bands = _dh_away.solve_bands(cfg, params, state)
    params, cfg = _dh_replace(params, **dhw_bands), _dh_replace(cfg, **cfg_bands)
    wood = {"wood_tank_temperature": 20.0} if params.wood_tank_configured else {}
    result = HeatPumpOptimizer(ThermalModel(params), cfg).optimize(inputs=SolveInputs(
        state=ThermalState(
            room_temperature=21.0, slab_temperature=23.0, dhw_temperature=tank,
            buffer_tank_temperature=tank if params.combi_tank_active else 35.0,
            outdoor_temperature=18.0, dhw_hours_since_legionella=hours_since, **wood),
        forecast=ForecastSeries(
            prices=np.full(96, 1.0), outdoor_temps=np.full(96, 18.0), wind_speeds=np.zeros(96),
            precipitation=np.zeros(96), solar_radiation=np.zeros(96)),
        start_time=datetime(2026, 1, 15, 6, 0)))
    return params, cfg, result
for _aw_name in _aw_setups:
    _aw_hp, _aw_home, _ = _aw_plan(_aw_name, None)
    _, _aw_kwh, _ = _aw_plan(_aw_name, _aw_away)
    R.check(
        f"#4437 ({_aw_name}): away, a 40 C tank over a 20 C away minimum plans no hot water",
        _aw_kwh < 1e-6, f"away {_aw_kwh:.3f} kWh",
    )
    R.check(
        f"#4437 null control ({_aw_name}): the same house at home plans hot water",
        _aw_home > 0.5 and _aw_hp.combi_tank_active == (_aw_name == "combi store")
        and _aw_hp.dhw_coil_active == (_aw_name == "wood tank with coil"),
        f"home {_aw_home:.3f} kWh",
    )
    _, _aw_cold, _aw_top = _aw_plan(_aw_name, _aw_away, tank=15.0)
    R.check(
        f"#4437 ({_aw_name}): away, a tank under the away minimum is still charged to it",
        _aw_cold > 0.0 and _aw_top >= 20.0, f"{_aw_cold:.3f} kWh to {_aw_top:.1f} C",
    )
    # Judged by the rule that credits a cycle: a combi store gives the house heat while it charges, so its published
    # peak stands a little under the temperature. The heat bought is both circuits', one of which may fill the store.
    _aw_days = [_aw_solve(_aw_name, state, hours_since=1000.0)[2] for state in (_aw_away, None)]
    _aw_top = float(max(_aw_days[0].dhw_temp_trajectory))
    _aw_sum = [float(np.sum(r.power_schedule) + np.sum(r.dhw_power_schedule)) / 4.0 for r in _aw_days]
    R.check(
        f"#4437 ({_aw_name}): away, a due legionella cycle reaches a temperature that credits it, on less energy than at home",
        _aw_top >= _aw_hp.dhw_legionella_temp - _dh_leg_mod.CREDIT_INSTANT_MARGIN_K and 0.0 < _aw_sum[0] < _aw_sum[1],
        f"{_aw_sum[0]:.3f} kWh to {_aw_top:.2f} C, at home {_aw_sum[1]:.3f} kWh",
    )
_, _, _lim_r = _aw_solve("combi store", None, hours_since=1000.0)
_lim_t, _lim_d = np.asarray(_lim_r.dhw_temp_trajectory), np.asarray(_lim_r.dhw_power_schedule)
_lim_up = [(k, round(float(_lim_t[k + 1]), 2)) for k in np.flatnonzero(_lim_d <= 1e-9)
           if _lim_t[k + 1] > max(55.0, _lim_t[k]) + 0.01]
def _lim_cold(limit, **house):
    """A cold day with a cheap night on a combi store at ``limit``: the kelvin-hours a day under the minimum room
    temperature, the hottest store and the hottest water the emitters ask for."""
    params = ThermalParameters(
        dhw_enabled=True, dhw_tank_volume=200.0, dhw_min_temp=33.0, dhw_setpoint=limit, dhw_windows=[(6.0, 9.0), (17.0, 22.0)],
        dhw_daily_consumption=150.0, max_electrical_power=6.0, heat_loss_coefficient=0.2, **_aw_setups["combi store"], **house)
    model, cfg = ThermalModel(params), OptimizationConfig()
    state = ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=40.0, buffer_tank_temperature=40.0, outdoor_temperature=-15.0,
                         dhw_hours_since_legionella=48.0)
    r = HeatPumpOptimizer(model, cfg).optimize(inputs=SolveInputs(
        state=state, forecast=ForecastSeries(
            prices=np.where(np.arange(96) < 32, 0.4, 2.2), outdoor_temps=np.full(96, -15.0), wind_speeds=np.zeros(96),
            precipitation=np.zeros(96), solar_radiation=np.zeros(96)),
        start_time=datetime(2026, 1, 15, 6, 0)))
    short = float(np.sum(np.maximum(0.0, cfg.min_temp - np.asarray(r.room_temp_trajectory[1:])))) * cfg.dt_hours
    return round(short, 3), round(max(r.buffer_temp_trajectory), 2), round(_lim_vs._valve_draw_circuits(model, state, -15.0, 0.0, 0.0)[0][1], 2)
_lim_small = {limit: _lim_cold(limit, emitter_design_delta_t=45.0) for limit in (40.0, 45.0, 50.0)}
_lim_groups = tuple(ZoneGroupSpec(group_id=g, label=g) for g in ("a", "b"))
_lim_cycle = dict(dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_combi_legionella_force=True)
def _lim_need_walks(two_zone, zones):
    """The hottest store on each of three walks of one plan of space heat, a combi store asked for 60 C at steps 12 to 15 alone: scalar, batch and
    with the hot water; and the steps the store ends over the 55 C limit without the request."""
    model = ThermalModel(ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "two_zone_enabled": two_zone, "max_electrical_power": 6.0, **zones}))
    state = ThermalState(room_temperature=21.0, slab_temperature=26.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, buffer_tank_temperature=54.0,
                         dhw_temperature=54.0, outdoor_temperature=8.0)
    power, need = np.full(24, 6.0), np.where((np.arange(24) >= 12) & (np.arange(24) < 16), 60.0, 0.0)
    got = []
    for asked in (need, None):
        sky = _lim_om.WeatherSeries(outdoor_temps=np.full(24, 8.0), store_need_c=asked)
        got.append([np.asarray(t) for t in (
            model.simulate_trajectory(state, power, sky, dt_hours=0.25)[4], model.simulate_trajectory_batch(state, power[None], sky, dt_hours=0.25)["buffer"][0],
            model.simulate_trajectory_with_dhw(state, power, 0.0 * power, sky, dt_hours=0.25, dhw_draw_rates=0.0 * power)[4])])
    return got
_lim_walks = [_lim_need_walks(*a) for a in ((False, {}), (True, {}), (True, {"zone_groups": _lim_groups}))]
def _lim_frost(outdoor=-8.0, prices=np.where(np.arange(96) < 32, 0.8, 1.6), off=None, limits=None, start=45.0, **house):
    """A day with a cycle due in a combi store at ``start``: the store's walk, the hot water missed as a price, the pump's two efficiencies at 57 C, the plan
    and the steps where the hot water asks for more than the user's limit."""
    model, n = ThermalModel(ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], **_lim_cycle, "max_electrical_power": 6.0, "heat_loss_coefficient": 0.2, **house})), 96
    opt = HeatPumpOptimizer(model, OptimizationConfig())
    r = opt.optimize(inputs=SolveInputs(
        state=ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=start, buffer_tank_temperature=start, outdoor_temperature=outdoor, dhw_hours_since_legionella=160.0),
        forecast=ForecastSeries(prices=prices, outdoor_temps=np.full(n, outdoor), wind_speeds=np.zeros(n), precipitation=np.zeros(n), solar_radiation=np.zeros(n)),
        limits=SolveLimits(off_steps=off, **(limits or {})), start_time=datetime(2026, 1, 15, 0, 0)))
    return (np.asarray(r.buffer_temp_trajectory)[1:], r.dhw_breach_cost, [model.marginal_cop(-8.0, side, 57.0, None) for side in ("dhw", "buffer")], r,
            np.flatnonzero(np.asarray(opt._dhw_requirement)[:n] > 55.0 + 1e-6))
_lim_f = _lim_frost()
_lim_f_kw = np.asarray(_lim_f[3].dhw_power_schedule)
for _lim_w_from in (50.0, 45.0):
    _lim_w = _lim_frost(prices=1.0 + 0.8 * np.sin(4 * np.pi * np.arange(96) / 96), start=_lim_w_from)
    R.check(
        f"a cycle that waits for a cheap spell on a day at -8 C starts its run-up in time: from {_lim_w_from:.0f} C the store meets what every step of it asks, reaches 60 C and holds it",
        _lim_w[1] < 1.0 and _lim_w[4].size > 6 and max(map(len, "".join("x" if t >= 59.5 else " " for t in _lim_w[0]).split()), default=0) >= 3,
        f"miss {_lim_w[1]:.0f}, asked at {_lim_w[4].tolist()}, {np.round(_lim_w[0], 1).tolist()}")
_lim_day = np.arange(96)
_lim_gap, _lim_shut = (_lim_day >= 42) & (_lim_day < 46), _lim_day % 3 == 2
_lim_gapped = _lim_frost(5.0, np.where((_lim_day == 40) | (_lim_day == 41), 0.1, 1.0), _lim_gap)
_lim_none = _lim_frost(5.0, np.ones(96), _lim_shut)
def _lim_broken(limits, off=None, outdoor=-8.0, **house):
    """What a combi store's day with a cycle due breaks, of what every published plan keeps: no hot water at a step where the mode, a pin or an off window allows
    none, no step over the pump's 6 kW, no store lifted over the limit at a step the cycle may not run at, and no such step called the cycle's; whether it is due
    in the plan, and the hot water, kWh."""
    walk, _miss, _cop, r, _asked = _lim_frost(outdoor=outdoor, off=off, limits=dict(limits), **house)
    hot, space, before = np.asarray(r.dhw_power_schedule), np.asarray(r.power_schedule), np.append(45.0, walk[:-1])
    none = np.full(96, bool(limits.get("dhw_blocked"))) | (np.nan_to_num(limits.get("dhw_pins", np.ones(96)), nan=1.0) < 0.5) | (np.zeros(96) if off is None else off).astype(bool)
    shut = none | (np.nan_to_num(limits.get("space_pins", np.zeros(96))) >= 0.5)
    broken = {"hot water where none may run": none & (hot > 1e-9), "over the pump": space + hot > 6.001, "store lifted over the limit": shut & (walk > np.maximum(55.0, before) + 0.02),
              "called the cycle": shut & (np.asarray(r.dhw_reasons) == _DH_LEG)}
    return {k: np.flatnonzero(v).tolist() for k, v in broken.items() if v.any()}, r.predictive_info["dhw_legionella_due"], round(float(hot.sum()) / 4, 1), round(float(walk.max()), 1)
def _lim_pinned(value, first, last):
    pins = np.full(96, np.nan)
    pins[first:last] = value
    return pins
_lim_kept = {
    "a mode that makes no hot water": _lim_broken({"dhw_blocked": True}),
    "hot water pinned off over the cycle": _lim_broken({"dhw_pins": _lim_pinned(0.0, 14, 32)}),
    "pinned off all day": _lim_broken({"dhw_pins": _lim_pinned(0.0, 0, 96)}),
    "heating pinned on over the cycle": _lim_broken({"space_pins": _lim_pinned(1.0, 14, 32)}),
    "an off window over it, two zones": _lim_broken({}, off=(_lim_day >= 8) & (_lim_day < 24), two_zone_enabled=True),
    "a pin and an off window, a least draw": _lim_broken({"dhw_pins": _lim_pinned(0.0, 30, 40)}, off=(_lim_day >= 16) & (_lim_day < 22), outdoor=2.0, min_electrical_power=2.0),
}
def _lim_sum(prices, off=None, pins=None, **house):
    """The most power a combi store's plan asks of a 6 kW pump in one step at -8 C with no cycle due, kW, and the hot water it moves, kWh."""
    model, n = ThermalModel(ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "dhw_legionella_enabled": False, "max_electrical_power": 6.0,
                                                 "heat_loss_coefficient": 0.2, **house})), 96
    r = HeatPumpOptimizer(model, OptimizationConfig()).optimize(inputs=SolveInputs(
        state=ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=45.0, buffer_tank_temperature=45.0, outdoor_temperature=-8.0, dhw_hours_since_legionella=48.0),
        forecast=ForecastSeries(prices=prices, outdoor_temps=np.full(n, -8.0), wind_speeds=np.zeros(n), precipitation=np.zeros(n), solar_radiation=np.zeros(n)),
        limits=SolveLimits(off_steps=off, space_pins=pins, dhw_pins=pins), start_time=datetime(2026, 1, 15, 0, 0)))
    space, dhw = np.asarray(r.power_schedule), np.asarray(r.dhw_power_schedule)
    return round(float((space + dhw).max()), 3), round(float(dhw.sum()) / 4, 1)
_lim_sums = {"flat price": _lim_sum(np.ones(96)), "both pinned on": _lim_sum(np.where(_lim_day < 32, 0.8, 1.6), pins=np.where((_lim_day >= 50) & (_lim_day < 56), 1.0, np.nan)),
             "a pump that cannot modulate": _lim_sum(np.where(_lim_day < 32, 0.8, 1.6), min_electrical_power=2.5),
             "a due cycle": (round(max(float((np.asarray(f[3].power_schedule) + np.asarray(f[3].dhw_power_schedule)).max()) for f in (_lim_gapped, _lim_none)), 3), 1.0)}
_lim_off = np.isin(np.arange(8), (3, 7))
def _lim_twins(kind, spread, outdoor, limit):
    """A combi store under eight steps at full power from a kelvin below ``limit``: its walk by the scalar step and by the batch."""
    model = ThermalModel(ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "dhw_setpoint": limit, "dhw_min_temp": 30.0},
                                           two_zone_enabled=kind == "two zones", emitter_design_delta_t=spread, max_electrical_power=6.0,
                                           zone_groups=_lim_groups if kind == "two groups" else (),
                                           heat_loss_coefficient=0.2))
    state = ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=limit - 1.0,
                         buffer_tank_temperature=limit - 1.0, outdoor_temperature=outdoor)
    plan, weather = np.full(8, 6.0), _lim_om.WeatherSeries(outdoor_temps=np.full(8, outdoor))
    walk = model.simulate_trajectory(state, plan, weather, dt_hours=0.25)[4]
    return walk.tolist(), model.simulate_trajectory_batch(state, np.stack([plan, 0.0 * plan]), weather, dt_hours=0.25)["buffer"][0].tolist()
_lim_tw = {k: _lim_twins(*k) for kind, limit in (("one zone", 45.0), ("two zones", 36.0), ("two groups", 36.0))
           for k in ((kind, 45.0, -15.0, limit), (kind, 15.0, 0.0, limit))}
def _lim_refused(prices, limit=55.0, tap=40.0, **over):
    """A combi store at ``limit``, no cycle due: the heat the published plan pays for and the store refuses, kWh, read
    off its own walk, the hottest store, the steps walked, the kelvin-hours a day the store is short of ``tap`` in a window and the readings in a row at 59.5 C or more."""
    params = ThermalParameters(
        dhw_enabled=True, dhw_tank_volume=200.0, dhw_min_temp=tap, dhw_setpoint=limit, dhw_windows=[(6.0, 9.0), (17.0, 22.0)],
        dhw_daily_consumption=150.0, max_electrical_power=6.0, heat_loss_coefficient=0.2, **_aw_setups["combi store"], **over)
    model, walks, refused = ThermalModel(params), [], []
    walk, clamp = model.simulate_trajectory_with_dhw, _lim_vs.tank_charge_rate
    model.simulate_trajectory_with_dhw = lambda **k: (walks.append(k), walk(**k))[1]
    since = 160.0 if over else 48.0
    r = HeatPumpOptimizer(model, OptimizationConfig()).optimize(inputs=SolveInputs(
        state=ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=45.0, buffer_tank_temperature=45.0, outdoor_temperature=0.0,
                           dhw_hours_since_legionella=since),
        forecast=ForecastSeries(
            prices=prices, outdoor_temps=np.zeros(96), wind_speeds=np.zeros(96),
            precipitation=np.zeros(96), solar_radiation=np.zeros(96)),
        start_time=datetime(2026, 1, 15, 6, 0)))
    shipped = next(k for k in reversed(walks) if np.array_equal(np.round(k["space_power_schedule"], 6), np.round(r.power_schedule, 6))
                   and np.array_equal(np.round(k["dhw_power_schedule"], 6), np.round(r.dhw_power_schedule, 6)))
    _lim_vs.tank_charge_rate = lambda *a: (lambda got: (refused.append(float(got[1]) * a[5]), got)[1])(clamp(*a))
    try:
        walk(**{k: v for k, v in shipped.items() if k != "end_state"})
    finally:
        _lim_vs.tank_charge_rate = clamp
    hour = (6.0 + np.arange(1, 97) / 4) % 24
    asked = ((hour > 6.0) & (hour <= 9.0)) | ((hour > 17.0) & (hour <= 22.0))
    asked[:12] = False  # the window the day begins in: the store starts it at 45 C
    short = float(np.sum(np.maximum(0.0, params.dhw_store.store_temp_for_tap(tap) - np.asarray(r.buffer_temp_trajectory[1:]))[asked])) / 4
    held = max(map(len, "".join("x" if t >= 59.5 else " " for t in r.buffer_temp_trajectory[1:]).split()), default=0)
    return sum(refused), max(r.buffer_temp_trajectory), len(refused), short, held
_lim_flat = _lim_refused(np.ones(96))
_lim_tap = _lim_refused(np.where(np.arange(96) < 32, 0.4, 2.2), 50.0, 45.0)
R.check(
    "a combi store whose limit of 50 C lies under the 51.2 C that 45 C at the tap takes is charged to that and no further, and serves every window",
    51.1 < _lim_tap[1] <= 51.23 and _lim_tap[3] < 0.05, f"store to {_lim_tap[1]:.2f} C, {_lim_tap[3]:.2f} K*h a day short",
)
def _lim_everyday(limit, tap, **over):
    """The store's everyday limit and rating, the pump's stop from the space side and in store, and the set-point written on an ordinary step and a cycle's."""
    p = ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "dhw_setpoint": limit, "dhw_min_temp": tap, "dhw_legionella_enabled": False, **over})
    target = [dhw_step_target_c(p, cycle) for cycle in (False, True)]
    return tuple(round(float(x), 2) for x in (p.dhw_store.charge_max_temp, p.dhw_store.rating_max_temp, p.pump_heat_stop_c(30.0) or 0.0, p.buffer_store_max_c, *target))
_lim_days = [_lim_everyday(*a, **k) for a, k in (
    ((50.0, 45.0), {}), ((50.0, 45.0), _lim_cycle), ((55.0, 45.0), {}), ((50.0, 45.0), {"pump_max_outlet_c": 50.5}),
    ((50.0, 60.0), {"combi_dhw_effectiveness": 0.6}), ((50.0, 45.0), {"dhw_combi_tank_enabled": False}))]
R.check(
    "without a cycle a combi store stops, and the pump is asked to stop, at the user's limit or at what the tap minimum takes of the store where that is "
    "higher, never above 70 C or the pump's outlet; a cycle keeps its own temperature; null: a separate tank keeps the user's limit",
    _lim_days == [(51.18, 51.18, 51.18, 51.18, 51.18, 51.18), (51.18, 60.0, 51.18, 51.18, 51.18, 60.0), (55.0,) * 6,
                  (51.18, 51.18, 50.5, 50.5, 51.18, 51.18), (70.0,) * 6, (50.0, 50.0, 0.0, 70.0, 50.0, 50.0)], repr(_lim_days),
)
_lim_ripe = _lim_refused(np.ones(96), 50.0, 45.0, dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_combi_legionella_force=True)
R.check(
    "a disinfection cycle that comes due takes a combi store with a limit of 50 C to 60 C and holds it there for the 20 minutes that credit it, while the heating draws on it",
    59.9 < _lim_ripe[1] < 60.05 and _lim_ripe[4] >= 3 and _lim_tap[4] == 0, f"store to {_lim_ripe[1]:.2f} C, {_lim_ripe[4]} readings in a row at 59.5 C",
)
_lim_ripe55 = _lim_refused(np.ones(96), 55.0, 45.0, dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_combi_legionella_force=True)
R.check(
    "so does one that comes due in a combi store with a limit of 55 C, where the readiness before a window is capped under that limit",
    59.9 < _lim_ripe55[1] < 60.05 and _lim_ripe55[4] >= 3 and _lim_flat[4] == 0, f"store to {_lim_ripe55[1]:.2f} C, {_lim_ripe55[4]} readings in a row at 59.5 C",
)
def _lim_written(limit, tap, disinfection=None, step=1.0, high=None, **over):
    """What an entity of ``step`` degrees is written on an ordinary step and on a cycle's."""
    p = ThermalParameters(**{**_aw_base, **_aw_setups["combi store"], "dhw_setpoint": limit, "dhw_min_temp": tap, "dhw_combi_legionella_force": True,
                             "dhw_legionella_enabled": disinfection is not None, "dhw_legionella_temp": disinfection or 60.0, **over})
    grid = _lim_in.SetpointGrid("°C", step, None, high)
    return tuple(dhw_step_target_c(p, cycle, grid) for cycle in (False, True))
_lim_wrote = {
    "the tap takes 51.2": [_lim_written(50.0, 45.0, step=s) for s in (0.5, 1.0, 5.0)],
    "the entity ends at 52": [_lim_written(50.0, 45.0, step=s, high=52.0) for s in (1.0, 5.0)],
    "the limit is higher": [_lim_written(57.0, 45.0, step=s) for s in (0.5, 5.0)],
    "a cycle under the tap's need": [_lim_written(50.0, 50.0, 55.0, step=s) for s in (1.0, 5.0)],
    "a cycle over it": [_lim_written(50.0, 45.0, 60.0), _lim_written(50.0, 45.0, 58.0, step=5.0)],
    "a tank of its own": [_lim_written(52.0, 45.0, step=5.0, dhw_combi_tank_enabled=False)],
}
R.check(
    "where the tap takes more of a combi store than the user's limit the written set-point is that need rounded up onto the entity's step, inside its range, "
    "and a cycle never writes less than an ordinary step; null: the user's own limit is rounded down",
    _lim_wrote == {"the tap takes 51.2": [(51.5, 51.5), (52.0, 52.0), (55.0, 55.0)], "the entity ends at 52": [(52.0, 52.0), (50.0, 50.0)],
                   "the limit is higher": [(57.0, 57.0), (55.0, 55.0)], "a cycle under the tap's need": [(58.0, 58.0), (60.0, 60.0)],
                   "a cycle over it": [(52.0, 60.0), (55.0, 55.0)], "a tank of its own": [(50.0, 50.0)]}, repr(_lim_wrote),
)
import sys as _z
_z.exit(R.close('slice'))
