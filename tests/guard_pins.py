#!/usr/bin/env python3
"""Pins #805 survivors that do not live in coordinator.py.

The judge-corrected sample left ten consequential mutants. #806 and #807
already kill the two sensor None-returns and the NaN price-shape admission.
#877 pinned the four that need neither coordinator.py nor optimizer.py.
These two are the optimizer residuals: the legionella run-up break (M04)
and the pinned-guess lower clamp (M11). The coordinator residual stays.

    PYTHONPATH=tests/hastub python3 tests/guard_pins.py
"""
from __future__ import annotations

from types import SimpleNamespace
from unittest import mock

import asyncio
import contextlib
import dataclasses
import logging
import math
import sys
import warnings
from datetime import datetime, timedelta, timezone

import numpy as np

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import heatpump_optimizer.legionella as legionella_mod
from harness import FakeEntry, FakeHass, FakeState, Results, UTC
from heatpump_optimizer.dhw_learning import DhwProfileLearner
from heatpump_optimizer.optimizer import _Horizon
from heatpump_optimizer.thermal_model import ThermalState
from heatpump_optimizer.disinfection import DisinfectionSwitch
from heatpump_optimizer.legionella import LegionellaGuard
from heatpump_optimizer.dhw_planner import DhwPlanner
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.price_model import PriceShapeModel
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
from heatpump_optimizer import grid_fee as grid_fee_mod
from heatpump_optimizer import price_model as price_model_mod
from heatpump_optimizer import tariff as tariff_mod
from heatpump_optimizer import sysid as sysid_mod
from heatpump_optimizer import topology
from heatpump_optimizer.mixing_valve import THROTTLING_MODES as _sidA2_THROTTLING
from heatpump_optimizer.wood_fuel import wood_slots_to_kw
from homeassistant.util import dt as dt_util


def _owned_params(params):
    """A test owner of ``params``, as the coordinator's ``_publish_params`` owns
    its own: the learner reads through ``params`` and publishes a new snapshot."""
    from dataclasses import replace as _replace
    box = [params]

    def publish(**fields):
        box[0] = _replace(box[0], **fields)

    return {"params": lambda: box[0], "publish": publish}


class _Learner(DhwProfileLearner):
    """The learner, with persistence stubbed so a cooling fold is visible."""

    def __init__(self) -> None:
        super().__init__(
            FakeHass(),
            "guard-pins",
            **_owned_params(ThermalParameters()),
            frozen=lambda *_, **_kw: None,
            heating_active=lambda: False,
            external_heat_active=lambda: False,
        )

    async def async_save_profile(self) -> None:
        return None


def _idle_cooling_learned() -> bool:
    # Aware, as the dt_util.now() production stores as the previous sample
    # time: a naive one is read as UTC against a clock in the configured
    # zone, and under Asia/Tokyo the interval came out negative.
    now = datetime(2026, 1, 5, 12, 0, 0, tzinfo=timezone.utc)
    dt_util.freeze(now)
    try:
        learner = _Learner()
        learner.last_temp_sample = 55.0
        learner.last_sample_time = now - timedelta(hours=1)
        learner.heating_since_sample = False
        before = learner.cooling_samples
        asyncio.run(learner.async_learn_dynamics(53.0))
        return learner.cooling_samples > before
    finally:
        dt_util.freeze(None)


def _coil_caption_present() -> bool:
    setup = topology.describe_setup(
        {
            "upper_floor_thermal_mass": 2.0,
            "mixing_valve_mode": "manual",
            "wood_tank_top_entity": "sensor.wood_top",
            "dhw_tank_volume": 200.0,
            "dhw_wood_coil_enabled": True,
        }
    )
    return "refilled through a coil in the wood tank" in topology.render_text_summary(
        setup
    )


def _aware_slot_on_naive_stamps() -> bool:
    stamps = [datetime(2026, 1, 1, hour) for hour in range(4)]
    start = datetime(2026, 1, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 1, 1, 3, tzinfo=timezone.utc)
    try:
        kw = wood_slots_to_kw(
            [{"start": start.isoformat(), "end": end.isoformat(), "liters": 50.0}],
            stamps,
            1.0,
            "birch",
            "packed",
            75.0,
        )
    except TypeError:
        return False
    return kw[0] == 0.0 and kw[1] > 0.0 and kw[2] > 0.0 and kw[3] == 0.0


def _spike_rail_holds() -> bool:
    """A 10-to-1 day is a data-error spike; the rail must flatten it.

    After the profile is re-normalised to mean 1, a rail of 3 leaves the
    peak/floor near 4; doubling the rail leaves it near 8. Five sits
    between those and does not name the constant.
    """
    model = PriceShapeModel()
    if not model.observe_day(datetime(2026, 1, 5), [1.0] * 23 + [10.0]):
        return False
    peak, floor = max(model.shapes[0]), min(model.shapes[0])
    return floor > 0.0 and peak / floor < 5.0


def _runup_stops_at_the_ordinary_floor() -> bool:
    """M04: ``if need <= floor_temps[m]: break`` must fire.

    A high ordinary floor is already the heat the plan owes. Continuing
    the walk writes earlier run-up floors below that, including negatives.
    """
    params = ThermalParameters()
    opt = HeatPumpOptimizer(
        ThermalModel(params),
        OptimizationConfig(
            horizon_hours=6,
            time_step_minutes=60,
            target_temp=21.0,
            min_temp=18.0,
            max_temp=24.0,
        ),
    )
    n_steps = 12
    floor_temps = np.full(n_steps, 50.0)
    plan = DhwPlanner(opt.model, opt.config)._dhw_legionella_ceilings(
        _Horizon(
            initial_state=ThermalState(room_temperature=21.0),
            prices=np.zeros(n_steps), outdoor_temps=np.zeros(n_steps),
            wind_speeds=np.zeros(n_steps), precipitation=np.zeros(n_steps),
            solar_radiation=np.zeros(n_steps), start_time=None,
            n_steps=n_steps, dt=1.0, comfort_targets=np.full(n_steps, 21.0),
            temp_min_bounds=np.full(n_steps, 17.0),
            temp_max_bounds=np.full(n_steps, 23.0),
            step_hours=np.arange(n_steps) * 1.0,
            solar_gains=np.zeros(n_steps),
            heat_loss_factors=np.ones(n_steps), forecast={}, t_start=0.0,
        ),
        params=params,
        draw_rates=np.zeros(n_steps),
        floor_temps=floor_temps,
        p_dhw_run=3.0,
        legionella_due=True,
        legionella_hour=11.0,
        legionella_step=10,
    )
    at_or_below = [
        i
        for i, value in enumerate(plan.runup_temps)
        if value != 0.0 and value <= float(floor_temps[i])
    ]
    return len(at_or_below) == 1


def _space_scope_caps_pins() -> dict[str, bool]:
    """R11-OUTSIDE-HONEST-STARTS-RUNS: ``_space_scope`` bounds space heating by
    the horizon's space caps, and by a total cap less the hot water beside it.

    Each guard is driven with its cap set and the other unset; the uncapped
    scope is the null control, the plain ``p_max - dhw`` headroom.
    """
    from heatpump_optimizer.optimizer import _space_scope

    n = 4
    opt = HeatPumpOptimizer(
        ThermalModel(ThermalParameters()),
        OptimizationConfig(
            horizon_hours=n, time_step_minutes=60, target_temp=21.0,
            min_temp=18.0, max_temp=24.0,
        ),
    )
    p_max = opt.model.params.max_electrical_power
    dhw = np.array([0.0, 1.0, 0.0, 0.0])
    cap = np.array([p_max, 2.0, 0.5, p_max + 4.0])
    zero = np.zeros(n)

    def headroom(caps, extra) -> list[float]:
        h = _Horizon(
            initial_state=ThermalState(room_temperature=21.0),
            prices=zero, outdoor_temps=zero, wind_speeds=zero,
            precipitation=zero, solar_radiation=zero, start_time=None,
            n_steps=n, dt=1.0, comfort_targets=np.full(n, 21.0),
            temp_min_bounds=np.full(n, 17.0), temp_max_bounds=np.full(n, 23.0),
            step_hours=np.arange(n) * 1.0, solar_gains=zero,
            heat_loss_factors=np.ones(n), forecast={}, t_start=0.0,
            power_caps=caps, power_caps_extra=extra,
        )
        got, scope = _space_scope(
            opt, h, None, dhw, p_max, lambda *a, **k: 0.0, lambda *a, **k: zero)
        return got.tolist() if [b[1] for b in scope[0]] == got.tolist() else []

    plain = (p_max - dhw).tolist()
    return {
        "uncapped headroom is p_max less the hot water (null control)":
            headroom(None, None) == plain,
        "a space cap bounds the scope's headroom":
            headroom(cap, None) == np.minimum(plain, cap).tolist(),
        "a total cap bounds it less the hot water beside it":
            headroom(None, cap) == np.minimum(plain, cap - dhw).tolist(),
    }


def _pinned_guess_respects_the_lower_bound() -> bool:
    """M11: ``min(max(out[i], low), high)`` must keep a warm start above low."""
    out = HeatPumpOptimizer._seed_pinned_guess(
        np.array([0.0, 10.0]),
        [(1.5, 4.0), (1.5, 4.0)],
    )
    return bool(out[0] == 1.5 and out[1] == 4.0)


def _draw_folded_only_without_external_heat() -> bool:
    """D3-s3-04: a positive draw is folded, except while external heat runs.

    ``async_fold_draw_stats`` skips an interval outright while external heat
    (a wood burn) drives the tank, and otherwise folds the energy beyond
    standby into the open occurrence. Both arms are pinned: forcing the
    ``_external_heat_active()`` guard off folds the wood-driven drop, and
    forcing it on folds nothing ever -- and no gate check saw either.
    """
    folded = []
    for external in (True, False):
        params = ThermalParameters()
        params.dhw_enabled = True
        learner = DhwProfileLearner(
            FakeHass(),
            "guard-pins-draws",
            **_owned_params(params),
            frozen=lambda *_, **_kw: None,
            heating_active=lambda: False,
            external_heat_active=lambda external=external: external,
        )

        async def _no_save() -> None:
            return None

        learner.async_save_draws = _no_save
        learner.cooling_rate = 0.3
        # 07:00 lies in the stock morning window; a 2 °C drop in 15 min at
        # 55 °C is well beyond standby.
        now = datetime(2026, 1, 15, 7, 0, tzinfo=timezone.utc)
        asyncio.run(learner.async_fold_draw_stats(now, 55.0, 2.0, 0.25))
        folded.append(learner.draw_stats._open_kwh)
    return bool(folded[0] == 0.0 and folded[1] > 0.0)


def _ceiling_notice_is_deduplicated() -> bool:
    """D3-01: an unchanged ceiling signature must not re-raise the notice.

    ``check_ceiling`` raises ``dhw_legionella_above_setpoint`` only when the
    (legionella, setpoint, interval) signature changes. Without the
    ``if signature == self.ceiling_notice`` guard, ``create_issue`` runs on
    every coordinator tick and a notice the user dismissed comes straight
    back.
    """
    params = ThermalParameters()
    params.dhw_enabled = True
    params.dhw_legionella_enabled = True
    params.dhw_setpoint = 52.0  # non-stock, so legionella 60 > setpoint is active
    guard = LegionellaGuard(
        FakeHass(),
        "guard-pins-ceiling",
        lambda: params,
        {},
        action=lambda: {},
        disinfect=DisinfectionSwitch({}, lambda *a, **k: None, lambda e: None),
        dhw_blocked=lambda: False,
    )
    calls: list[int] = []
    ir = legionella_mod.ir  # the registry ``issues.set_issue`` writes
    original = ir.async_create_issue
    ir.async_create_issue = lambda *a, **k: calls.append(1)
    try:
        guard.check_ceiling()
        guard.check_ceiling()
    finally:
        ir.async_create_issue = original
    return len(calls) == 1


def _write_failed_notice_is_memoised() -> bool:
    """D3-s3-05: the write-failed notice is raised once and cleared once.

    ``_drive_switch`` compares ``switch.failed`` with its memo
    (``write_failed_notice``) and returns while they agree, so a healthy
    cycle issues no Repairs call at all. Without the guard every healthy
    cycle deletes the issue and every failing one re-creates it -- a notice
    the user dismissed comes straight back; forcing it on never raises it.
    """
    guard = LegionellaGuard(
        FakeHass(),
        "guard-pins-write-failed",
        lambda _p=ThermalParameters(): _p,
        {},
        action=lambda: {},
        disinfect=DisinfectionSwitch({}, lambda *a, **k: None, lambda e: None),
        dhw_blocked=lambda: False,
    )

    async def _no_save() -> None:
        return None

    guard.async_save = _no_save
    calls: list[str] = []
    ir = legionella_mod.ir  # the registry ``issues.set_issue`` writes
    original = ir.async_create_issue, ir.async_delete_issue
    ir.async_create_issue = lambda *a, **k: calls.append(f"create {a[2]}")
    ir.async_delete_issue = lambda hass, dom, iid: calls.append(f"delete {iid}")
    try:
        # Observe mode, nothing owned: release writes nothing, so the
        # switch's sticky ``failed`` flag is what each cycle reports.
        for failed in (False, False, True, True, True, False, False):
            guard.disinfect.failed = failed
            guard.disinfect.failed_entity = "switch.disinfect" if failed else None
            asyncio.run(guard._drive_switch(False))
    finally:
        ir.async_create_issue, ir.async_delete_issue = original
    return calls == [
        "create dhw_disinfection_write_failed",
        "delete dhw_disinfection_write_failed",
    ]


def _gchv_night_mode_pins() -> dict[str, bool]:
    """#1913: kill the GCHV night-mode sites ``--pin-killed`` skip-budgeted.

    ``tests/features.py`` already holds these checks; this copy is the cheap
    driver the pin lane can finish. CI's measure step killed one site with
    features.py and left 53 as SKIP-BUDGET; mutation-autofix then printed
    skip-no-measurement.
    """
    from types import SimpleNamespace as NS
    from itertools import count

    from heatpump_optimizer import const, modbus_prefill, pump_arbiter, quiet_windows

    flag = "binary_sensor.hp_night_mode_frequency_reduction_active"
    start_h = "number.hp_night_mode_start_hour"
    start_m = "number.hp_night_mode_start_minute"
    end_h = "number.hp_night_mode_end_hour"
    end_m = "number.hp_night_mode_end_minute"
    numbers = (start_h, start_m, end_h, end_m)
    limited = const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY
    silent = const.CONF_QUIET_SILENT_WINDOWS
    off = const.CONF_QUIET_OFF_WINDOWS
    frac = const.CONF_SILENT_MODE_FRACTION
    states = {
        flag: FakeState("off"),
        start_h: FakeState("21", attributes={"min": 0, "max": 23}),
        start_m: FakeState("0", attributes={"min": 0, "max": 59}),
        end_h: FakeState("5", attributes={"min": 0, "max": 23}),
        end_m: FakeState("0", attributes={"min": 0, "max": 59}),
    }
    cfg = {limited: flag, silent: "22:00-06:00", frac: 0.7}
    get = lambda mapping: (lambda eid: mapping.get(eid))
    eve = datetime(2026, 1, 15, 20, 0, tzinfo=timezone.utc)
    at_start = datetime(2026, 1, 15, 22, 0, tzinfo=timezone.utc)
    at_end = datetime(2026, 1, 16, 6, 0, tzinfo=timezone.utc)
    ids = count()

    def capped(arr, p_max=5.0):
        if arr is None:
            return []
        return [i for i, v in enumerate(arr) if float(v) < p_max - 1e-9]

    class Coord:
        def __init__(self, silent_spec="22:00-06:00", off_spec="", duty="control"):
            self.hass = FakeHass({
                "select.pump_mode": FakeState(
                    "Heat + DHW",
                    attributes={"options": ["Off", "Cool + DHW", "Heat + DHW"]},
                ),
                "number.dhw_set": FakeState("53", attributes={"min": 40, "max": 63}),
                "number.water_set": FakeState("53", attributes={"min": 25, "max": 63}),
            })
            self._config = {
                "pump_duty_mode": duty,
                "heat_pump_mode_entity": "select.pump_mode",
                "dhw_setpoint_entity": "number.dhw_set",
                "space_setpoint_entity": "number.water_set",
                "space_setpoint_unit": "flow",
                limited: flag,
                silent: silent_spec,
                off: off_spec,
            }
            self._mode = const.MODE_AUTO
            self.stale = False
            # The real coordinator carries its entry; duty_switch keys its store on it.
            self.entry = SimpleNamespace(entry_id="guard_pins")
            self._current_action = {"mode": "eco"}
            t0 = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)
            self._optimization_result = NS(
                timestamps=[t0 + timedelta(minutes=15 * i) for i in range(4)],
                power_schedule=[0.0, 0.0, 0.0, 0.0],
                dhw_power_schedule=[0.0, 0.0, 0.0, 0.0],
                optimal_setpoints=[21.0, 21.0, 21.0, 21.0],
            )
            self._thermal_model = NS(
                params=NS(min_electrical_power=0.4),
                curve_flow_temp=lambda _o: 34.2,
            )
            self._thermal_params = NS(dhw_setpoint=48.0, dhw_max_temp=48.0)
            self._current_state = NS(outdoor_temperature=2.0)
            self.entry = FakeEntry(entry_id=f"gp{next(ids)}")
            self.hass.states.set(flag, FakeState("off"))
            for eid, st in states.items():
                if eid != flag:
                    self.hass.states.set(
                        eid, FakeState(st.state, attributes=dict(st.attributes)),
                    )

        @property
        def effective_config(self):
            return self._config

        @property
        def thermal_params(self):
            return self._thermal_params

        def arbiter_inputs(self):
            return pump_arbiter.ArbiterInputs(
                hass=self.hass,
                config=self._config,
                mode=self._mode,
                plan=self._optimization_result,
                plan_stale=self.stale,
                entry_released=False,
                state=self._current_state,
                thermal=self._thermal_model,
                params=self._thermal_params,
                action=self._current_action,
                measured_power_kw=None,
                disinfecting=False,
            )

        async def async_set_mode(self, mode):
            self._mode = mode

        def device(self, entity, value):
            self.hass.states.get(entity).state = value

        def night_writes(self):
            out = []
            for domain, service, data in self.hass.services.calls:
                entity = (data or {}).get("entity_id") or ""
                if entity in numbers:
                    out.append((entity, (data or {}).get("value")))
            return out

    def run(coord, minutes=0, *, t0=None):
        when = t0 or datetime(2026, 1, 10, 6, 0, tzinfo=UTC)
        asyncio.run(pump_arbiter.apply(coord, when + timedelta(minutes=minutes)))

    one = quiet_windows.compose(
        None, cfg, get(states), eve, 96, 0.25, 5.0,
    )
    two = quiet_windows.compose(
        None, {**cfg, silent: "12:00-13:00,22:00-06:00"}, get(states),
        eve, 96, 0.25, 5.0,
    )
    two_caps = capped(two.caps)
    on = Coord()
    run(on, 0)
    first = on.night_writes()
    for eid, val in first:
        on.device(eid, str(val))
    on.hass.services.calls.clear()
    run(on, 1)
    off_only = Coord(silent_spec="", off_spec="09:00-09:30")
    run(off_only, 0)
    mode_off = Coord()
    mode_off._mode = const.MODE_OFF
    run(mode_off, 0)
    unset = Coord(silent_spec="", off_spec="")
    run(unset, 0)
    day = Coord()
    t0 = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)
    asyncio.run(pump_arbiter.apply(day, t0 + timedelta(hours=4)))
    day_writes = day.night_writes()
    hold = Coord()
    run(hold, 0)
    for eid, val in hold.night_writes():
        hold.device(eid, str(val))
    hold.device(start_h, "21")
    hold.hass.services.calls.clear()
    asyncio.run(pump_arbiter.apply(hold, t0 + timedelta(seconds=5)))
    inside_grace = hold.night_writes()
    asyncio.run(pump_arbiter.apply(hold, t0 + timedelta(seconds=60)))
    past_grace = hold.night_writes()
    gone = Coord()
    gone.hass.states._states.pop(start_h, None)
    restored_bool = pump_arbiter._writable("night_start_hour", True)
    restored_int = pump_arbiter._writable("night_start_hour", 22)
    wrap = quiet_windows.next_gchv_window(at_start, "22:00-06:00")
    after = quiet_windows.next_gchv_window(at_end, "22:00-06:00")
    ids_hp = modbus_prefill.night_mode_write_ids("hp")
    zero = Coord(silent_spec="10:00-10:00")
    run(zero, 0)
    garbage = Coord(silent_spec="not-a-window")
    run(garbage, 0)
    frac_obs = Coord()
    frac_obs.device(start_h, "22.4")
    return {
        "prefix": (
            modbus_prefill.package_prefix(flag) == "hp"
            and modbus_prefill.package_prefix("binary_sensor.gchv_night") is None
            and modbus_prefill.package_prefix("switch.hp_night_mode") is None
            and modbus_prefill.package_prefix(None) is None
            and modbus_prefill.package_prefix("binary_sensor._night_mode_frequency_reduction_active") is None
        ),
        "ids": ids_hp == {
            "start_hour": start_h, "start_minute": start_m,
            "end_hour": end_h, "end_minute": end_m,
        },
        "ready": (
            quiet_windows.gchv_schedule_ready(cfg, get(states)) is True
            and quiet_windows.gchv_schedule_ready(cfg, get({flag: FakeState("off")})) is False
            and quiet_windows.gchv_schedule_ready(
                {limited: "binary_sensor.gchv_night", silent: "22:00-06:00"},
                get(states),
            ) is False
            and quiet_windows.gchv_schedule_ready(cfg, None) is False
        ),
        "fits": (
            quiet_windows.gchv_fits_pump("22:00-06:00") is True
            and quiet_windows.gchv_fits_pump("12:00-13:00,22:00-06:00") is False
            and quiet_windows.gchv_fits_pump("weekdays 22:00-06:00") is False
        ),
        "next": (
            wrap == (22.0, 6.0)
            and after == (22.0, 6.0)
            and quiet_windows.next_gchv_window(eve, None) is None
        ),
        "one_window": (
            one.caps is not None
            and capped(one.caps) == list(range(8, 40))
            and one.silent_dropped is False
        ),
        "two_windows": (
            two.silent_dropped is True
            and two_caps == list(range(8, 40))
            and 64 not in two_caps
        ),
        "writes": (
            (start_h, 22) in first
            and (start_m, 0) in first
            and (end_h, 6) in first
            and (end_m, 0) in first
            and len(first) == 4
            and on.night_writes() == []
        ),
        "off_d1": off_only.night_writes() == [],
        "optimizer_off": mode_off.night_writes() == [],
        "unset": unset.night_writes() == [],
        "daytime": (
            (start_h, 10) not in day_writes
            and not any(v == 10 for _, v in day_writes)
            and (start_h, 22) in day_writes
            and (end_h, 6) in day_writes
        ),
        "hold": inside_grace == [] and (start_h, 22) in past_grace,
        "observed_none": pump_arbiter._observed(
            gone.arbiter_inputs(), "night_start_hour",
        ) is None,
        "writable": restored_int is True and restored_bool is False,
        "unenforceable": (
            quiet_windows.silent_unenforceable(cfg, get(states)) is False
            and quiet_windows.silent_unenforceable(
                {**cfg, silent: "12:00-13:00,22:00-06:00"}, get(states),
            ) is True
            and quiet_windows.silent_unenforceable({silent: ""}, get(states)) is False
            and quiet_windows.silent_unenforceable(
                {limited: "switch.pump_night_mode", silent: "22:00-06:00"},
                get(states),
            ) is False
        ),
        "domain": modbus_prefill.package_prefix(
            "switch.hp_night_mode_frequency_reduction_active",
        ) is None,
        "suffix": modbus_prefill.package_prefix(
            "binary_sensor.hp_" + ("x" * 50) + "_nope",
        ) is None,
        "mode_slot": pump_arbiter._slot_entity(on._config, "mode") == "select.pump_mode",
        "differs_none": pump_arbiter._differs("night_start_hour", None, 22) is False,
        "differs_frac": pump_arbiter._differs("night_start_hour", 21.8, 22) is True,
        "observed_int": isinstance(
            pump_arbiter._observed(on.arbiter_inputs(), "night_start_hour"), int,
        ),
        "write_ints": bool(first) and all(type(v) is int for _, v in first),
        "zero_window": zero.night_writes() == [],
        "garbage_write": garbage.night_writes() == [],
        "observed_frac": pump_arbiter._observed(
            frac_obs.arbiter_inputs(), "night_start_hour",
        ) == 22,
        "listeners": any(
            start_h in ids
            for ids, _action in getattr(on.hass, "state_listeners", [])
        ),
        "switch_compose": (
            quiet_windows.compose(
                None,
                {limited: "switch.pump_night_mode", silent: "22:00-06:00", frac: 0.7},
                get({}),
                eve, 96, 0.25, 5.0,
            ).silent_dropped is False
        ),
        "unread_compose": (
            quiet_windows.compose(
                None, cfg, get({flag: FakeState("off")}), eve, 96, 0.25, 5.0,
            ).silent_dropped is True
        ),
        "off_only_dropped": (
            quiet_windows.compose(
                None,
                {limited: flag, off: "09:00-09:30", frac: 0.7},
                get(states),
                eve, 96, 0.25, 5.0,
            ).silent_dropped is False
        ),
        "at_noon_end": (
            quiet_windows.next_gchv_window(
                datetime(2026, 1, 15, 13, 0, tzinfo=timezone.utc),
                "12:00-13:00,22:00-06:00",
            ) == (22.0, 6.0)
        ),
        "at_wrap_end": (
            quiet_windows.next_gchv_window(
                datetime(2026, 1, 16, 6, 0, tzinfo=timezone.utc),
                "22:00-06:00,12:00-13:00",
            ) == (12.0, 13.0)
        ),
        "inside_wrap_two": (
            quiet_windows.next_gchv_window(
                datetime(2026, 1, 16, 2, 0, tzinfo=timezone.utc),
                "22:00-06:00,12:00-13:00",
            ) == (22.0, 6.0)
        ),
        "weekday_sat": (
            quiet_windows.next_gchv_window(
                datetime(2026, 1, 17, 10, 0, tzinfo=timezone.utc),
                "weekdays 12:00-13:00, weekend 22:00-06:00",
            ) == (22.0, 6.0)
        ),
        "yesterday_day": (
            quiet_windows.next_gchv_window(eve, "12:00-13:00,22:00-06:00")
            == (22.0, 6.0)
        ),
        "same_day_finish": (
            quiet_windows.next_gchv_window(
                datetime(2026, 1, 15, 12, 30, tzinfo=timezone.utc),
                "12:00-13:00",
            ) == (12.0, 13.0)
        ),
        "empty_merge": quiet_windows._gchv_merge([]) == [],
        "garbage_spec": quiet_windows.compose(
            None, {**cfg, silent: "garbage"}, get(states), eve, 96, 0.25, 5.0,
        ).silent_dropped is True,
    }


def _service_dispatch_pins() -> dict[str, bool]:
    """R9-SW-2: kill ``pump_arbiter._service``'s sites ``--pin-killed`` timed out.

    Each slot's one write through ``_write``: the mode an option select, the
    silent switch turn_on/turn_off, a set-point ``inputs.write_setpoint_c``'s
    set_value. ``tests/features.py`` holds the behaviour; this is the cheap
    driver the pin lane can finish.
    """
    from heatpump_optimizer import pump_arbiter

    class Coord:
        # The real coordinator carries its entry; duty_switch keys its store on it.
        entry = SimpleNamespace(entry_id="guard_pins_slots")

    states = {
        "select.pump_mode": FakeState(
            "Heat + DHW", attributes={"options": ["Heat", "Heat + DHW"]},
        ),
        "switch.night": FakeState("off"),
        "number.dhw_set": FakeState("50", attributes={"min": 40, "max": 63}),
    }
    config = {
        "heat_pump_mode_entity": "select.pump_mode",
        "dhw_setpoint_entity": "number.dhw_set",
        "heat_pump_capacity_limited_entity": "switch.night",
    }
    now = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)

    def one(slot, value):
        coord = Coord()
        coord.hass = FakeHass(dict(states))
        coord.entry = FakeEntry(entry_id=f"gp-write-{slot}")  # _write hands it to off_restore's arm
        inp = pump_arbiter.ArbiterInputs(
            hass=coord.hass, config=config, mode="auto", plan=None,
            plan_stale=False, entry_released=False, state=None, thermal=None,
            params=None, action=None, measured_power_kw=None, disinfecting=False,
        )
        asyncio.run(pump_arbiter._write(coord, inp, slot, value, now))
        calls = [(d, s, dict(data or {})) for d, s, data in coord.hass.services.calls]
        return calls, pump_arbiter.state_for(coord).written.get(slot)

    mode_calls, mode_held = one("mode", "heat")
    on_calls, on_held = one("silent", True)
    off_calls, _ = one("silent", False)
    dhw_calls, dhw_held = one("dhw_setpoint", 52.0)
    return {
        "mode writes its option": mode_calls == [
            ("select", "select_option", {"entity_id": "select.pump_mode", "option": "Heat"}),
        ] and mode_held is not None and mode_held[0] == "heat",
        "silent writes turn_on and turn_off": on_calls == [
            ("switch", "turn_on", {"entity_id": "switch.night"}),
        ] and off_calls == [
            ("switch", "turn_off", {"entity_id": "switch.night"}),
        ] and on_held is not None and on_held[0] is True,
        "a set-point writes set_value": dhw_calls == [
            ("number", "set_value", {"entity_id": "number.dhw_set", "value": 52.0}),
        ] and dhw_held is not None and dhw_held[0] == 52.0,
    }


def _r10_arch_shapes_pins() -> dict[str, bool]:
    """R10-ARCH-SHAPES: the bounds the shared coercions re-spelled (#2819).

    The move put each reader on ``finite_float``, so every guard and bound on
    the re-spelled lines is a new mutation site. One input per site sits on
    the bound itself, where the operator's one-step move changes the answer.
    """
    from heatpump_optimizer import sensor
    from heatpump_optimizer.accuracy import AccuracySample
    from heatpump_optimizer.const import (
        DHW_MIN_TEMP_SETPOINT_MARGIN,
        buffer_tank_surface_area,
    )
    from heatpump_optimizer.coordinator import _at_least
    from heatpump_optimizer.dhw_schedule import _format_day_selector, format_clock
    from heatpump_optimizer.thermal_model import CHANNEL_ACTIVE_KW, channel_heating_steps
    from heatpump_optimizer.quiet_windows import _within_nameplate
    from heatpump_optimizer.wood_fuel import _scan_wood_night, cheaper_hour_count

    def sample_kw(raw: object) -> float | None:
        got = AccuracySample.from_dict(
            {"t": "2026-01-05T00:00:00+00:00", "predicted_power_kw": raw}
        )
        return None if got is None else got.predicted_power_kw

    def tank_area(raw: object) -> float | None:
        try:
            return buffer_tank_surface_area(raw)  # type: ignore[arg-type]
        except TypeError:
            return None

    def wood_scan_short_cops() -> bool:
        now = datetime(2026, 1, 5, 20, 0, tzinfo=timezone.utc)
        stamps = [now + timedelta(hours=h) for h in range(3)]
        try:
            _scan_wood_night(now, [3.0, 3.0, 3.0], stamps, [2.0], 0.1, 3)
        except IndexError:
            return False
        return True

    return {
        "an accuracy sample's zero planned draw is kept (bound lo inclusive)":
            sample_kw(0.0) == 0.0 and sample_kw(-0.1) is None,
        "an unreadable tank volume has no surface, not a raise":
            tank_area("x") == 0.0 and (tank_area(200.0) or 0.0) > 0.0,
        "a stored aperture sum at its floor is kept, below it defaulted":
            _at_least(0.0, 0.0, 7.0) == 0.0 and _at_least(-1.0, 0.0, 7.0) == 7.0,
        "three contiguous days render as a range, two as a list":
            _format_day_selector([0, 1, 2]) == "Mo-We"
            and _format_day_selector([0, 1]) == "Mo,Tu",
        "a window ending at midnight keeps 24:00, a later hour folds":
            format_clock(24.0) == "24:00" and format_clock(25.0) == "01:00",
        "a channel drawing exactly the active line is not heating":
            channel_heating_steps([CHANNEL_ACTIVE_KW], [1.0]) == [False]
            and channel_heating_steps([CHANNEL_ACTIVE_KW + 0.01], [1.0]) == [True],
        "a measured ceiling of zero is no measurement":
            _within_nameplate(0.0, 5.0) is None,
        "a measured ceiling exactly at the nameplate is admitted":
            _within_nameplate(5.0, 5.0) == 5.0 and _within_nameplate(5.01, 5.0) is None,
        "the DHW minimum ceiling is the setpoint less the margin":
            sensor._dhw_min_ceiling(55) == round(55 - DHW_MIN_TEMP_SETPOINT_MARGIN, 1)
            and sensor._dhw_min_ceiling("x") is None,
        "a pump hour costing exactly wood's price is not cheaper wood":
            cheaper_hour_count(1.0, [2.0], [2.0], [True]) == 0
            and cheaper_hour_count(1.0, [3.0], [2.0], [True]) == 1,
        "a COP series shorter than the horizon reads as no COP, not a raise":
            wood_scan_short_cops(),
    }


_STEP_ISSUE = "dhw_legionella_off_step"
#: The config flow's integer sliders (``config_flow.py``'s everyday and
#: disinfection selectors) on a 30-80 degC number of each step: every row
#: whose disinfection temperature is above the everyday set-point.
_SLIDER_STEPS = (0.1, 0.5, 1, 2, 5)


def _slider_rows():
    for step in _SLIDER_STEPS:
        for disinfection in range(55, 71):
            for everyday in range(40, min(65, disinfection - 1) + 1):
                yield step, float(everyday), float(disinfection)


#: ``dev/audit/harnesses/r10_disinfection_setpoint.py``'s ``--grid``
#: temperatures, its cycle rows: disinfection above everyday, at most 70.
_GRID_TEMPS = (50.0, 55.0, 57.0, 58.0, 60.0, 60.2, 60.3, 60.4, 60.7, 62.0, 69.6, 70.0, 72.0)


def _grid_rows():
    for step in _SLIDER_STEPS:
        for everyday in _GRID_TEMPS[:-1]:
            for disinfection in _GRID_TEMPS:
                if everyday < disinfection <= 70.0:
                    yield step, everyday, disinfection


def _disinfection_on_step(value, step):
    return abs(value / step - round(value / step)) < 1e-9


def _step_notice(everyday, disinfection, step, *, hold=False, cycle=True, dhw=True,
                 entity="number.dhw", duty="control", attrs=None):
    """The off-step notice's placeholders after one observe pass, or None."""
    params = ThermalParameters(
        dhw_setpoint=everyday, dhw_legionella_temp=disinfection,
        dhw_legionella_enabled=cycle, dhw_enabled=dhw,
    )
    states = {} if entity is None else {
        entity: FakeState("50", attributes=attrs or {"min": 30, "max": 80, "step": step}),
    }
    config = {"pump_duty_mode": duty, "dhw_setpoint_entity": entity,
              "dhw_free_disinfection_enabled": hold}
    hass = FakeHass(states)
    guard = LegionellaGuard(
        hass, "guard-pins-step", lambda: params, config, action=lambda: {},
        disinfect=DisinfectionSwitch({}, lambda *a, **k: None, lambda e: None),
        dhw_blocked=lambda: False,
    )
    asyncio.run(guard.async_observe(None, None))
    raised = [i for i in getattr(hass, "issues", []) if i[1] == _STEP_ISSUE]
    return raised[-1][2].get("translation_placeholders") if raised else None


def _slider_count(*, hold=False, on_step=None, steps=_SLIDER_STEPS, rows=_slider_rows):
    """(rows driven, notices raised) over ``rows`` filtered by step and on-step."""
    driven = raised = 0
    for step, everyday, disinfection in rows():
        if step not in steps or on_step not in (None, _disinfection_on_step(disinfection, step)):
            continue
        driven += 1
        raised += _step_notice(everyday, disinfection, step, hold=hold) is not None
    return driven, raised


def _standing(hass):
    """The issue ids standing on the stub registry (``hass.issues``)."""
    return {i[1] for i in getattr(hass, "issues", [])}


def _unreachable_yields_to_the_step_notice() -> bool:
    """While the off-step notice stands, a short cycle raises no hardware advice, and raising it clears that."""
    params = ThermalParameters(dhw_setpoint=55.0, dhw_legionella_temp=62.0,
                               dhw_legionella_enabled=True, dhw_enabled=True)
    hass = FakeHass({"number.dhw": FakeState("50", attributes={"min": 30, "max": 80, "step": 5})})
    guard = LegionellaGuard(
        hass, "guard-pins-step", lambda: params,
        {"pump_duty_mode": "control", "dhw_setpoint_entity": "number.dhw"}, action=lambda: {},
        disinfect=DisinfectionSwitch({}, lambda *a, **k: None, lambda e: None),
        dhw_blocked=lambda: False,
    )
    unreachable = "dhw_legionella_unreachable"
    guard.raise_unreachable_issue(58.0, 62.0)
    raised_before = unreachable in _standing(hass)
    asyncio.run(guard.async_observe(None, None))
    cleared = unreachable not in _standing(hass)
    guard.raise_unreachable_issue(58.0, 62.0)
    return raised_before and cleared and unreachable not in _standing(hass) and _STEP_ISSUE in _standing(hass)


def _credit_edges() -> dict[str, bool]:
    """The two credit rules at their edges, through ``async_track``: target less 1.0 credits at once, less 0.5 starts a hold."""
    out: dict[str, bool] = {}
    for free, margin, attr in ((False, 1.0, "last_cycle"), (True, 0.5, "hold_last")):
        seen = []
        for reading in (60.0 - margin, 60.0 - margin - 0.01):
            params = ThermalParameters(dhw_legionella_temp=60.0, dhw_legionella_enabled=True, dhw_enabled=True)
            guard = LegionellaGuard(
                FakeHass(), "guard-pins-edge", lambda p=params: p, {"dhw_free_disinfection_enabled": free},
                action=lambda: {}, disinfect=DisinfectionSwitch({}, lambda *a, **k: None, lambda e: None),
                dhw_blocked=lambda: False,
            )
            asyncio.run(guard.async_track(reading))
            seen.append(getattr(guard, attr) is not None)
        out[f"{'hold' if free else 'instant'} credit counts target less {margin} and not 0.01 under"] = seen == [True, False]
    return out


def _off_step_notice_is_deduplicated() -> bool:
    """An unchanged off-step signature does not re-raise the notice (as ``check_ceiling``'s)."""
    params = ThermalParameters(dhw_setpoint=55.0, dhw_legionella_temp=62.0,
                               dhw_legionella_enabled=True, dhw_enabled=True)
    hass = FakeHass({"number.dhw": FakeState("50", attributes={"min": 30, "max": 80, "step": 5})})
    guard = LegionellaGuard(
        hass, "guard-pins-step", lambda: params,
        {"pump_duty_mode": "control", "dhw_setpoint_entity": "number.dhw"}, action=lambda: {},
        disinfect=DisinfectionSwitch({}, lambda *a, **k: None, lambda e: None),
        dhw_blocked=lambda: False,
    )
    calls: list[int] = []
    ir = legionella_mod.ir
    original = ir.async_create_issue
    ir.async_create_issue = lambda *a, **k: calls.append(a[2])
    try:
        asyncio.run(guard.async_observe(None, None))
        asyncio.run(guard.async_observe(None, None))
    finally:
        ir.async_create_issue = original
    return calls.count(_STEP_ISSUE) == 1


def _off_step_notice_clears() -> bool:
    """Raised at 62 on step 5, then gone after one pass at 65 (and only then)."""
    params = ThermalParameters(dhw_setpoint=55.0, dhw_legionella_temp=62.0,
                               dhw_legionella_enabled=True, dhw_enabled=True)
    hass = FakeHass({"number.dhw": FakeState("50", attributes={"min": 30, "max": 80, "step": 5})})
    guard = LegionellaGuard(
        hass, "guard-pins-step", lambda: params,
        {"pump_duty_mode": "control", "dhw_setpoint_entity": "number.dhw"}, action=lambda: {},
        disinfect=DisinfectionSwitch({}, lambda *a, **k: None, lambda e: None),
        dhw_blocked=lambda: False,
    )
    asyncio.run(guard.async_observe(None, None))
    raised = _STEP_ISSUE in _standing(hass)
    params.dhw_legionella_temp = 65.0
    asyncio.run(guard.async_observe(None, None))
    return raised and _STEP_ISSUE not in _standing(hass)


def _off_step_notice_pins() -> dict[str, bool]:
    """R10-DISINFECTION-STEP-NOTICE: a cycle write the entity's step leaves short of credit is named before it runs.

    The arbiter writes a cycle on the step at or below ``dhw_hard_max_temp``
    (``pump_arbiter.cycle_write``); where that write is under the credit
    threshold in force (target less 1.0, or less 0.5 under free
    disinfection) the guard raises ``dhw_legionella_off_step`` with the
    configured, written and on-step temperatures, in place of the
    after-the-fact ``dhw_legionella_unreachable``. Counts are over the
    slider grid of ``_slider_rows``: the product ruling's 201 (instant, all
    at step 5) and 436 (hold) of 1750; the 1314 on-step rows raise none.
    """
    out: dict[str, bool] = {}
    case = _step_notice(55.0, 62.0, 5)
    out["55/62 on step 5 is named: 62 configured, 60 written, 60 and 65 on the step"] = case == {
        "legionella_temp": "62", "written": "60", "step": "5", "below": "60", "above": "65",
    }
    out["the slider grid raises 201 of 1750 under the instant rule"] = _slider_count() == (1750, 201)
    out["the slider grid raises 436 of 1750 under the hold rule"] = _slider_count(hold=True) == (1750, 436)
    out["the instant rule's 201 are all at step 5"] = _slider_count(steps=(5,))[1] == 201
    out["null: the 1314 on-step slider rows raise none, either rule"] = (
        _slider_count(on_step=True) == (1314, 0) == _slider_count(on_step=True, hold=True)
    )
    out["null: steps 0.1 and 0.5 raise none, either rule"] = (
        _slider_count(steps=(0.1, 0.5))[1] == 0 == _slider_count(steps=(0.1, 0.5), hold=True)[1]
    )
    grid = dict(rows=_grid_rows)
    out["the harness grid raises 34 / 71 of 330 (instant / hold)"] = (
        _slider_count(**grid) == (330, 34) and _slider_count(hold=True, **grid) == (330, 71)
    )
    out["null: the 169 on-step harness grid rows raise none, either rule"] = (
        _slider_count(on_step=True, **grid) == (169, 0) == _slider_count(on_step=True, hold=True, **grid)
    )
    out["the off-step notice shows, not the unreachable notice's hardware advice"] = (
        _unreachable_yields_to_the_step_notice()
    )
    out["an unchanged off-step signature does not re-raise the notice"] = _off_step_notice_is_deduplicated()
    out["the notice clears once the disinfection temperature is on the step"] = _off_step_notice_clears()
    out.update(_credit_edges())
    out["null: the cycle disabled raises none"] = _step_notice(55.0, 62.0, 5, cycle=False) is None
    out["null: hot water disabled raises none"] = _step_notice(55.0, 62.0, 5, dhw=False) is None
    out["null: no set-point entity raises none"] = _step_notice(55.0, 62.0, 5, entity=None) is None
    out["null: an arbiter that writes nothing (observe) raises none"] = (
        _step_notice(55.0, 62.0, 5, duty="observe") is None
    )
    out["null: the stock 55/60 raises none on any step"] = all(
        _step_notice(55.0, 60.0, s, hold=h) is None for s in _SLIDER_STEPS for h in (False, True)
    )
    out["63 on step 5 is named below 60 and above 65, the step down and up, not the nearest"] = (
        _step_notice(55.0, 63.0, 5) == {
            "legionella_temp": "63", "written": "60", "step": "5", "below": "60", "above": "65",
        }
    )
    capped = {"min": 30, "max": 60, "step": 1}
    out["a range-capped write (max 60 under 65, step 1) raises no off-step notice, either rule"] = all(
        _step_notice(55.0, 65.0, 1, hold=h, attrs=capped) is None for h in (False, True)
    )
    out["a range-capped write leaves the unreachable notice's hardware advice standing"] = (
        _shortfall_standing(capped, 65.0) == {"dhw_legionella_above_setpoint", "dhw_legionella_unreachable"}
    )
    for step in (5, 1):
        out[f"a hard-cap shortfall (75 over the 70 C hard maximum, step {step}) raises no off-step notice, either rule"] = all(
            _step_notice(55.0, 75.0, step, hold=h) is None for h in (False, True)
        )
    out["a hard-cap shortfall leaves the unreachable notice's hardware advice standing"] = (
        _shortfall_standing({"min": 30, "max": 80, "step": 5}, 75.0)
        == {"dhw_legionella_above_setpoint", "dhw_legionella_unreachable"}
    )
    out["68 on step 5 is named: the step above, 70, is the hard maximum and writable"] = (
        _step_notice(55.0, 68.0, 5) == {
            "legionella_temp": "68", "written": "65", "step": "5", "below": "65", "above": "70",
        }
    )
    out["null: the same 65 on a max-80 step-5 entity off the step (62) still raises"] = (
        _step_notice(55.0, 62.0, 5, attrs={"min": 30, "max": 80, "step": 5}) is not None
        and _shortfall_standing({"min": 30, "max": 80, "step": 5}, 62.0)
        == {"dhw_legionella_above_setpoint", _STEP_ISSUE}
    )
    rows, raised, bad = _range_census()
    out[f"entity-range census: {raised} of {rows} rows raise, each with below < target <= above <= max"] = (
        (rows, raised) == _RANGE_CENSUS and not bad
    )
    return out


#: (rows, notices) of `_range_census`: min 30 or 60, max 55-80, steps 0.5/1/3/5,
#: disinfection 55-75 (the service's range until it stopped at the 70 °C cap;
#: an earlier release's stored 71-75 still reaches the guard), everyday 55,
#: both credit rules.
_RANGE_CENSUS = (2856, 277)


def _shortfall_standing(attrs, disinfection) -> set:
    """The issues standing after one observe pass and a short cycle (58 reached)."""
    params = ThermalParameters(dhw_setpoint=55.0, dhw_legionella_temp=disinfection,
                               dhw_legionella_enabled=True, dhw_enabled=True)
    hass = FakeHass({"number.dhw": FakeState("50", attributes=attrs)})
    guard = LegionellaGuard(
        hass, "guard-pins-step", lambda: params,
        {"pump_duty_mode": "control", "dhw_setpoint_entity": "number.dhw"}, action=lambda: {},
        disinfect=DisinfectionSwitch({}, lambda *a, **k: None, lambda e: None),
        dhw_blocked=lambda: False,
    )
    asyncio.run(guard.async_observe(None, None))
    guard.raise_unreachable_issue(58.0, disinfection)
    return _standing(hass)


def _range_census():
    """Every entity range against every disinfection target: (rows, raised, bad rows).

    The notice is owed exactly where the step below the target is short of
    credit and the step above it is writable (inside min and max, and at or
    under the 70 C hard maximum a cycle never exceeds): a range cap or the
    hard cap is the unreachable notice's. A raised notice must name a writable
    step above the target and one below it (below < target <= above <= max,
    above - below == step).
    """
    rows = raised = 0
    bad = []
    for lo in (30, 60):
        for hi in (55, 58, 60, 62, 64, 65, 66, 68, 70, 80):
            if hi <= lo:
                continue
            for step in (0.5, 1, 3, 5):
                for d in range(55, 76):
                    for hold in (False, True):
                        rows += 1
                        got = _step_notice(55.0, float(d), step, hold=hold,
                                           attrs={"min": lo, "max": hi, "step": step})
                        down, up = math.floor(d / step) * step, math.ceil(d / step) * step
                        owed = lo <= down < d - (0.5 if hold else 1.0) and up <= min(hi, 70)
                        if (got is not None) != owed:
                            bad.append((lo, hi, step, d, hold, got))
                        if got is None:
                            continue
                        raised += 1
                        below, above = float(got["below"]), float(got["above"])
                        if not (below < d <= above <= hi and abs(above - below - step) < 1e-9
                                and hi >= d and lo <= d):
                            bad.append((lo, hi, step, d, hold, got))
    return rows, raised, bad


# R11-D3-PINS-plant pins (#3755)
def _plant_pins() -> dict[str, bool]:
    """COP path, weather, ECL110 displacement and DHW coast-hours pins."""
    import heatpump_optimizer.defrost as dfr
    from heatpump_optimizer.thermal_model import ThermalModel as TM

    tanks = np.array([25.0, 35.0, 40.0, 50.0, 60.0])

    def model(**kw):
        return TM(ThermalParameters(two_zone_enabled=True, **kw))

    def derate(grid):
        d = dfr.DefrostDerate(factors=dfr._grid(1.0), counts=dfr._grid(100))
        for i in range(len(d.factors)):
            for j in range(len(d.factors[i])):
                d.factors[i][j] = grid(i, j)
        return d

    def is_(got, want):
        return bool(np.allclose(np.asarray(got, dtype=float), want, rtol=0, atol=1e-6))

    out: dict[str, bool] = {}
    # COP path: _batch_cop and the scalar law.
    ref = model()
    out["_batch_cop caps the nominal-COP factor at 1.5x above 27 C (D3-wave-43b54266f12bfb21)"] = (
        is_(ref._batch_cop(30.0, None, tanks, False), 5.25)
        and is_(ref._batch_cop(40.0, None, tanks, False), 5.25))
    out["compute_cop caps the nominal-COP factor at 1.5x above 27 C (D3-wave-a6cebb125b72f083)"] = (
        is_(ref.compute_cop(30.0), 5.25) and is_(ref.compute_cop(40.0), 5.25))
    flat = model(defrost_derate=derate(lambda i, j: 0.7))
    out["_batch_cop applies a learned defrost derate (D3-wave-dfe094233a9164e0)"] = (
        is_(flat._batch_cop(-2.0, 90.0, tanks, False), 1.89875)
        and is_(flat.compute_cop(-2.0, 90.0), 1.89875))
    wet = derate(lambda i, j: (0.9, 0.6)[min(j, 1)])
    m_none = model(defrost_derate=wet)
    m_80 = model(defrost_derate=wet, ambient_humidity=80.0)
    m_90 = model(defrost_derate=wet, ambient_humidity=90.0)
    nan = float("nan")
    out["_batch_cop treats a NaN humidity step as no humidity (D3-wave-e3a350a3272762f1)"] = (
        is_(m_none._batch_cop(-2.0, nan, tanks, False), 2.44125)
        and is_(m_80._batch_cop(-2.0, nan, tanks, False), 1.7161262376237623)
        and is_(m_80._batch_cop(-2.0, None, tanks, False), 1.7161262376237623))
    out["_batch_cop falls back to the live ambient humidity for a step without one (D3-wave-94ce174acf85b6f2)"] = (
        is_(m_90._batch_cop(-2.0, None, tanks, False), 1.6275)
        and is_(m_90.compute_cop(-2.0, humidity=None), 1.6275)
        and is_(m_none._batch_cop(-2.0, None, tanks, False), 2.44125))
    carnot = model(cop_flow_carnot=True)
    unthrottled = carnot._batch_cop(0.0, None, tanks, False)
    out["_batch_cop applies the Carnot lift cost only on a throttled step (D3-wave-898d741cf6142efb)"] = (
        is_(unthrottled, 2.8875)
        and is_(carnot.compute_cop(0.0, flow_temp=None), 2.8875)
        and float(carnot._batch_cop(0.0, None, tanks, True)[-1]) < 2.0
        and is_(model(cop_flow_carnot=False)._batch_cop(0.0, None, tanks, True), 2.8875))
    # Weather: rain and solar.
    u = lambda precip: ref.effective_heat_loss_coefficient(0.1, 0.0, precip)  # noqa: E731
    out["precipitation of exactly 0.1 mm/h is dry (D3-wave-9df41596c4fa89c6)"] = (
        is_(u(0.1), 0.1) and is_(u(0.2), 0.10075 + 0.00075))
    out["heavy rain saturates the heat-loss multiplier at 2 mm/h (D3-wave-029c040224dc4e38)"] = (
        is_(u(2.0), 0.115) and is_(u(10.0), 0.115) and is_(u(50.0), 0.115))
    out["negative irradiance yields no solar gain (D3-wave-f7e051cc469b465f)"] = (
        ref.compute_solar_gain(-10.0) == 0.0 and is_(ref.compute_solar_gain(500.0), 2.45))
    # ECL110 displacement lag.
    def ecl(eff, cmd, dt):
        s = ThermalState()
        s.ecl110_effective_displace = eff
        s = ref.update_ecl110_displace_state(s, cmd, dt)
        return s.ecl110_displace_command, s.ecl110_effective_displace
    out["the ECL110 command is clipped to the displace range (D3-wave-f66c6e9cf9d1f84a)"] = (
        is_(ecl(0.0, 40.0, 0.25), (20.0, 3.3333333333))
        and is_(ecl(0.0, -40.0, 0.25), (-20.0, -3.3333333333)))
    out["the ECL110 lag gain never overshoots the command (D3-wave-9362d5efbe6808c2)"] = (
        ecl(0.0, 10.0, 24.0) == (10.0, 10.0) and ecl(0.0, 10.0, 1.5) == (10.0, 10.0))
    out["the ECL110 effective displace is held inside the range (D3-wave-36117bb3a189672b)"] = (
        ecl(-25.0, -29.0, 0.0) == (-20.0, -20.0) and ecl(25.0, 29.0, 0.0) == (20.0, 20.0))
    # DHW hours of storage.
    out["a tank at exactly ambient coasts 0 h (D3-wave-402ffd06ddbd856a)"] = (
        ref.dhw_coast_hours(20.0, 10.0, 20.0) == 0.0
        and ref.dhw_coast_hours(30.0, 10.0, 30.0) == 0.0)
    out["a tank below ambient coasts 0 h (D3-wave-d90533f4d17cfa14)"] = (
        ref.dhw_coast_hours(10.0, 5.0, 20.0) == 0.0
        and ref.dhw_coast_hours(15.0, 10.0, 20.0) == 0.0)
    slow = TM(ThermalParameters(dhw_cooling_rate=0.0))
    out["dhw_coast_hours is capped at 168 h for a near-lossless tank (D3-wave-011b9e2e975b5e98)"] = (
        slow.dhw_coast_hours(60.0, 40.0) == 168.0
        and abs(ref.dhw_coast_hours(60.0, 40.0) - 57.762265046662115) < 1e-9)
    return out


# R11-D3-PINS-plant pins (#3755) -- valve delivery, batch wood/tank, params
def _valve_batch_params_pins() -> dict[str, bool]:
    """Two-zone valve delivery, batch two-tank trajectory and parameter pins."""
    import heatpump_optimizer.thermal_model as tmod
    from heatpump_optimizer import const, dhw_schedule, mixing_valve
    from heatpump_optimizer.thermal_model import ThermalState

    def near(got, want, tol=1e-6):
        return bool(np.allclose(np.asarray(got, dtype=float), want, rtol=0, atol=tol))

    def valve(two, loss, dt, T_buf=25.0):
        p = ThermalParameters()
        p.wood_tank_configured = True
        s = ThermalState(upper_floor_temperature=18.0, slab_temperature=15.0,
                         buffer_tank_temperature=T_buf, wood_tank_temperature=30.0)
        try:
            return tmod._valve_two_zone_delivery(
                p, s, 0.0, 0.0, loss, None, 5.0, (0.2, 0.2), dt, two)
        except ZeroDivisionError:
            return (float("nan"),) * 5

    out: dict[str, bool] = {}
    # _valve_two_zone_delivery
    r = valve(False, 0.0, 0.25)
    out["a valved single tank's delivery is bounded by the coldest zone it feeds (D3-wave-19404e3632806509)"] = (
        near(r[:2], [0.5167272727272727, 1.1072727272727272]))
    r = valve(True, 0.0, 0.0)
    out["a zero-length two-tank step delivers finite heat, the wood-tank bound keeps its dt floor (D3-wave-beeb068352333132)"] = (
        near(r[:3], [5.578333333333334, 10.4675, 16.045833333333334]))
    out["a zero-length two-tank step delivers finite heat, the heat-pump-tank bound keeps its dt floor (D3-wave-ea9c4705de428b28)"] = (
        near(r[:3], [5.578333333333334, 10.4675, 16.045833333333334]))
    r = valve(True, 3.0, 0.25)
    out["a heat-pump tank losing more than it holds supplies zero, not negative heat (D3-wave-98853a541b6b5d6a)"] = (
        near(r[:3], [5.578333333333334, 10.4675, 16.045833333333334]))
    r = valve(True, 0.0, 1.0)
    out["a partly starved two-tank step scales both emitters down in proportion (D3-wave-39041ccf21eedba6)"] = (
        near(r[:3], [3.1525414441895445, 5.915606973478468, 8.662148417668012]))
    # _simulate_step_two_zone: a throttled single tank charging at a zero-length step
    def charge(dt):
        q = ThermalParameters(two_zone_enabled=True, mixing_valve_mode="manual")
        st = ThermalState(upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                          slab_temperature=22.0, buffer_tank_temperature=69.9999999)
        try:
            return ThermalModel(q)._simulate_step_two_zone(st, 5.0, 0.0, dt_hours=dt).buffer_tank_temperature
        except ZeroDivisionError:
            return float("nan")

    out["a zero or sub-microsecond step keeps the buffer-ceiling cap finite and below the ceiling (D3-wave-c5e678a5d1812e40)"] = (
        near(charge(0.0), 69.9999999, 1e-12) and near(charge(1e-7), 69.99999991, 1e-12)
        and near(charge(0.25), 70.0, 1e-12))
    # apply_dhw_coil: a wood tank colder than the mains is left alone
    pm = ThermalParameters()
    cold = pm.dhw_inlet_reference - 0.5
    st = ThermalState(wood_tank_temperature=cold)
    ThermalModel(pm).apply_dhw_coil(st, 3.0, 50.0, 0.25)
    out["a wood tank colder than the DHW inlet is not lifted to it by the coil (D3-wave-5b8e7044ee7974f8)"] = (
        st.wood_tank_temperature == cold)
    # ThermalParameters
    def loss(volume, rate):
        q = ThermalParameters(buffer_tank_volume=volume, buffer_cooling_rate=rate,
                              mixing_valve_mode=mixing_valve.MODE_MANUAL)
        return q.buffer_tank_heat_loss_coefficient

    lo, hi = const.buffer_cooling_rate_bounds(750.0)
    out["a near-zero buffer cooling rate is lifted to the tank's lower bound (D3-wave-b2faf84904db389e)"] = (
        loss(750.0, 1e-9) > 0.0 and loss(750.0, 1e-9) == loss(750.0, lo)
        and loss(750.0, 1e-9) < loss(750.0, hi))
    out["an absurd buffer cooling rate is capped at the tank's upper bound (D3-wave-05b5a15efaaf70de)"] = (
        loss(750.0, 50.0) == loss(750.0, hi) and loss(750.0, hi) > loss(750.0, lo))
    pat = [0.0] * 24
    pat[3] = 1e-6
    pw = ThermalParameters(dhw_schedule_enabled=True, dhw_windows=[dhw_schedule.FULL_DAY],
                           dhw_hourly_draw_pattern=pat)
    out["a windowed draw pattern whose masked total is exactly 1e-6 keeps its base shape (D3-wave-3d4899a05eb126c3)"] = (
        pw.effective_dhw_draw_pattern()[3] == 1e-6)
    return out


# R11-D3-PINS-money: the money seam's surviving mutants (#3755, class I1),
# judged at a826f55f8c; ADR-011 fixes the shape. Each pin drives the
# production entry point with the judge's moving input and asserts the
# outcome the probe measured at the unpatched tree; the key in each name is
# the mutant's, and tests/mutation_ledger/killed_by/ holds its row.
def _money_safe(fn):
    try:
        return bool(fn())
    except Exception:  # noqa: BLE001
        return False


class _MoneyCount(logging.Handler):
    def __init__(self):
        super().__init__(logging.WARNING)
        self.n = 0

    def emit(self, record):
        self.n += 1


def _money_restore(factor, wsum=2.0, samples=1):
    return tariff_mod.PeakTracker.from_dict({
        "month": "2026-01", "peaks": [1.0], "peak_days": ["2026-01-05"],
        "window_key": "2026-01-10T07:00:00|60", "window_sum": wsum,
        "window_samples": samples, "window_factor": factor})


def _money_tar(n=3):
    return tariff_mod.CapacityTariff(enabled=True, price_per_kw=50.0, peaks_averaged=n)


def _money_tiny_warns(fn):
    with warnings.catch_warnings(record=True) as rec:
        warnings.simplefilter("always")
        out = fn()
    return out, sum(1 for w in rec if issubclass(w.category, RuntimeWarning))


def _pin_de935c38():
    """D3-wave-de935c38786265e7: a non-finite persisted window_factor keeps the window (peak 2.0 survives its close)."""
    for f in ("nan", "inf", float("nan"), float("inf")):
        t = _money_restore(f)
        t.observe(datetime(2026, 1, 10, 9, 0), 0.5, _money_tar())
        if tuple(round(p, 6) for p in t.peaks) != (2.0, 1.0):
            return False
    return True


def _pin_7fcaf91c():
    """D3-wave-7fcaf91cced5ce41: non-finite/negative samples are dropped; the window peak stays 2.0."""
    for bad in (float("nan"), float("inf"), -1.0):
        t = tariff_mod.PeakTracker()
        tar = _money_tar()
        for i, kw in enumerate([2.0, bad]):
            t.observe(datetime(2026, 1, 10, 7, 10 * i), kw, tar)
        t.observe(datetime(2026, 1, 10, 9, 0), 0.5, tar)
        if [round(p, 6) for p in t.peaks] != [2.0]:
            return False
    return True


def _pin_3e9a439b():
    """D3-wave-3e9a439baa86a074: stored 0.0 peaks survive an as_dict/from_dict restart (3 reloaded, billed 1.3333)."""
    t = tariff_mod.PeakTracker(month="2026-11", peaks=[4.0, 0.0004, 0.0003],
                      peak_days=["2026-11-03", "2026-11-04", "2026-11-05"],
                      closed_month="2026-10", closed_peaks=[4.0, 0.0004, 0.0003])
    t2 = tariff_mod.PeakTracker.from_dict(t.as_dict())
    tar = _money_tar()
    return (len(t2.peaks) == 3 and abs(t2.billed_peak_kw(tar) - 1.3333333) < 1e-3
            and abs(t2.threshold_kw(tar)) < 1e-6)


def _pin_9297f123():
    """D3-wave-9297f123a6265555: apply_catalog(none/''/None) returns None with no warning logged."""
    h = _MoneyCount()
    log = logging.getLogger(grid_fee_mod.__name__)
    log.addHandler(h)
    try:
        outs = [grid_fee_mod.apply_catalog(p) for p in (grid_fee_mod.DSO_PRODUCT_NONE, "", None)]
    finally:
        log.removeHandler(h)
    return outs == [None, None, None] and h.n == 0


def _pin_911f3cf5():
    """D3-wave-911f3cf5172ffc44: apply_catalog on a catalog row with unparsable rules returns None."""
    tmpl = dict(next(iter(grid_fee_mod.SWEDEN_CATALOG.values())))
    for bad in ("garbage", "Mon = abc"):
        with mock.patch.dict(grid_fee_mod.SWEDEN_CATALOG, {"stale_row": dict(tmpl, grid_fee_rules=bad)}):
            if grid_fee_mod.apply_catalog("stale_row") is not None:
                return False
    return True


def _pin_b5f0a732():
    """D3-wave-b5f0a73275608684: max_abs_component on a tie with the fixed fee is labelled 'fixed'."""
    s = grid_fee_mod.GridFeeSchedule(mode=grid_fee_mod.MODE_ENTITY, fixed=0.30)
    z = grid_fee_mod.GridFeeSchedule(mode=grid_fee_mod.MODE_ENTITY, fixed=0.0)
    return (grid_fee_mod.max_abs_component(s, 0.30)[1] == "fixed" and grid_fee_mod.max_abs_component(s, -0.30)[1] == "fixed"
            and grid_fee_mod.max_abs_component(z, 0.0)[1] == "fixed")


def _pin_68cc141b():
    """D3-wave-68cc141bf2c3493a: min_component on a tie with the fixed fee is labelled 'fixed'."""
    s = grid_fee_mod.GridFeeSchedule(mode=grid_fee_mod.MODE_ENTITY, fixed=-0.20)
    z = grid_fee_mod.GridFeeSchedule(mode=grid_fee_mod.MODE_ENTITY, fixed=0.0)
    return grid_fee_mod.min_component(s, -0.20)[1] == "fixed" and grid_fee_mod.min_component(z, 0.0)[1] == "fixed"


def _pin_2043855e():
    """D3-wave-2043855ef5cf151d: parse_rules(None) and parse_rules('') are [], spec_problem(None) is None."""
    return grid_fee_mod.parse_rules(None) == [] and grid_fee_mod.parse_rules("") == [] and grid_fee_mod.spec_problem(None) is None


def _pin_24604339():
    """D3-wave-246043395831f540: peaks_averaged 0 gives marginal_price_per_kw 0.0 (no ZeroDivisionError)."""
    return (_money_tar(0).marginal_price_per_kw == 0.0 and _money_tar(-1).marginal_price_per_kw == 0.0
            and abs(_money_tar(3).marginal_price_per_kw - 16.6666667) < 1e-4)


def _pin_4ad3dc13():
    """D3-wave-4ad3dc13bfdb70a8: a persisted window_factor of exactly 0.0 is kept (window restored, factor 0.0)."""
    t = _money_restore(0.0)
    d = t.as_dict()
    return d["window_factor"] == 0.0 and d["window_sum"] == 2.0 and d["window_samples"] == 1


def _pin_37b3c9a0():
    """D3-wave-37b3c9a03326d207: _one_per_day keeps every undated peak."""
    return (tariff_mod._one_per_day([(3.0, ""), (2.0, "")]) == [(3.0, ""), (2.0, "")]
            and tariff_mod._one_per_day([(3.0, ""), (2.0, ""), (1.0, "2026-01-05")])
            == [(3.0, ""), (2.0, ""), (1.0, "2026-01-05")])


def _pin_6536ff6b():
    """D3-wave-6536ff6b094f971d: _smooth_topk_sum with k<=0 or empty input is 0.0."""
    x = np.array([3.0, 1.0, 2.0])
    return (tariff_mod._smooth_topk_sum(x, 0, 0.05) == 0.0 and tariff_mod._smooth_topk_sum(x, -1, 0.05) == 0.0
            and tariff_mod._smooth_topk_sum(np.array([]), 3, 0.05) == 0.0)


def _pin_5371ee2b():
    """D3-wave-5371ee2b5e897750: _smooth_topk_sum with no positive entry is 0.0 (negative / nan-only too)."""
    f = tariff_mod._smooth_topk_sum
    return (f(np.array([-1.0, -2.0]), 1, 0.05) == 0.0 and f(np.array([0.0, 0.0, 0.0]), 2, 0.05) == 0.0
            and f(np.array([float("nan")]), 1, 0.05) == 0.0)


def _pin_2d037a10():
    """D3-wave-2d037a10caa62e28: realised_peak of empty series is 0.0."""
    e = np.array([])
    return tariff_mod.realised_peak(e, e, 60, 0.25) == 0.0 and tariff_mod.realised_peak(e, e, 15, 0.25, 2) == 0.0


def _pin_5f094dbc():
    """D3-wave-5f094dbca9a593e9: _smooth_topk_sum on a 1e-8 kW plateau (recorded 9.97887e-09 / 1.99579e-08 for k=1/2)."""
    x1 = np.array([1e-8] * 3 + [5e-9, 0.0, 1e-8 / 3])
    x2 = np.array([1e-8] * 4 + [5e-9, 0.0, 1e-8 / 3])
    return (abs(tariff_mod._smooth_topk_sum(x1, 1, 0.05) - 9.978865e-09) < 2e-12
            and abs(tariff_mod._smooth_topk_sum(x2, 2, 0.05) - 1.995794e-08) < 4e-12)


def _pin_996dce51():
    """D3-wave-996dce5148e02763: _smooth_topk_sum_batch on 1e-8 kW rows (recorded 9.97887e-09 / 1.99579e-08 for k=1/2)."""
    x1 = np.array([[1e-8] * 3 + [5e-9, 0.0, 1e-8 / 3]] * 2)
    x2 = np.array([[1e-8] * 4 + [5e-9, 0.0, 1e-8 / 3]] * 2)
    return (bool(np.all(np.abs(tariff_mod._smooth_topk_sum_batch(x1, 1, 0.05) - 9.978865e-09) < 2e-12))
            and bool(np.all(np.abs(tariff_mod._smooth_topk_sum_batch(x2, 2, 0.05) - 1.995794e-08) < 4e-12)))


def _pin_1894e6dc():
    """D3-wave-1894e6dcd2251a30: metering_windows of an empty series is empty (not a one-element nan), no warning."""
    e = np.array([])
    out, n = _money_tiny_warns(lambda: [tariff_mod.metering_windows(e, w, 0.25, o) for w, o in ((60, 0), (60, 2), (15, 0))])
    return n == 0 and all(r.size == 0 for r in out)


_MONEY_DAY = [0.30, 0.25, 0.20, 0.20, 0.22, 0.35, 0.80, 1.20, 1.10, 0.90, 0.70, 0.60,
       0.55, 0.50, 0.60, 0.80, 1.10, 1.50, 1.40, 1.00, 0.80, 0.60, 0.45, 0.35]
_MONEY_DAY2 = _MONEY_DAY[::-1]
_MONEY_WEEKDAYS = [datetime(2026, 1, 5 + i, 12) for i in range(5)]  # Mon..Fri
_MONEY_WEEKEND = [datetime(2026, 1, 10, 12), datetime(2026, 1, 11, 12),
           datetime(2026, 1, 17, 12), datetime(2026, 1, 18, 12)]  # Sat Sun Sat Sun
_MONEY_WED = datetime(2026, 1, 7, 12)


def _money_close(a, b, tol=1e-3):
    return abs(float(a) - float(b)) <= tol


def _money_model(days, whens=_MONEY_WEEKDAYS):
    m = PriceShapeModel()
    for when, d in zip(whens, days):
        m.observe_day(when, d)
    return m


def _money_quarters(hourly, ramp=(0.9, 0.97, 1.03, 1.1)):
    return [p * r for p in hourly for r in ramp]


def _money_trained5():
    return _money_model([_MONEY_DAY, _MONEY_DAY2, _MONEY_DAY, _MONEY_DAY2, _MONEY_DAY])


def _pin_0ea7620c():
    """SHAPE_ALPHA: learned hour-17 weekday shape after two different days (0ea7620c)."""
    return _money_close(_money_model([_MONEY_DAY, _MONEY_DAY2]).summary()["weekday_shape"][17], 2.063)


def _pin_213a122a():
    """SHAPE_CONFIDENCE_DAYS: damped shape after two days (213a122a)."""
    m = _money_model([_MONEY_DAY, _MONEY_DAY2])
    return _money_close(m.shape_for(_MONEY_WED)[17], 1.42535, 1e-4)


def _pin_b10967dd():
    """SHAPE_MIN: a near-zero hour is clipped before learning (b10967dd)."""
    m = _money_model([[0.01] + [1.0] * 23])
    return _money_close(m.summary()["weekday_shape"][0], 0.198)


def _pin_7e5493bc():
    """QUARTER_ALPHA: quarter factor after a second, different quarter day (7e5493bc)."""
    m = PriceShapeModel()
    m.observe_day_quarters(_MONEY_WEEKDAYS[0], _money_quarters(_MONEY_DAY))
    m.observe_day_quarters(_MONEY_WEEKDAYS[1], _money_quarters(_MONEY_DAY2, (1.5, 0.5, 1.5, 0.5)))
    return _money_close(m.quarter_factor(datetime(2026, 1, 7, 5, 45)), 1.0112, 1e-3)


def _pin_66686e3b():
    """QUARTER_CONFIDENCE_DAYS: damped quarter factor after one quarter day (66686e3b)."""
    m = PriceShapeModel()
    m.observe_day_quarters(_MONEY_WEEKDAYS[0], _money_quarters(_MONEY_DAY))
    return _money_close(m.quarter_factor(datetime(2026, 1, 7, 5, 45)), 1.02, 1e-4)


def _pin_5bf50f5d():
    """QUARTER_FACTOR_MIN: a tiny quarter is clipped up before learning (5bf50f5d)."""
    m = PriceShapeModel()
    m.observe_day_quarters(_MONEY_WEEKDAYS[0], _money_quarters(_MONEY_DAY, (0.01, 0.5, 0.5, 3.0)))
    return _money_close(m.quarter_factors[0][4 * 5], 0.23585, 1e-4)


def _money_spike_day():
    v = []
    for i, p in enumerate(_MONEY_DAY):
        v += [-p, -p, -p, 5 * p] if i == 5 else [p] * 4
    return v


def _pin_cc96ce9e():
    """QUARTER_FACTOR_MAX: a huge quarter is clipped down before learning (cc96ce9e)."""
    m = PriceShapeModel()
    m.observe_day_quarters(_MONEY_WEEKDAYS[0], _money_spike_day())
    return _money_close(m.quarter_factors[0][4 * 5 + 3], 3.36842, 1e-4)


def _pin_b5aef007():
    """VAR_ALPHA: hour-17 sigma after four alternating days (b5aef007)."""
    m = _money_model([_MONEY_DAY, _MONEY_DAY2, _MONEY_DAY, _MONEY_DAY2])
    return _money_close(m.summary()["weekday_sigma"][17], 0.9862, 1e-3)


def _pin_b9b6cf1d():
    """expected_daily_min: no day types or a non-finite / non-positive level gives None (b9b6cf1d)."""
    m = _money_trained5()
    return (
        m.expected_daily_min([], 0.8) is None
        and m.expected_daily_min([0], float("nan")) is None
        and m.expected_daily_min([0], 0.0) is None
        and m.expected_daily_min([0, 1], -0.4) is None
        and m.expected_daily_min([0], float("inf")) is None
    )


def _pin_a5c9796d():
    """expected_daily_min: exactly 5 observed days is trusted, 4 is not (a5c9796d)."""
    five = _money_trained5().expected_daily_min([0], 1.0)
    four = _money_model([_MONEY_DAY, _MONEY_DAY2, _MONEY_DAY, _MONEY_DAY2]).expected_daily_min([0], 1.0)
    return five is not None and four is None


def _pin_13cadf1a():
    """from_dict: residual variance exactly at the learner's maximum is kept (13cadf1a)."""
    top = price_model_mod.RESIDUAL_VAR_MAX
    row = [top] + [0.5] * 23
    m = PriceShapeModel.from_dict({"residual_var": [row, list(row)]})
    return m.residual_var[0][0] == top and m.residual_var[1][1] == 0.5


def _pin_0b10a7c7():
    """observe_day: first day seeds residual variance outright; sigma[17] 1.1858 (0b10a7c7)."""
    s = _money_model([_MONEY_DAY]).summary()["weekday_sigma"]
    return _money_close(s[17], 1.1858, 1e-3) and _money_close(s[3], 0.7086, 1e-3)


def _pin_c4697335():
    """observe_day: first day seeds the shape outright; weekday_shape[17] 2.186 (c4697335)."""
    return _money_close(_money_model([_MONEY_DAY]).summary()["weekday_shape"][17], 2.186)


def _pin_4e79ba6e():
    """observe_day_quarters: an hour averaging exactly 1e-6 keeps factors 1.0 (4e79ba6e)."""
    hour = [0.5e-6, 1.5e-6, 0.5e-6, 1.5e-6]
    day = hour + [1.0] * 92
    if float(np.mean(hour)) != 1e-6:
        return False
    m = PriceShapeModel()
    for when in _MONEY_WEEKDAYS:
        m.observe_day_quarters(when, day)
    return (m.quarter_factor(datetime(2026, 1, 7, 0, 0)) == 1.0
            and m.quarter_factor(datetime(2026, 1, 7, 0, 15)) == 1.0)


def _pin_12cd6ddd():
    """observe_day_quarters: first quarter day seeds factors outright (12cd6ddd)."""
    m = PriceShapeModel()
    m.observe_day_quarters(_MONEY_WEEKDAYS[0], _money_quarters(_MONEY_DAY, (0.5, 0.5, 0.5, 2.5)))
    return _money_close(m.quarter_factors[0][4 * 5 + 3], 2.5, 1e-4)


def _pin_3a064c11():
    """summary: weekday_sigma reports the learned dispersion, not zero (3a064c11)."""
    s = _money_model([_MONEY_DAY, _MONEY_DAY2, _MONEY_DAY, _MONEY_DAY2]).summary()["weekday_sigma"]
    return _money_close(s[17], 0.9862, 1e-3) and max(s) > 0.9


def _pin_efa02472():
    """summary: weekend_sigma reports the learned dispersion, not zero (efa02472)."""
    s = _money_model([_MONEY_DAY, _MONEY_DAY2, _MONEY_DAY, _MONEY_DAY2], _MONEY_WEEKEND).summary()["weekend_sigma"]
    return _money_close(s[17], 0.9862, 1e-3) and max(s) > 0.9


def _pin_a38612ad():
    """from_dict: an all-zero stored shape is clipped and renormalised to ones (a38612ad)."""
    m = PriceShapeModel.from_dict({"shapes": [[0.0] * 24, [1.0] * 24]})
    return all(_money_close(v, 1.0, 1e-9) for v in m.shapes[0])


def _pin_28de20de():
    """observe_day: Saturday folds into the weekend profile (28de20de)."""
    m = PriceShapeModel()
    m.observe_day(datetime(2026, 1, 10, 12), _MONEY_DAY)
    s = m.summary()
    return s["weekend_days"] == 1 and s["weekday_days"] == 0


class _MoneyResp:
    def __init__(self, status):
        self.status = status

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False

    async def json(self):
        raise RuntimeError("non-JSON body")


class _MoneySession:
    def __init__(self, status):
        self.status = status

    def post(self, *a, **k):
        return _MoneyResp(self.status)


def _money_pull(status):
    cfg = {price_model_mod.CONF_TIBBER_TOKEN: "tok"}
    return asyncio.run(price_model_mod.pull_prices(_MoneySession(status), cfg))


def _pin_e5eea05f():
    """pull_prices via _tibber_post: non-200 with an unreadable body gives reauth/fail (e5eea05f)."""
    return (_money_pull(401)[0] == "reauth" and _money_pull(403)[0] == "reauth"
            and _money_pull(502) == ("fail", "Tibber API error: 502"))


def _pin_0d159d7d():
    """extend_price_series: a model with no confidence repeats the last known price (0d159d7d)."""
    times = [datetime(2026, 1, 14, 12 + i) for i in range(6)]
    prices, mask, sigma = price_model_mod.extend_price_series(
        [1.0, 2.0, 3.0], 6, times, PriceShapeModel())
    return [float(x) for x in prices[3:]] == [3.0, 3.0, 3.0]


def _pin_b539d450():
    """prices_from_entity_state: unknown state with empty attributes is 'Price entity is empty' (b539d450)."""
    return all(
        price_model_mod.prices_from_entity_state(SimpleNamespace(state=s, attributes=a))
        == "Price entity is empty"
        for s in ("unknown", "unavailable", "")
        for a in ({}, (1,))
    )


def _money_pins() -> dict[str, bool]:
    return {
        "de935c38 non-finite window_factor keeps window": _money_safe(_pin_de935c38),
        "7fcaf91c non-finite/negative sample dropped": _money_safe(_pin_7fcaf91c),
        "3e9a439b zero stored peaks survive restart": _money_safe(_pin_3e9a439b),
        "9297f123 none/empty product no warning": _money_safe(_pin_9297f123),
        "911f3cf5 stale catalog row returns None": _money_safe(_pin_911f3cf5),
        "b5f0a732 max_abs tie labelled fixed": _money_safe(_pin_b5f0a732),
        "68cc141b min_component tie labelled fixed": _money_safe(_pin_68cc141b),
        "2043855e parse_rules None is empty": _money_safe(_pin_2043855e),
        "24604339 zero peaks_averaged marginal 0": _money_safe(_pin_24604339),
        "4ad3dc13 window_factor 0.0 kept": _money_safe(_pin_4ad3dc13),
        "37b3c9a0 undated peaks all kept": _money_safe(_pin_37b3c9a0),
        "6536ff6b smooth topk k<=0 is 0": _money_safe(_pin_6536ff6b),
        "5371ee2b smooth topk no positive is 0": _money_safe(_pin_5371ee2b),
        "2d037a10 realised_peak empty is 0": _money_safe(_pin_2d037a10),
        "5f094dbc smooth topk tiny plateau value": _money_safe(_pin_5f094dbc),
        "996dce51 smooth topk batch tiny plateau value": _money_safe(_pin_996dce51),
        "1894e6dc metering_windows empty stays empty": _money_safe(_pin_1894e6dc),
    
        "b9b6cf1d expected_daily_min guard": _money_safe(_pin_b9b6cf1d),
        "c4697335 shape seed on first day": _money_safe(_pin_c4697335),
        "3a064c11 summary weekday sigma": _money_safe(_pin_3a064c11),
        "efa02472 summary weekend sigma": _money_safe(_pin_efa02472),
        "28de20de saturday is weekend": _money_safe(_pin_28de20de),
        "e5eea05f tibber non-200 no json": _money_safe(_pin_e5eea05f),
        "0d159d7d zero-confidence flat tail": _money_safe(_pin_0d159d7d),
        "0ea7620c SHAPE_ALPHA": _money_safe(_pin_0ea7620c),
        "213a122a SHAPE_CONFIDENCE_DAYS": _money_safe(_pin_213a122a),
        "b10967dd SHAPE_MIN": _money_safe(_pin_b10967dd),
        "7e5493bc QUARTER_ALPHA": _money_safe(_pin_7e5493bc),
        "66686e3b QUARTER_CONFIDENCE_DAYS": _money_safe(_pin_66686e3b),
        "5bf50f5d QUARTER_FACTOR_MIN": _money_safe(_pin_5bf50f5d),
        "cc96ce9e QUARTER_FACTOR_MAX": _money_safe(_pin_cc96ce9e),
        "b5aef007 VAR_ALPHA": _money_safe(_pin_b5aef007),
        "a5c9796d five days trusted": _money_safe(_pin_a5c9796d),
        "13cadf1a residual var max kept": _money_safe(_pin_13cadf1a),
        "0b10a7c7 residual var seed": _money_safe(_pin_0b10a7c7),
        "4e79ba6e hour mean 1e-6 unusable": _money_safe(_pin_4e79ba6e),
        "12cd6ddd quarter seed": _money_safe(_pin_12cd6ddd),
        "a38612ad zero shape renormalised": _money_safe(_pin_a38612ad),
        "b539d450 empty attrs reason": _money_safe(_pin_b539d450),
    
    }


# --- R11-D3-PINS-sysid, part A1
# Survivor pins for sysid.py, part A1 (D3 wave, boxes D3-g32/g37/g39). Tests only.


# The #1308 first-order plant of tests/features.py:_drift_drive (the one-state fit path).
_sidA1_UA, _sidA1_C, _sidA1_G, _sidA1_TOUT, _sidA1_BASE, _sidA1_COP = 0.20, 10.0, 0.30, 2.0, 20.5, 3.0
_sidA1_NOW = datetime(2026, 4, 10, 23, 0, tzinfo=timezone.utc)
_sidA1_ROOMS = np.full(20, 20.0)


def _sidA1_first_order(seed, sigma_c=0.02, cadence_min=30):
    """The production arm/step protocol on a first-order plant; returns sid.result."""
    rng = np.random.default_rng(seed)
    sid = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig(
        settle_hours=1.0, step_hours=2.0, relax_hours=2.0, max_excursion_c=0.8,
        gains_prior_kw=_sidA1_G, thermal_mass_prior=_sidA1_C))
    if not sid.arm(now=_sidA1_NOW, plant=None):
        return None
    cad = timedelta(minutes=cadence_min)
    k = _sidA1_UA / _sidA1_C
    temp_true = measured = _sidA1_BASE
    now = _sidA1_NOW
    while now < _sidA1_NOW + timedelta(hours=6) and sid.active:
        override = sid.step(now=now, room_temp=measured, outdoor_temp=_sidA1_TOUT, price=0.2,
                            price_horizon=np.full(96, 0.4), learner_samples=0, max_power_kw=5.0,
                            cop=_sidA1_COP, plan_power_kw=0.0)
        q = override * _sidA1_COP if override else 0.0
        t_ss = _sidA1_TOUT + (q + _sidA1_G) / _sidA1_UA
        temp_true = t_ss + (temp_true - t_ss) * np.exp(-k * cadence_min / 60.0)
        measured = temp_true + (rng.normal(0.0, sigma_c) if sigma_c else 0.0)
        now += cad
    return sid.result


def _sidA1_slab_outcome(ua, room_cap, gains):
    """_slab_outcome on a converged point (log UA, log C_r, G), slab pair (8, 0.5)."""
    s = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig())
    x = np.array([np.log(ua), np.log(room_cap), gains])
    path_error = lambda v: np.linspace(-0.01, 0.01, _sidA1_ROOMS.size) * (1.0 + v[0] ** 2) + 1e-3 * v[2]  # noqa: E731
    return s._slab_outcome(x, _sidA1_ROOMS, path_error, 8.0, 0.5, lambda a, b: path_error)


def _sidA1_one_state_halfwidth():
    # b4f7503c / f6016f6a: seed-1000 completed one-state fit (four-column main path) publishes
    # ua_profile_halfwidth 0.3196; under either mutant the fallback covariance gives 0.1420
    # (move 0.18, 55 %); tolerance 1e-3 relative.
    r = _sidA1_first_order(1000)
    if r is None or not r.completed or r.ua_profile_halfwidth is None:
        return False
    return abs(r.ua_profile_halfwidth - 0.31963411254337787) <= 1e-3 * 0.31963411254337787


def _sidA1_slab_refusal_returned():
    # 4a189db9: an implausible converged slab fit is refused by name, never published completed.
    a = _sidA1_slab_outcome(0.2, 4.0, 2.5)
    b = _sidA1_slab_outcome(0.005, 4.0, 0.4)
    return (a.completed is False and a.reason == "fitted gains outside plausible bounds"
            and a.internal_gains_kw is None
            and b.completed is False and b.reason == "fitted parameters outside plausible bounds"
            and b.heat_loss_kw_per_c is None)


def _sidA1_slab_gains_clipped():
    # 80cb9a81: a fitted intercept of -0.3 kW (inside the refusal band) is published clipped to 0.0.
    r = _sidA1_slab_outcome(0.2, 4.0, -0.3)
    return r.completed is True and r.reason == "ok" and r.internal_gains_kw == 0.0


def _sidA1_sizer_bisects():
    # 0d5a6ef5: the D2-s4-02 cell (UA 0.20, C 8, G 0.3; 6 kW, COP 3, 21 -> 2 C) sizes 4.353515625 kW
    # by bisection; with the branch off the grid restart gives 4.3125 (move 0.041); tolerance 1e-6 kW.
    s = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig())
    q = s._size_step_power(6.0, 3.0, 21.0, 2.0, sysid_mod.HousePlant(ua=0.20, capacity=8.0, gains=0.3))
    return q is not None and abs(float(q) - 4.353515625) <= 1e-6


def _sidA1_fast_mode_admitted():
    # 88732fcb: tau_fast 0.25 h (c_r = c_s = 1, k_s = 2) against the default 1 h shortest phase is
    # admitted to the one-state fit; at 6 taus it would be refused as too slow.
    return sysid_mod.slab_mode_one_state_identifiability(1.0, 1.0, 2.0, sysid_mod.SysIdConfig()) == (True, "ok")


def _sidA1_tau_fast_k_s_bound():
    # 55948495: k_s exactly at the 1e-9 floor is degenerate -> 0.0 (mutant: 1.2e9 h).
    return sysid_mod.slab_mode_tau_fast(2.0, 3.0, 1e-9) == 0.0


def _sidA1_tau_fast_c_r_bound():
    # cb38833c: c_r exactly at the 1e-9 floor is degenerate -> 0.0 (mutant: 2e-9 h).
    return sysid_mod.slab_mode_tau_fast(1e-9, 3.0, 0.5) == 0.0


def _sidA1_tau_fast_c_s_bound():
    # fa6fdd76: c_s exactly at the 1e-9 floor is degenerate -> 0.0 (mutant: 2e-9 h).
    return sysid_mod.slab_mode_tau_fast(3.0, 1e-9, 0.5) == 0.0


def _sidA1_pins() -> dict[str, bool]:
    return {
        "4a189db9 slab fit refusal is returned (D3-wave-4a189db92053760e)": _money_safe(_sidA1_slab_refusal_returned),
        "b4f7503c one-state UA half-width main path (D3-wave-b4f7503c6959449d)": _money_safe(_sidA1_one_state_halfwidth),
        "f6016f6a one-state UA half-width covariance branch (D3-wave-f6016f6adb9683a8)": _money_safe(_sidA1_one_state_halfwidth),
        "80cb9a81 slab fit gains clipped to 0 (D3-wave-80cb9a8152f72e57)": _money_safe(_sidA1_slab_gains_clipped),
        "0d5a6ef5 sizer bisection step (D3-wave-0d5a6ef5041b90f9)": _money_safe(_sidA1_sizer_bisects),
        "88732fcb fast slab mode admitted at 3 taus (D3-wave-88732fcb7c604858)": _money_safe(_sidA1_fast_mode_admitted),
        "55948495 tau_fast k_s floor (D3-wave-559484953b5cdd5d)": _money_safe(_sidA1_tau_fast_k_s_bound),
        "cb38833c tau_fast c_r floor (D3-wave-cb38833c854f6257)": _money_safe(_sidA1_tau_fast_c_r_bound),
        "fa6fdd76 tau_fast c_s floor (D3-wave-fa6fdd76e6fa619d)": _money_safe(_sidA1_tau_fast_c_s_bound),
    }


# --- R11-D3-PINS-sysid, part A2
# Survivor pins, part A2: sysid.py _slab_refusal, _slab_series, _valve_regulates,
# adoption_decision, slab_mode_identifiability, slab_mode_one_state_identifiability.


_sidA2_GAINS = 0.3
_sidA2_ONE_STATE_UNSET = "slab constants not configured; the one-state fit cannot be interpreted on this plant"
_sidA2_TWO_STATE_UNSET = "slab constants not configured; the two-state slab fit cannot be seeded on this plant"
_sidA2_NO_BASE_U = "no configured heat-loss coefficient to scale"
_sidA2_OUT_OF_BAND = "fitted parameters outside plausible bounds"


def _sidA2_refusal(ua, room_cap, slab_mass=0.0):
    return sysid_mod._slab_refusal(ua, room_cap, _sidA2_GAINS, slab_mass)


def _sidA2_one_state(c_r, c_s, k_s, settle, step, relax):
    cfg = sysid_mod.SysIdConfig(settle_hours=settle, step_hours=step, relax_hours=relax)
    return sysid_mod.slab_mode_one_state_identifiability(c_r, c_s, k_s, cfg)


# --- c1ce480d (medium): the tau/UA plausibility band refuses out-of-band fits
def _sidA2_c1ce480d():
    # tau = 250/0.5 = 500 h, tau = 0.05 h, ua = 6 kW/K: each refused by the band alone.
    for ua, rc in ((0.5, 250.0), (1.0, 0.05), (6.0, 60.0)):
        r = _sidA2_refusal(ua, rc)
        if r is None or r.completed or r.reason != _sidA2_OUT_OF_BAND:
            return False
    return _sidA2_refusal(0.5, 5.0) is None  # in band: accepted


# --- 6f546669 (medium): the settle band is the SHORTEST phase, not settle_hours
def _sidA2_6f546669():
    # c_r=c_s=k_s=1 -> tau_fast 0.5 h, needs 1.5 h; shortest phase 1 h -> refused.
    for s, st, r in ((3.0, 1.0, 2.0), (2.0, 2.0, 1.0)):
        ok, why = _sidA2_one_state(1.0, 1.0, 1.0, s, st, r)
        if ok or not why.startswith("slab mode too slow"):
            return False
    return True


# --- d8e588be: tau == 0.1 h exactly is inside the band
def _sidA2_d8e588be():
    return _sidA2_refusal(1.0, 0.1) is None and _sidA2_refusal(2.0, 0.1, 0.1) is None


# --- e7edbe5b: ua == 0.01 kW/K exactly is inside the band (tau 10 h)
def _sidA2_e7edbe5b():
    return _sidA2_refusal(0.01, 0.1) is None


# --- a1ba3ad7: exactly five intervals (six rows) is enough for the series
def _sidA2_a1ba3ad7():
    t0 = datetime(2026, 1, 10, 23, 0, tzinfo=timezone.utc)
    rows = [
        sysid_mod.SysIdSample(
            when=t0 + timedelta(minutes=30 * i), room_temp=21.0 + 0.05 * i,
            outdoor_temp=0.0, power_kw=3.0, phase="step",
        )
        for i in range(6)
    ]
    series = sysid_mod._slab_series(rows)
    return series is not None and len(series[3]) == 5


# --- 56294c22: a held tank at flow - 0.01 exactly counts as regulating
def _sidA2_56294c22():
    mode = sorted(_sidA2_THROTTLING)[0]
    plant = dataclasses.replace(ThermalParameters(), mixing_valve_mode=mode, mixing_valve_target=21.0)
    outdoor = 0.0
    flow = ThermalModel(plant).flow_target_for_indoor(plant.mixing_valve_target, outdoor)
    real = sysid_mod._held_state
    # the tie needs the tank to the bit, so the held state is supplied
    sysid_mod._held_state = lambda model, o, out: SimpleNamespace(buffer_tank_temperature=flow - 0.01)
    try:
        return sysid_mod._valve_regulates(plant, 20.5, outdoor) is True
    finally:
        sysid_mod._held_state = real


def _sidA2_adopt(**kw):
    res = sysid_mod.SysIdResult(
        completed=True, ua_profile_halfwidth=0.01, heat_loss_kw_per_c=0.5, reason="ok"
    )
    return sysid_mod.adoption_decision(res, dataclasses.replace(ThermalParameters(), **kw))


# --- 6c7eefdf: a base UA of exactly 1e-6 is "no configured coefficient"
def _sidA2_6c7eefdf():
    for kw in (
        dict(heat_loss_coefficient=1e-6),
        dict(two_zone_enabled=True, upper_floor_heat_loss=5e-7, lower_floor_heat_loss=5e-7),
    ):
        d = _sidA2_adopt(**kw)
        if d.admit or d.reason != _sidA2_NO_BASE_U:
            return False
    return _sidA2_adopt(heat_loss_coefficient=2e-6).admit  # null: just above admits


# --- a6c42cff: slab_mode_identifiability refuses k_s == 1e-9 exactly
def _sidA2_a6c42cff():
    p = dataclasses.replace(
        ThermalParameters(), room_thermal_mass=10.0, slab_thermal_mass=20.0, slab_heat_transfer=1e-9
    )
    if float(p.slab_heat_transfer) != 1e-9:
        return False  # input not reached; constructor moved it
    return sysid_mod.slab_mode_identifiability(p) == (False, _sidA2_TWO_STATE_UNSET)


# --- 7c25d879: all phases 1e-9 h exactly -> band refused as unset
def _sidA2_7c25d879():
    return _sidA2_one_state(1e-3, 1e-3, 1e7, 1e-9, 1e-9, 1e-9) == (False, _sidA2_ONE_STATE_UNSET)


# --- 907d1632: c_r == 1e-9 exactly refused as unset (default config)
def _sidA2_907d1632():
    cfg = sysid_mod.SysIdConfig()
    return sysid_mod.slab_mode_one_state_identifiability(1e-9, 0.2, 1.0, cfg) == (False, _sidA2_ONE_STATE_UNSET)


# --- d0f2d18b: c_s == 1e-9 exactly refused as unset (default config)
def _sidA2_d0f2d18b():
    cfg = sysid_mod.SysIdConfig()
    return sysid_mod.slab_mode_one_state_identifiability(0.2, 1e-9, 1.0, cfg) == (False, _sidA2_ONE_STATE_UNSET)


# --- 990cdd83: k_s == 1e-9 exactly refused as unset (default config)
def _sidA2_990cdd83():
    cfg = sysid_mod.SysIdConfig()
    return sysid_mod.slab_mode_one_state_identifiability(2e-9, 2e-9, 1e-9, cfg) == (False, _sidA2_ONE_STATE_UNSET)


# --- 4467ecd1: 3 tau_fast == shortest phase exactly (3.0 h) admits
def _sidA2_4467ecd1():
    # c_r=c_s=2, k_s=1 -> tau_fast 1.0 h; 3 tau_fast = 3.0 h, settle 3.0 h.
    return _sidA2_one_state(2.0, 2.0, 1.0, 3.0, 4.0, 4.0) == (True, "ok")


# --- d8e588be's and e7edbe5b's line, upper edges: tau == 200 h and ua == 5.0 kW/K
# exactly are inside the band (the line's other two CMP_BOUND sites, one anchor)
def _sidA2_upper_edges():
    return _sidA2_refusal(1.0, 200.0) is None and _sidA2_refusal(5.0, 50.0) is None


# --- a6c42cff's line, c_r and c_s: a room or slab mass of exactly 1e-9 is refused
# as unset. ThermalParameters floors both at construction, so the value is
# written to the attribute afterwards, which the class does not stop.
def _sidA2_two_state_mass_floor(name):
    p = dataclasses.replace(
        ThermalParameters(), room_thermal_mass=10.0, slab_thermal_mass=20.0, slab_heat_transfer=1.0
    )
    if sysid_mod.slab_mode_identifiability(p) != (True, "ok"):
        return False  # null: the same plant with both masses set is identifiable
    setattr(p, name, 1e-9)
    return sysid_mod.slab_mode_identifiability(p) == (False, _sidA2_TWO_STATE_UNSET)


_sidA2_TABLE = (
    ("c1ce480d _slab_refusal tau/UA band refuses (D3-wave-c1ce480d20083d83)", _sidA2_c1ce480d),
    ("6f546669 one-state band is shortest phase (D3-wave-6f546669421ba07b)", _sidA2_6f546669),
    ("d8e588be _slab_refusal tau 0.1 inclusive (D3-wave-d8e588be2e0aba89)", _sidA2_d8e588be),
    ("e7edbe5b _slab_refusal ua 0.01 inclusive (D3-wave-e7edbe5bae5e180a)", _sidA2_e7edbe5b),
    ("a1ba3ad7 _slab_series five intervals suffice (D3-wave-a1ba3ad7c4c53dd5)", _sidA2_a1ba3ad7),
    ("56294c22 _valve_regulates tank tie regulates (D3-wave-56294c2224449394)", _sidA2_56294c22),
    ("6c7eefdf adoption base UA 1e-6 refused (D3-wave-6c7eefdfaf64ea5a)", _sidA2_6c7eefdf),
    ("a6c42cff two-state k_s 1e-9 refused (D3-wave-a6c42cff101ffc65)", _sidA2_a6c42cff),
    ("7c25d879 one-state band 1e-9 refused (D3-wave-7c25d8795fa2d46c)", _sidA2_7c25d879),
    ("907d1632 one-state c_r 1e-9 refused (D3-wave-907d16324ff11dda)", _sidA2_907d1632),
    ("990cdd83 one-state k_s 1e-9 refused (D3-wave-990cdd83373504ad)", _sidA2_990cdd83),
    ("d0f2d18b one-state c_s 1e-9 refused (D3-wave-d0f2d18b2b49232c)", _sidA2_d0f2d18b),
    ("4467ecd1 one-state settle tie admits (D3-wave-4467ecd198f47483)", _sidA2_4467ecd1),
    ("d8e588be/e7edbe5b line: _slab_refusal tau 200 and ua 5.0 inclusive", _sidA2_upper_edges),
    ("a6c42cff line: two-state c_r 1e-9 refused", lambda: _sidA2_two_state_mass_floor("room_thermal_mass")),
    ("a6c42cff line: two-state c_s 1e-9 refused", lambda: _sidA2_two_state_mass_floor("slab_thermal_mass")),
)


def _sidA2_pins() -> dict[str, bool]:
    return {name: _money_safe(fn) for name, fn in _sidA2_TABLE}


# --- R11-D3-PINS-sysid, part B
# Survivor pins, part B: SystemIdentification._unadoptable and SystemIdentification.identify.
#
# Each pin drives the production method with its probe's discriminating input and asserts the
# outcome the probe measured at the baseline (da9dee363d). Discrete outcomes throughout.


_sidB_T0 = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)


# ---- _unadoptable helpers ------------------------------------------------------------------------
def _sidB_unadopt(dt_h, hw=None):
    """_unadoptable on two settle samples dt_h apart (the dst_checks recipe); hw stubs the declared
    night's halfwidth when given, and the call count of that collaborator is returned too."""
    s = sysid_mod
    sid = s.SystemIdentification(s.SysIdConfig())
    sid.samples = [
        s.SysIdSample(_sidB_T0, 20.0, -2.0, 0.0, s.PHASE_SETTLING),
        s.SysIdSample(_sidB_T0 + timedelta(seconds=round(dt_h * 3600.0, 6)), 20.0, -2.0, 0.0,
                      s.PHASE_SETTLING),
    ]
    sid._slab_pair, sid._slab_prior, sid._baseline_temp = (8.0, 0.5), (0.2, 6.0), 20.0
    seen = []
    real = s._declared_night_halfwidth

    def hook(*a):
        v = real(*a) if hw is None else hw
        seen.append(v)
        return v

    s._declared_night_halfwidth = hook
    try:
        why = sid._unadoptable(1.0, -2.0)
    finally:
        s._declared_night_halfwidth = real
    return why, len(seen)


# ---- identify helpers ----------------------------------------------------------------------------
def _sidB_series(gaps_h, ua=0.12, c=6.0, g=0.5):
    """tests/features.py:_sid_samples' plant (UA 0.12, C 6.0, G 0.5, step 3 kW then relax, outdoor 0,
    room 20.7, Euler at <= 10-min substeps), sampled at the given interval lengths (hours)."""
    s = sysid_mod
    n = len(gaps_h) + 1
    n_step = 12 if n >= 30 else max(2, (2 * n) // 5)
    when, temp, out = datetime(2026, 2, 10, 0, 0, tzinfo=timezone.utc), 20.7, []
    for i in range(n):
        phase, power = (s.PHASE_STEP, 3.0) if i < n_step else (s.PHASE_RELAX, 0.0)
        out.append(s.SysIdSample(when, temp, 0.0, power, phase))
        if i < n - 1:
            dt = gaps_h[i]
            k = max(1, int(np.ceil(dt * 6 - 1e-9)))
            for _ in range(k):
                temp += (dt / k) * (power + g - ua * temp) / c
            when = when + timedelta(seconds=round(dt * 3600.0, 6))
    return out


def _sidB_samples(temps, outs, powers, phases, hours):
    s = sysid_mod
    return [s.SysIdSample(when=_sidB_T0 + timedelta(hours=h), room_temp=float(t), outdoor_temp=float(o),
                          power_kw=float(p), phase=ph)
            for t, o, p, ph, h in zip(temps, outs, powers, phases, hours)]


def _sidB_plant(ua=0.2, cap=5.0, gains=0.3, q=(3.7, 6.0, 0.0), hours=(1.0, 2.0, 2.0), dt_h=0.25,
                noise=0.0, seed=0):
    """An exact first-order house sampled every dt_h through settle, step and relax (starting at the
    settle equilibrium), with optional white sensor noise (degC) from a seeded generator."""
    s = sysid_mod
    rng = np.random.default_rng(seed)
    phases = []
    for ph, n in zip((s.PHASE_SETTLING, s.PHASE_STEP, s.PHASE_RELAX), hours):
        phases += [ph] * int(round(n / dt_h))
    phases.append(s.PHASE_RELAX)
    qs = {s.PHASE_SETTLING: q[0], s.PHASE_STEP: q[1], s.PHASE_RELAX: q[2]}
    temps, t = [], (q[0] + gains) / ua
    for ph in phases:
        temps.append(t)
        t_inf = (qs[ph] + gains) / ua
        t = t_inf + (t - t_inf) * math.exp(-ua / cap * dt_h)
    hrs = [i * dt_h for i in range(len(phases))]
    meas = [tt + noise * rng.standard_normal() for tt in temps]
    return _sidB_samples(meas, [0.0] * len(phases), [qs[p] for p in phases], phases, hrs)




def _sidB_alt(n):
    s = sysid_mod
    return ([s.PHASE_SETTLING, s.PHASE_STEP, s.PHASE_RELAX] * 8)[:n]


def _sidB_exact_series(k, p, qs, outs, t0=20.0):
    """T[i+1] = T[i] - k (T[i] - Tout[i]) + p q[i] at dt = 1 h, phases alternating so no in-phase
    triple exists (no noise estimate)."""
    temps = [t0]
    for q, o in zip(qs, outs):
        temps.append(temps[-1] - k * (temps[-1] - o) + p * q)
    n = len(temps)
    return _sidB_samples(temps, list(outs) + [0.0], list(qs) + [0.0], _sidB_alt(n), list(range(n)))


def _sidB_collinear_series(c=2.0, k=0.25, outs=(24.0, 28.0, 26.0, 32.0, 30.0, 27.0, 34.0, 29.0, 31.0),
                           t0=20.0):
    """power = c * (Tout - T) on every row: the delta and power columns are exactly collinear."""
    temps, qs = [t0], []
    for o in outs:
        x = o - temps[-1]
        qs.append(c * x)
        temps.append(temps[-1] + k * x)
    n = len(temps)
    return _sidB_samples(temps, list(outs) + [0.0], qs + [0.0], _sidB_alt(n), list(range(n)))


def _sidB_sigma_tie_series():
    """Three in-phase triples built so sigma2 == x1_spread2 / 9 exactly in float64 (0.03125 each)."""
    s = sysid_mod
    S, T, R = s.PHASE_SETTLING, s.PHASE_STEP, s.PHASE_RELAX
    u = 0.125
    temps = [20.0, 20.0 + u, 20.0, 21.0, 21.0 + 2 * u, 21.0, 22.0, 22.0 + 2 * u, 22.0, 21.5]
    phases = [S, S, S, T, T, T, R, R, R, S]
    devs = [1, -1, 0.25, -0.25, 0.25, -0.25, 0, 0, 0]
    outs = [t + 20 + d for t, d in zip(temps[:9], devs)] + [0.0]
    return _sidB_samples(temps, outs, [2, 2, 2, 5, 5, 5, 0, 0, 0, 2], phases, list(range(10)))


def _sidB_fit(samples, config=None):
    sid = sysid_mod.SystemIdentification(config)
    sid.samples = list(samples)
    return sid.identify()


# ---- the pins ------------------------------------------------------------------------------------
def _sidB_822c0c64():
    # Settle interval exactly 1e-3 h is outside the open lower edge: the declared-night halfwidth is
    # never consulted and nothing is refused, even with a halfwidth (1.0) far past the bar.
    why, consulted = _sidB_unadopt(1e-3, hw=1.0)
    return why is None and consulted == 0


def _sidB_adc459d2():
    # Settle interval exactly 2.0 h is inside the closed upper edge: the real declared-night halfwidth
    # (log 0.1116 > bar 0.0953 on this plant) is consulted and the night refused.
    why, consulted = _sidB_unadopt(2.0)
    return consulted == 1 and why is not None and "adoption bar" in why


def _sidB_a23ed122():
    # A declared-night halfwidth exactly at the adoption bar is adoptable (None).
    why, consulted = _sidB_unadopt(0.25, hw=sysid_mod.UA_ADOPTION_HALFWIDTH_BAR)
    return consulted == 1 and why is None


def _sidB_95090bc5():
    # Exactly six usable samples (five 15-min intervals) reach the fit and complete.
    r = _sidB_fit(_sidB_series([0.25] * 5))
    return r.completed and r.reason == "ok"


def _sidB_50542234():
    # One interval exactly 1e-3 h long is dropped, leaving four: refused for too few intervals.
    r = _sidB_fit(_sidB_series([0.25, 0.25, 1e-3, 0.25, 0.25]))
    return (not r.completed) and r.reason == "not enough usable intervals"


def _sidB_7dbbb952():
    # One interval exactly 2.0 h long is kept, so five intervals remain and the fit completes.
    r = _sidB_fit(_sidB_series([0.25, 0.25, 2.0, 0.25, 0.25]))
    return r.completed and r.reason == "ok"


def _sidB_aa6d264a():
    # Seven samples, one 1e-3 h interval dropped: exactly five usable intervals reach the fit.
    r = _sidB_fit(_sidB_series([0.25, 1e-3, 0.25, 0.25, 0.25, 0.25]))
    return r.completed and r.reason == "ok"


def _sidB_b8d5ec03():
    # Seven samples whose 3 h gap and 3.5 h gap leave four intervals: refused before any fit.
    s = sysid_mod
    S, T, R = s.PHASE_SETTLING, s.PHASE_STEP, s.PHASE_RELAX
    smp = _sidB_samples([20, 20.2, 20.3, 20.1, 20.4, 19.9, 20.0], [0] * 7, [3, 3, 6, 6, 0, 0, 0],
                        [S, S, T, T, R, R, R], [0, 0.5, 1, 4, 4.5, 8, 8.5])
    r = _sidB_fit(smp)
    return (not r.completed) and r.reason == "not enough usable intervals"


def _sidB_756f3beb():
    # thermal_mass_prior 0.05 is floored at 0.1 in the gains-prior width: on this noisy night the
    # prior then lets the gains run, and the fit is refused on them.
    r = _sidB_fit(_sidB_plant(noise=0.03, seed=4), sysid_mod.SysIdConfig(thermal_mass_prior=0.05))
    return (not r.completed) and r.reason == "fitted gains outside plausible bounds"


def _sidB_84372c0e():
    # A noisy 30-min night (0.2 degC, seed 57) whose first-pass slope is negative: with k_hat clamped
    # at 0 the in-phase second differences alone put sigma2 ~1.15x past spread/9 -> refused on noise.
    r = _sidB_fit(_sidB_plant(noise=0.2, dt_h=0.5, seed=57))
    return (not r.completed) and r.reason == "sensor noise dominates the excursion"


def _sidB_20f72103():
    # A duplicate relax sample at zero interval, 0.5 degC warmer: its zero-interval triple is skipped
    # in the noise estimate, sigma2 stays ~0.5x spread/9, and the fit completes.
    smp = _sidB_plant()
    x = smp[15]
    smp.insert(16, sysid_mod.SysIdSample(when=x.when, room_temp=x.room_temp + 0.5,
                                       outdoor_temp=x.outdoor_temp, power_kw=x.power_kw, phase=x.phase))
    r = _sidB_fit(smp)
    return r.completed and r.reason == "ok"


def _sidB_4eeb3661():
    # Exactly three in-phase triples (0.75 h per phase at 15 min, 0.2 degC noise, seed 0) feed the
    # noise estimate; sigma2 ~2.1x spread/9 -> refused on noise.
    r = _sidB_fit(_sidB_plant(hours=(0.75, 0.75, 0.75), noise=0.2, seed=0)[:9])
    return (not r.completed) and r.reason == "sensor noise dominates the excursion"


def _sidB_44bb0ce0():
    # sigma2 exactly equal to spread/9 is not refused on noise; the fit goes on to refuse on signs.
    r = _sidB_fit(_sidB_sigma_tie_series())
    return (not r.completed) and r.reason == "fit gave implausible signs"


def _sidB_10665a84():
    # Power exactly proportional to the delta column: the two-column fallback is rank 1 -> refused.
    r = _sidB_fit(_sidB_collinear_series())
    return (not r.completed) and r.reason == "step gave insufficient excitation"


def _sidB_d7421c10():
    # Constant power: the three-column solve cannot separate the intercept, the two-column fallback
    # has full rank 2 and completes (UA 2.0, C 4.0 on this exact series).
    r = _sidB_fit(_sidB_exact_series(0.5, 0.25, [4.0] * 9,
                                     [0.0, 4.0, -2.0, 8.0, 2.0, -4.0, 6.0, 0.0, 10.0]))
    return r.completed and r.reason == "ok"


_sidB_PINS = [
    ("822c0c6477ed703e", "_unadoptable skips dt == 1e-3 h", _sidB_822c0c64),
    ("adc459d2db521041", "_unadoptable consults dt == 2.0 h", _sidB_adc459d2),
    ("a23ed12204379870", "_unadoptable adopts hw at bar", _sidB_a23ed122),
    ("95090bc58c6535b2", "identify fits six samples", _sidB_95090bc5),
    ("505422349a01c3ff", "identify drops 1e-3 h interval", _sidB_50542234),
    ("7dbbb95252ced538", "identify keeps 2.0 h interval", _sidB_7dbbb952),
    ("aa6d264aa0411bcd", "identify fits five intervals", _sidB_aa6d264a),
    ("b8d5ec03e8eba5c7", "identify refuses four intervals", _sidB_b8d5ec03),
    ("756f3bebd6a42efc", "identify floors thermal_mass_prior", _sidB_756f3beb),
    ("84372c0eb1502d14", "identify clamps k_hat at zero", _sidB_84372c0e),
    ("20f72103eda78713", "identify skips zero-interval triple", _sidB_20f72103),
    ("4eeb366191982f92", "identify uses three-triple noise", _sidB_4eeb3661),
    ("44bb0ce0b258242c", "identify admits sigma2 tie", _sidB_44bb0ce0),
    ("10665a84dc064489", "identify refuses rank-1 fallback", _sidB_10665a84),
    ("d7421c10ed63c281", "identify completes rank-2 fallback", _sidB_d7421c10),
]


def _sidB_pins() -> dict[str, bool]:
    return {f"{k[:8]} {what} (D3-wave-{k})": _money_safe(fn) for k, what, fn in _sidB_PINS}


# --- R11-D3-PINS-sysid, part C
# Survivor pins, part C: SystemIdentification.identify() outcome guards (D3 wave, box D3-g35).
#
# Every pin drives ``SystemIdentification.identify()`` on a synthetic, exact
# first-order step test (C dT/dt = Q + G - UA (T - T_out), sampled every
# 10 minutes; the sensor reads T + drift * t). The `_sidC_forced` pins are
# equality-boundary mutants (``<=`` against ``<`` at a literal bound). No fitted
# float lands on such a bound with margin. So the ONE normal-equation solve in
# identify() is replaced by a test double returning a chosen coefficient vector
# of dyadic floats. Every value the guard then reads (gains, tau, UA, drift) is
# an exact float product of those coefficients, so the bound is met exactly on
# any BLAS build. Everything downstream of the solve is production code: the
# clip, the bounds, the confidence and the settle cross-check.


_sidC_T0 = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)


def _sidC_plant(ua=0.2, cap=3.0, gains=0.3, q=4.0, t_out=0.0, settle_n=6, step_n=12,
                relax_n=12, cadence_min=10.0, drift=0.0, last_settle_room=None):
    """Exact first-order plant, steady at the settle input, sampled at a cadence.

    Settle and relax carry power 0, the step ``q``. The sensor reads T + drift * t."""
    k = ua / cap
    temp = t_out + gains / ua
    dt = cadence_min / 60.0
    out = []
    t = 0.0
    for phase, n, power in ((sysid_mod.PHASE_SETTLING, settle_n, 0.0),
                            (sysid_mod.PHASE_STEP, step_n, q),
                            (sysid_mod.PHASE_RELAX, relax_n, 0.0)):
        for _ in range(n):
            out.append(sysid_mod.SysIdSample(
                when=_sidC_T0 + timedelta(hours=t), room_temp=float(temp + drift * t),
                outdoor_temp=float(t_out), power_kw=float(power), phase=phase))
            t_ss = t_out + (power + gains) / ua
            temp = t_ss + (temp - t_ss) * math.exp(-k * dt)
            t += dt
    if last_settle_room is not None:
        idx = max(i for i, s in enumerate(out) if s.phase == sysid_mod.PHASE_SETTLING)
        out[idx].room_temp = float(last_settle_room)
    return out


def _sidC_identify(samples, **cfg):
    sid = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig(**cfg))
    sid.samples = list(samples)
    return sid.identify()


class _sidC_Scaled(np.ndarray):
    """What the forced solve returns: identify() divides it by its column scale
    to undo the equilibration, and that division yields the chosen vector exactly."""

    def __truediv__(self, other):
        return np.array(self._sidC_target, dtype=float)


@contextlib.contextmanager
def _sidC_forced_solve(target):
    """The first np.linalg.solve call (identify()'s normal-equation solve) returns
    ``target`` once unscaled; later calls reach numpy unchanged."""
    real = np.linalg.solve
    calls = [0]

    def fake(a, b, *args, **kwargs):
        calls[0] += 1
        if calls[0] == 1:
            arr = np.zeros(len(target)).view(_sidC_Scaled)
            arr._sidC_target = list(target)
            return arr
        return real(a, b, *args, **kwargs)

    np.linalg.solve = fake
    try:
        yield calls
    finally:
        np.linalg.solve = real


def _sidC_forced(target, samples=None, **cfg):
    """identify() over clean plant data with the solve forced to ``target`` =
    [UA/C, 1/C, intercept, drift column]. The default window has a two-sample
    settle, so the settle cross-check (it needs three) is not what decides."""
    if samples is None:
        samples = _sidC_plant(settle_n=2)
    with _sidC_forced_solve(target) as calls:
        res = _sidC_identify(samples, **cfg)
    if calls[0] < 1:
        raise AssertionError("identify() never reached its normal-equation solve")
    return res


# --- 501a5e7cda702183: the drift term is subtracted from the intercept --------
def _sidC_drift_out_of_gains() -> bool:
    # A sensor drifting +0.01 C/h on a 0.3 kW house: the gains come back clean
    # (baseline 0.30000005, completed); without the subtraction the intercept
    # keeps the drift, and the settle cross-check refuses the window.
    r = _sidC_identify(_sidC_plant(drift=0.01))
    return (r.completed and r.reason == "ok" and r.internal_gains_kw is not None
            and abs(r.internal_gains_kw - 0.3) < 1e-3)


# --- 20cde1046cbd5681: gains of exactly 2.0 kW are admitted ---------------------
def _sidC_gains_upper_edge() -> bool:
    # UA/C 1/8, 1/C 1/4 (C = 4), intercept 1/2 -> gains exactly 2.0 kW, drift 0.
    r = _sidC_forced([0.125, 0.25, 0.5, 0.0])
    return r.completed and r.reason == "ok" and r.internal_gains_kw == 2.0


# --- 6cfdb101dc87a6ea: gains of exactly -0.5 kW are admitted (and clip to 0) ----
def _sidC_gains_lower_edge() -> bool:
    # intercept -1/8, C = 4 -> gains exactly -0.5 kW: inside the band, clips to 0.0.
    r = _sidC_forced([0.125, 0.25, -0.125, 0.0])
    return r.completed and r.reason == "ok" and r.internal_gains_kw == 0.0


# --- d203230963349f60: a small negative gains fit is published as 0 -------------
def _sidC_gains_clip() -> bool:
    # A house whose free heat is -0.3 kW (a real fit, no double): inside the
    # band, so admitted, and published clipped to 0.0 (mutant: -0.29999998).
    r = _sidC_identify(_sidC_plant(gains=-0.3))
    return r.completed and r.reason == "ok" and r.internal_gains_kw == 0.0


# --- 5654f855fcc27724: the excursion credited is the drift-corrected one --------
def _sidC_excursion_drift_corrected() -> bool:
    # A 0.1 kW step (room moves ~0.06 C) read by a sensor drifting 0.015 C/h
    # (~0.07 C over the window): the drift-corrected excursion is no larger than
    # the drift's own span, so the window earns confidence exactly 0.0. Crediting
    # the uncorrected (drift-inflated) excursion instead gives 0.133.
    r = _sidC_identify(_sidC_plant(drift=0.015, q=0.1))
    return r.completed and r.reason == "ok" and r.confidence == 0.0


# --- 4593852cf3862b3c: tau of exactly 0.1 h is admitted -------------------------
def _sidC_tau_lower_edge() -> bool:
    # UA/C 10 -> tau = 1/10 (the same double as the literal 0.1); C = 1/4, UA 2.5.
    r = _sidC_forced([10.0, 4.0, 2.0, 0.0])
    return (r.completed and r.reason == "ok" and r.time_constant_hours == 0.1
            and r.heat_loss_kw_per_c == 2.5)


# --- 784e362919d88a92: UA of exactly 5.0 kW/C is admitted -----------------------
def _sidC_ua_upper_edge() -> bool:
    # UA/C 5/4, 1/C 1/4 -> C = 4, UA exactly 5.0, tau 0.8.
    r = _sidC_forced([1.25, 0.25, 0.125, 0.0])
    return r.completed and r.reason == "ok" and r.heat_loss_kw_per_c == 5.0


# --- a5b06d898bf0ba03: a drift equal to its prior skips the settle cross-check --
def _sidC_drift_at_prior_skips_crosscheck() -> bool:
    # Drift column 1/256 over UA/C 1/8 -> fitted drift exactly 1/32 C/h, and the
    # prior set to 1/32: not below it, so the settle cross-check does not run.
    # The full six-sample settle is there: run, it disagrees (UA 0.5 fitted
    # against the settle's ~0.16) and refuses.
    r = _sidC_forced([0.125, 0.25, 0.1, 0.00390625], samples=_sidC_plant(),
                     sensor_drift_prior_c_per_h=0.03125)
    return (r.completed and r.reason == "ok" and r.sensor_drift_c_per_h == 0.03125)


# --- c51115b0104a8bf5: a settle dT of exactly 1e-6 C skips the cross-check ------
def _sidC_settle_dt_guard() -> bool:
    # The last settle reading is 1e-6 C above a 0 C outdoor, so den = 1e-6
    # exactly, a difference of two given floats. The baseline skips the
    # cross-check and completes: fit drift 0.0147 < prior 0.02, noise 0.022
    # against a 0.140 refusal threshold (margins, not ulps). Dividing by den
    # refuses the window.
    r = _sidC_identify(_sidC_plant(last_settle_room=1e-6))
    return r.completed and r.reason == "ok"


# --- 4593852c's and 784e3629's line, the other edges: tau of exactly 200 h and
# UA of exactly 0.01 kW/C are admitted (the line's other CMP_BOUND sites, one anchor)
def _sidC_tau_upper_edge() -> bool:
    # UA/C 1/200, 1/C 1/4 -> C = 4, UA 0.02, tau exactly 200.0.
    r = _sidC_forced([0.005, 0.25, 0.125, 0.0])
    return r.completed and r.reason == "ok" and r.time_constant_hours == 200.0


def _sidC_ua_lower_edge() -> bool:
    # UA/C 1/100, 1/C 1 -> C = 1, UA exactly 0.01, tau 100.
    r = _sidC_forced([0.01, 1.0, 0.125, 0.0])
    return r.completed and r.reason == "ok" and r.heat_loss_kw_per_c == 0.01


_sidC_PINS = (
    ("501a5e7c drift subtracted from gains (D3-wave-501a5e7cda702183)", _sidC_drift_out_of_gains),
    ("20cde104 gains 2.0 kW edge admitted (D3-wave-20cde1046cbd5681)", _sidC_gains_upper_edge),
    ("6cfdb101 gains -0.5 kW edge admitted (D3-wave-6cfdb101dc87a6ea)", _sidC_gains_lower_edge),
    ("d2032309 negative gains clip to zero (D3-wave-d203230963349f60)", _sidC_gains_clip),
    ("5654f855 excursion drift-corrected (D3-wave-5654f855fcc27724)", _sidC_excursion_drift_corrected),
    ("4593852c tau 0.1 h edge admitted (D3-wave-4593852cf3862b3c)", _sidC_tau_lower_edge),
    ("784e3629 UA 5.0 edge admitted (D3-wave-784e362919d88a92)", _sidC_ua_upper_edge),
    ("4593852c/784e3629 line: tau 200 h edge admitted", _sidC_tau_upper_edge),
    ("4593852c/784e3629 line: UA 0.01 edge admitted", _sidC_ua_lower_edge),
    ("a5b06d89 drift at prior skips settle check (D3-wave-a5b06d898bf0ba03)", _sidC_drift_at_prior_skips_crosscheck),
    ("c51115b0 settle dT 1e-6 skips settle check (D3-wave-c51115b0104a8bf5)", _sidC_settle_dt_guard),
)


def _sidC_pins() -> dict[str, bool]:
    return {name: _money_safe(fn) for name, fn in _sidC_PINS}


# --- R11-D3-PINS-sysid, part D
# Part D survivor pins for sysid.py: _lm_solve and SystemIdentification.identify_slab.


_sidD_NOW = datetime(2026, 1, 15, 23, 30, tzinfo=timezone.utc)


def _sidD_sid(prior=None, n_settle=2, n_step=8, n_relax=12, dt=0.5, dts=None,
              g=0.3, bad_row=None):
    """An armed SystemIdentification on the shipped declared slab plant, its samples rolled
    through the module's own two-state rollout (the D3-g36 probes' slab_sid)."""
    p = ThermalParameters()
    p.two_zone_enabled = False
    ms, ks = float(p.slab_thermal_mass), float(p.slab_heat_transfer)
    ua0, cr0 = float(p.heat_loss_coefficient), float(p.room_thermal_mass)
    sid = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig())
    sid.arm(_sidD_NOW)
    sid._slab_pair = (ms, ks)
    sid._slab_prior = prior if prior is not None else (ua0, cr0)
    sid._two_zone_plant = None
    n = n_settle + n_step + n_relax
    powers = np.array([0.5] * n_settle + [4.0] * n_step + [0.0] * n_relax, float)
    dt_arr = np.full(n - 1, dt) if dts is None else np.asarray(dts, float)
    outd = np.zeros(n)
    rooms = np.asarray(sysid_mod._simulate_slab_path(ua0, cr0, g, ms, ks, 20.0, outd[:-1],
                                                 powers[:-1], dt_arr, None), float)
    phases = ([sysid_mod.PHASE_SETTLING] * n_settle + [sysid_mod.PHASE_STEP] * n_step
              + [sysid_mod.PHASE_RELAX] * n_relax)
    when, out = _sidD_NOW, []
    for i in range(n):
        out.append(sysid_mod.SysIdSample(when, float(rooms[i]), 0.0, float(powers[i]), phases[i]))
        if i < n - 1:
            when += timedelta(hours=float(dt_arr[i]))
    if bad_row is not None:
        out[3].room_temp = bad_row
    sid.samples = out
    return sid


def _sidD_cfg():
    return ThermalParameters()


def _sidD_full_solve_band():
    # 3-parameter full solve whose unconstrained optimum is log UA = log(1e3): the iterate
    # must stay projected onto the UA band's top, log(1e2). Calls _lm_solve directly (a
    # full identify_slab fit runs unbounded under the mutant).
    target = np.array([np.log(1e3), 0.0, 0.0])
    x, _ = sysid_mod._lm_solve(lambda v: v - target, np.zeros(3))
    return abs(float(x[0]) - sysid_mod.SLAB_LOG_UA_HI) < 1e-9


def _sidD_single_clip():
    # profiled 2-parameter solve with clip=(1, -5, 10) and optimum 20 at index 1: held at 10.
    t = np.array([0.0, 20.0])
    x, _ = sysid_mod._lm_solve(lambda v: v - t, np.zeros(2), clip=(1, -5.0, 10.0))
    return abs(float(x[1]) - 10.0) < 1e-9


def _sidD_no_uphill_step():
    # residual atan(x) from x0=2: the first Gauss-Newton step overshoots to |x|~3.5 and raises
    # the cost; one iteration may only return a point no worse than the start.
    x0 = np.array([2.0])
    start = float(np.arctan(x0) @ np.arctan(x0))
    _, cost = sysid_mod._lm_solve(lambda v: np.arctan(v), x0, max_iter=1, clip=None)
    return cost <= start


def _sidD_six_samples_fit():
    # 6 usable samples (1 settle, 2 step, 3 relax) is enough: the fit completes.
    return _sidD_sid(n_settle=1, n_step=2, n_relax=3).identify_slab().completed is True


def _sidD_five_samples_reason():
    r = _sidD_sid(n_settle=1, n_step=2, n_relax=2).identify_slab()
    return (not r.completed) and r.reason == "not enough samples"


def _sidD_short_interval_is_gap():
    # one 3.6 s interval (dt = 1e-3 h) on a 22-sample night is a cadence gap: refused.
    d = np.full(21, 0.5)
    d[5] = 1e-3
    r = _sidD_sid(dts=d).identify_slab()
    return (not r.completed) and r.reason.startswith("slab mode too slow")


def _sidD_two_hour_interval_ok():
    # one interval of exactly 2.0 h is not a cadence gap: the fit completes.
    d = np.full(21, 0.5)
    d[5] = 2.0
    return _sidD_sid(dts=d).identify_slab().completed is True


class _sidD_Stop(Exception):
    pass


def _sidD_zero_ua_prior():
    # an arm-time UA prior of 0.0 still hands the solver three seeds whose residual is finite
    # (the mutant's log(0) seed raises ValueError in the rollout). The solver is replaced by a
    # recorder that evaluates the seed and stops: a full fit from the log(1e-3) seed runs
    # unbounded under the sibling band-projection mutant 5104733d.
    p = _sidD_cfg()
    sid = _sidD_sid(prior=(0.0, float(p.room_thermal_mass)))
    seen = []

    def record(residual, x0, *a, **k):
        v = residual(np.asarray(x0, float))
        seen.append(bool(np.all(np.isfinite(x0))) and math.isfinite(float(v @ v)))
        if len(seen) == 3:
            raise _sidD_Stop()
        return np.asarray(x0, float), float(v @ v)

    real = sysid_mod._lm_solve
    sysid_mod._lm_solve = record
    try:
        sid.identify_slab()
    except _sidD_Stop:
        pass
    finally:
        sysid_mod._lm_solve = real
    return seen == [True, True, True]


def _sidD_tiny_cr_prior():
    # C_r prior 0.003 kWh/K puts every seed under the 1e-2 floor; published total capacity is
    # slab 5.0 + 0.01 = 5.01 (mutant 5.001: a 1.8e-3 relative move; tolerance 1e-6 relative).
    p = _sidD_cfg()
    r = _sidD_sid(prior=(float(p.heat_loss_coefficient), 0.003)).identify_slab()
    return r.completed and abs(r.thermal_mass_kwh_per_c - 5.01) / 5.01 < 1e-6


def _sidD_overflow_row_reason():
    # one room reading of 1e160 makes every multi-start cost non-finite: refused "fit failed"
    # (the mutant keeps a non-finite tie and refuses on plausible bounds instead).
    with np.errstate(all="ignore"):
        r = _sidD_sid(bad_row=1e160).identify_slab()
    return (not r.completed) and r.reason == "fit failed"


def _sidD_safe(fn):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return bool(fn())
    except Exception:
        return False


def _sidD_pins() -> dict[str, bool]:
    table = [
        ("5104733d full-solve UA band projection (D3-wave-5104733df3085998)", _sidD_full_solve_band),
        ("440c0a6d slab fit admits 6 samples (D3-wave-440c0a6d5ee72d19)", _sidD_six_samples_fit),
        ("809e8d14 slab 5-sample refusal reason (D3-wave-809e8d14f04e1127)", _sidD_five_samples_reason),
        ("0137ee1f slab 3.6 s interval is a gap (D3-wave-0137ee1f014fb759)", _sidD_short_interval_is_gap),
        ("24aa39e8 slab 2.0 h interval admitted (D3-wave-24aa39e8c4c6d26a)", _sidD_two_hour_interval_ok),
        ("ae8f8435 slab zero UA prior fits (D3-wave-ae8f84354933d191)", _sidD_zero_ua_prior),
        ("9460d380 slab C_r seed floor capacity (D3-wave-9460d3802a8903d6)", _sidD_tiny_cr_prior),
        ("de6bbadf slab non-finite night fit failed (D3-wave-de6bbadf1499bae9)", _sidD_overflow_row_reason),
        ("373207a8 _lm_solve single-parameter clip (D3-wave-373207a8e12c37c5)", _sidD_single_clip),
        ("291748b4 _lm_solve rejects uphill step (D3-wave-291748b42a54c1f6)", _sidD_no_uphill_step),
    ]
    return {name: _sidD_safe(fn) for name, fn in table}


def main() -> int:
    R = Results("Guard pins (#805 non-coordinator)")
    R.check(
        "an idle interval teaches the tank cooling rate",
        _idle_cooling_learned(),
        "async_learn_cooling must run when the tank was not heated",
    )
    R.check(
        "a wood-coil install captions the hot-water tank",
        _coil_caption_present(),
    )
    R.check(
        "a tz-aware wood slot against naive stamps still places energy",
        _aware_slot_on_naive_stamps(),
        "aware-vs-naive comparison raises unless the stamp is stripped",
    )
    R.check(
        "a tenfold hour does not remain tenfold in the learned shape",
        _spike_rail_holds(),
        "the rail must flatten a data-error spike",
    )
    R.check(
        "a legionella run-up stops once the ordinary floor already covers it",
        _runup_stops_at_the_ordinary_floor(),
        "need <= floor_temps[m] must break the backward walk",
    )
    R.check(
        "a starting guess below a pinned bound is lifted to the bound",
        _pinned_guess_respects_the_lower_bound(),
        "the lower clamp of _seed_pinned_guess must bind",
    )
    R.check(
        "an unchanged ceiling signature does not re-raise the notice",
        _ceiling_notice_is_deduplicated(),
        "the signature guard in check_ceiling must stop the Repairs issue "
        "being re-created on every tick",
    )
    R.check(
        "a draw is folded, and skipped while external heat drives the tank",
        _draw_folded_only_without_external_heat(),
        "the _external_heat_active() guard in async_fold_draw_stats must "
        "skip exactly the wood-driven intervals",
    )
    R.check(
        "the disinfection write-failed notice is raised once and cleared once",
        _write_failed_notice_is_memoised(),
        "the write_failed_notice memo in _drive_switch must stop a Repairs "
        "call on every cycle whose state did not change",
    )
    for name, ok in _gchv_night_mode_pins().items():
        R.check(f"#1913 GCHV {name}", ok)
    for name, ok in _service_dispatch_pins().items():
        R.check(f"R9-SW-2 {name}", ok)
    for name, ok in _r10_arch_shapes_pins().items():
        R.check(f"R10-ARCH-SHAPES {name}", ok)
    for name, ok in _off_step_notice_pins().items():
        R.check(f"R10-DISINFECTION-STEP-NOTICE {name}", ok)
    for name, ok in _space_scope_caps_pins().items():
        R.check(f"R11-OUTSIDE-HONEST-STARTS-RUNS {name}", ok)
    # R11-D3-PINS-plant pins (#3755)
    for name, ok in _plant_pins().items():
        R.check(name, ok)
    for name, ok in _valve_batch_params_pins().items():
        R.check(name, ok)
    for name, ok in _money_pins().items():
        R.check(f"R11-D3-PINS-money {name}", ok)
    for part in (_sidA1_pins, _sidA2_pins, _sidB_pins, _sidC_pins, _sidD_pins):
        for name, ok in part().items():
            R.check(f"R11-D3-PINS-sysid {name}", ok)
    return R.close("GUARD PIN CHECKS")


if __name__ == "__main__":
    raise SystemExit(main())
