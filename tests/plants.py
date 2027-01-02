"""Shared fixture plants of tests/features.py and the seam scripts (R11-ARBITER-PLANT).

Every statement below moved here byte-identical from tests/features.py or a seam script; each extraction appends its statements in their order there.
Nothing here runs a check, reads `R`, or patches a production module at import.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from harness import SEPARATE_TANK, learners_of, FakeHass, FakeState, Results, UTC, SHIPPED_CATALOGUES, TRANSLATED_LANGS, minutes_ago, with_config, with_rows, _LC_DATA
import numpy as np
import math
from heatpump_optimizer.entry_config import EntryConfig
import solve_state  # noqa: E402,F401  (setters for the pipeline's read-only names)
from heatpump_optimizer import flow_lift, published_plan, pump_mode, pump_signals
from heatpump_optimizer.accuracy import AccuracyTracker
from heatpump_optimizer.pump_signals import PumpSignals
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer.thermal_model import (
    ThermalModel, ThermalParameters, ThermalState, WeatherSeries)
from harness import FakeEntry as _r9f13_entry  # noqa: E402
from heatpump_optimizer import const as _r9f13_const  # noqa: E402
from heatpump_optimizer.optimizer import optimize_in_process as _r9f13_solve  # noqa: E402
from types import SimpleNamespace
from heatpump_optimizer import mixing_valve as _mv  # noqa: E402
from heatpump_optimizer import thermal_model as _ct_tm  # noqa: E402
from harness import FakeEntry, FakeHass
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from datetime import datetime, timezone as _tz_wf
import asyncio as _pa_aio  # noqa: E402
from types import SimpleNamespace as _PaNS  # noqa: E402
from heatpump_optimizer import pump_arbiter as _pa  # noqa: E402
from heatpump_optimizer import pump_arbiter as _sa_pa  # noqa: E402
from harness import FakeEntry as _pa_entry  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO as _PA_AUTO, MODE_OFF as _PA_OFF  # noqa: E402
from heatpump_optimizer import off_restore as _pa_or  # noqa: E402
from homeassistant.util import dt as _r11ar_dt  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult as _r11ar_Result  # noqa: E402
from heatpump_optimizer import duty_legs as _ds_legs  # noqa: E402
from pathlib import Path as _DsPath  # noqa: E402
import asyncio as _cp_aio  # noqa: E402
from types import SimpleNamespace as _CpNS  # noqa: E402
from harness import FakeEntry as _CpEntry  # noqa: E402
from heatpump_optimizer import coordinator as _cp_cmod  # noqa: E402
from heatpump_optimizer import draw_range as _cp_dr  # noqa: E402
from heatpump_optimizer import sysid as _cp_sid  # noqa: E402
import asyncio as _fb_aio  # noqa: E402
import random as _fb_random  # noqa: E402
from heatpump_optimizer import pump_arbiter as _fb_pa  # noqa: E402
from heatpump_optimizer import draw_range as _mr_dr  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner, _DhwPlanContext
from dataclasses import replace as _dhw_store_with  # noqa: E402
from heatpump_optimizer import off_restore as _pa_orr  # noqa: E402
import itertools as _r11ar_it  # noqa: E402
import json as _r11ar_json  # noqa: E402
import golden as _r11ar_golden  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO as _R11AR_AUTO, MODE_OFF as _R11AR_OFF  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _R11arCoord  # noqa: E402
from heatpump_optimizer.inputs import InputReader as _r11ar_Reader  # noqa: E402
import heatpump_optimizer.optimizer as _hsr_om  # noqa: E402
from heatpump_optimizer.thermal_model import (  # noqa: E402
    MIN_RUNNING_DRAW_KW as _HSR_RUNS_AT,
    ThermalModel as _HsrTM,
    ThermalParameters as _HsrTP,
    ThermalState as _HsrTS,
)


_R9F13_NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)


def _r9f13_make(entry_id: str, extra: dict | None = None):
    """One coordinator on injected series, its three fetches no-ops.

    The same rig the round-9 leads harness built: deterministic hourly
    prices and flat weather, so a cycle runs a real solve without the
    network. The caller freezes the clock.
    """
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    entry = _r9f13_entry(
        data={
            _r9f13_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            _r9f13_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
            **(extra or {}),
        },
        entry_id=entry_id,
    )
    coord = Coord(hass, entry)
    coord._prices = [
        {
            "total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
            "starts_at": (_R9F13_NOW + timedelta(hours=h - 2)).isoformat(),
            "level": "NORMAL",
        }
        for h in range(50)
    ]
    coord._weather_forecast = [
        {
            "datetime": (_R9F13_NOW + timedelta(hours=h)).isoformat(),
            "temperature": -5.0,
            "wind_speed": 3.0,
            "precipitation": 0.0,
            "humidity": 85.0,
        }
        for h in range(48)
    ]

    async def _r9f13_noop(*_a, **_k):
        return None

    coord._fetch_tibber_prices = _r9f13_noop
    coord._fetch_weather_forecast = _r9f13_noop
    coord._fetch_solar_forecast = _r9f13_noop
    return hass, entry, coord


async def _r9f13_inline(hass, optimizer, inputs):
    """The #511 in-process fallback, forced: a patched optimizer must be
    the one that solves, which the worker process would re-import."""
    return _r9f13_solve(optimizer, inputs)


# The issue's MFS 600 S, per the manufacturer manual (carry 4, item 1): 504 l of
# heating water, a 40 l coil, and an ErP standing loss of 111 W at 65 C. That
# gives a UA of 111/45 W/K, entered as the cooling rate at the code's 25 K.
_CT_UA_KW = 0.111 / 45.0


_CT_RATE = _CT_UA_KW * 25.0 / (_ct_tm.WATER_SPECIFIC_HEAT * 544.0)


def _ct_params(combi=True, eps=0.85, potable=40.0, **kw):
    base = dict(buffer_tank_volume=504.0, mixing_valve_mode=_mv.MODE_SMART_WRITE,
                valve_write_configured=True, dhw_enabled=True, dhw_tank_volume=200.0, buffer_cooling_rate=_CT_RATE)
    base.update(kw)
    try:
        return ThermalParameters(one_store=combi, dhw_effectiveness=eps if combi else 1.0,
                                 combi_potable_volume_l=potable, **base)
    except TypeError:
        return None


# The flux exchange, end to end: the joint solve's store meets the hot-water
# requirement the space side drains; with no exchange rounds it does not.
_CT_PRICES = np.full(96, 1.5)


_MR_MIN, _MR_PMAX = 0.6, 3.0


_T2_DATA = {"tibber_token": "x", "weather_entity": "weather.home"}


def _t2_coord(**config):
    """A live coordinator over the fake bus, with config overrides applied."""
    return HeatPumpOptimizerCoordinator(
        FakeHass(), FakeEntry(data=dict(_T2_DATA, **config))
    )


def solved_slice(result, action=None, **kw):
    """``published_plan.solved_payload`` for ``result`` on an install that sets nothing, with its entities' rows; ``kw`` replaces an argument."""
    given = {"active": (False, False), "params": ThermalParameters(), "dt_hours": 0.25,
             "dhw_accuracy": AccuracyTracker(), "source_field": {}, "cooling": False, **kw}
    return with_rows(published_plan.solved_payload(result, action or {}, **given))


def plan_views_of(coord, result, action=None, *, cooling=False):
    """The two plans ``coord`` publishes for ``result`` while ``action`` runs, rows included, read off its whole
    payload, so the arguments the assembler hands ``published_plan`` are under test with them."""
    kept = coord._optimization_result, coord._current_action, coord._pump_signals
    coord._optimization_result, coord._current_action = result, action or {}
    if cooling:
        coord._pump_signals = _dhw_store_with(coord._pump_signals, mode=pump_mode.capability("cooling"))
    try:
        data = with_rows(coord._build_data_dict())
    finally:
        coord._optimization_result, coord._current_action, coord._pump_signals = kept
    return {key: data[key] for key in ("space_plan", "dhw_plan")}


def _t2_quarterly(day, base=1.0):
    """The same day at 15-minute resolution, all 96 marks present."""
    return [
        {
            "starts_at": f"{day}T{h:02d}:{15 * q:02d}:00",
            "total": base + 0.5 * (h % 6) + 0.1 * q,
        }
        for h in range(24)
        for q in range(4)
    ]


_PA_T0 = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)


_PA_TUYA = ("Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW")


_PA_MODBUS = ("Off", "Cool + DHW", "Heat + DHW")


def _pa_result(duties):
    """A plan of 15-min steps from ``duties`` ('s', 'd', 'b', '-')."""
    return _PaNS(
        timestamps=[_PA_T0 + timedelta(minutes=15 * i) for i in range(len(duties))],
        power_schedule=[1.5 if c in "sb" else 0.15 if c == "x" else 0.0 for c in duties],
        dhw_power_schedule=[2.0 if c in "dbx" else 0.0 for c in duties],
        optimal_setpoints=[21.0 for _ in duties],
    )


_PA_IDS = __import__("itertools").count()


_ML_OFF = {"mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0}  # the minimum mode legs off (R11-OWNER-MODE-LEGS): its users pin the split alone


async def _run_supply(coro):
    """EntryTasks.run for a wiring built by hand."""
    await coro


def _entry_tasks():
    from heatpump_optimizer.entry_tasks import EntryTasks
    return EntryTasks(FakeHass(), object())


class _PaCoord:
    def __init__(self, options, duties="dds-", flow=True, duty="control"):
        self.tasks = _entry_tasks()
        self.hass = FakeHass({
            "select.pump_mode": FakeState("Heating + DHW", attributes={"options": list(options)}),
            "number.dhw_set": FakeState("53", attributes={"min": 40, "max": 63}),
            "number.water_set": FakeState("53", attributes={"min": 25, "max": 63}),
        })
        self._config = EntryConfig.from_mapping({
            "pump_duty_mode": duty,
            "heat_pump_mode_entity": "select.pump_mode",
            "dhw_setpoint_entity": "number.dhw_set",
            "space_setpoint_entity": "number.water_set",
            "space_setpoint_unit": "flow" if flow else "indoor", **_ML_OFF,
        })
        self._mode = _PA_AUTO
        self.stale = False
        self._current_action = {"mode": "eco"}
        self._optimization_result = _pa_result(duties)
        self._thermal_model = _PaNS(
            params=_PaNS(min_electrical_power=0.4), curve_flow_temp=lambda _o: 34.2
        )
        # No disinfection cycle: the arbiter reads the cycle's temperature only on a cycle step.
        self._thermal_params = _PaNS(dhw_setpoint=48.0, dhw_tank_setpoint=48.0, dhw_max_temp=48.0, dhw_everyday_max_c=48.0, dhw_cycle_temp=None, min_electrical_power=0.4, max_electrical_power=None, **SEPARATE_TANK)
        self._current_state = _PaNS(outdoor_temperature=2.0)
        # One store key per coordinator: the storage stub outlives FakeHass.
        # A FakeEntry, weak-referenceable as a real entry is: off_restore
        # keys its record on it (R10-ARBITER-OFF-RESTORE).
        self.entry = _pa_entry(entry_id=f"pa{next(_PA_IDS)}")
        self.set_modes = []

    def _plan_is_stale(self):
        return self.stale

    @property
    def effective_config(self):
        # setpoint_check.evaluate reads the published views (#1739).
        return self._config

    @property
    def thermal_params(self):
        return self._thermal_params

    def arbiter_inputs(self):
        # Every field read live, so a test that reaches into the stub's
        # privates (a disinfection hold, a meter sample, the unload latch)
        # is seen by the next pass, exactly as the real coordinator's
        # published builder reads its own.
        return _pa.ArbiterInputs(
            hass=self.hass,
            entry=self.entry,
            config=self._config,
            mode=self._mode,
            plan=self._optimization_result,
            plan_stale=self.stale,
            entry_released=getattr(self, "_entry_released", False),
            state=self._current_state,
            thermal=self._thermal_model,
            params=self._thermal_params,
            action=self._current_action,
            measured_power_kw=getattr(self, "_measured_power", None),
            disinfecting=getattr(
                getattr(getattr(self, "_legionella", None), "disinfect", None),
                "memo", None,
            ) is True,
            opt_config=getattr(self, "opt", None),
        )

    async def async_set_mode(self, mode):
        self.set_modes.append(mode)
        self._mode = mode

    def device(self, entity, value):
        self.hass.states.get(entity).state = value

    def writes(self):
        return [(d, sv, (data or {}).get("option", (data or {}).get("value")))
                for d, sv, data in self.hass.services.calls]


def _pa_run(coord, minutes):
    _pa_aio.run(_pa.apply(coord, _PA_T0 + timedelta(minutes=minutes)))


def _pa_own(coord, signals):
    held = _pa.own(coord, signals)
    return _pa_aio.run(held) if _pa_aio.iscoroutine(held) else held


# The lock-in (P2): the arbiter's own DHW-only write must not reach the next
# solve as "the pump cannot heat", or no plan ever writes Heating + DHW back.
_pa_dhw = PumpSignals(mode=pump_mode.MODES[pump_mode.MODE_DHW], mode_observed=True)


def _pa_settled(coord, minutes=0):
    """Run one pass and report back exactly what was written, as a device would."""
    _pa_run(coord, minutes)
    for domain, _svc, data in coord.hass.services.calls:
        value = data.get("option", data.get("value"))
        coord.device(data["entity_id"], str(value))
    coord.hass.services.calls.clear()


_pa_heat = PumpSignals(mode=pump_mode.MODES[pump_mode.MODE_HEAT], mode_observed=True)


def _pa_space(coord):
    """The values written to the space set-point, in order."""
    return [data["value"] for _d, _sv, data in coord.hass.services.calls
            if data.get("entity_id") == "number.water_set"]


def _pa_turn_off(coord):
    """The coordinator's own path into Off: the hook's restore, then the mode, then a pass."""
    coord.entry.runtime_data = coord
    sent = _pa_aio.run(_pa_or.async_mode_change(coord.hass, coord.entry, coord._config, coord._mode, _PA_OFF))
    coord._mode = _PA_OFF
    _pa_run(coord, 45)
    return sent


_R11AR_T0 = datetime(2026, 1, 10, 6, 0, tzinfo=_r11ar_dt.DEFAULT_TIME_ZONE)  # dhw_windows is local


def _r11ar_plan(duties, start=_R11AR_T0):
    """The harness's own solve result: 's' space 1.5 kW, 'd' hot water 2 kW, '-' idle, from ``start``."""
    n = len(duties)
    return _r11ar_Result(
        power_schedule=[1.5 if c in "sb" else 0.0 for c in duties],
        room_temp_trajectory=[21.0] * n, slab_temp_trajectory=[21.0] * n,
        timestamps=[start + timedelta(minutes=15 * i) for i in range(n)], prices=[1.0] * n,
        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
        optimal_setpoints=[21.0] * n, status="ok",
        dhw_power_schedule=[2.0 if c in "db" else 0.0 for c in duties],
    )


_SA_T0 = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)


from homeassistant.util import dt as _sh_dt_util  # noqa: E402


class _ShClock:
    """``dt_util.now`` and ``utcnow`` at a minute of the day; the one patch."""

    def __enter__(self):
        self.real = _sh_dt_util.now, _sh_dt_util.utcnow
        self.to(0)
        return self

    def to(self, minute):
        self.at = _SA_T0 + timedelta(minutes=minute)
        _sh_dt_util.now = lambda *a, **k: self.at
        _sh_dt_util.utcnow = lambda: self.at

    def __exit__(self, *_exc):
        _sh_dt_util.now, _sh_dt_util.utcnow = self.real


# Rule three: an ON that starts a run the plan ends within MIN_RUN is skipped,
# except on a hot-water step whose tank is below its minimum or under a
# disinfection hold (``supply_hold.tank_reason``, the early cut-off's own).
def _sh_inputs(minute, *, dhw=False, cold=False, disinfecting=False, state="off", nodhw=False):
    hass = FakeHass({"switch.hp": FakeState(state, last_updated=_SA_T0 - timedelta(hours=1))})
    plan = SimpleNamespace(
        timestamps=[_SA_T0, _SA_T0 + timedelta(minutes=15)],
        power_schedule=[0.0 if dhw else 1.5, 0.0], dhw_power_schedule=[1.5 if dhw else 0.0, 0.0])
    return lambda: _sa_pa.ArbiterInputs(
        hass=hass, config={"heat_pump_switch_entity": "switch.hp"}, mode="auto", plan=plan,
        plan_stale=False, entry_released=False,
        state=SimpleNamespace(dhw_temperature=40.0 if cold == "edge" else 35.0 if cold else 50.0),
        thermal=None, params=SimpleNamespace(dhw_min_temp=40.0, min_electrical_power=None, max_electrical_power=None, **SEPARATE_TANK) if nodhw else SimpleNamespace(dhw_enabled=True, dhw_store=SimpleNamespace(store_temp_for_tap=float), dhw_min_temp=40.0, min_electrical_power=None, max_electrical_power=None, **SEPARATE_TANK),
        action={"heat_pump_on": True}, measured_power_kw=None, disinfecting=disinfecting)


# boost.BoostState with nothing pressed: no boost live, no full block.
_sh_none = SimpleNamespace(active=lambda _c, _n: False, full_block=lambda _n=None: False)


# A hot water -> heating mode write while the compressor runs stops it on some
# pumps (Bankaifan, pull request 3420). Part A observes, estimates, persists
# and publishes; the planner's read of it is R10-DUTY-SWITCH-PLANNER-PRICE's
# section. The learner is driven directly
# with the install's own table, then through ``pump_arbiter.apply`` and the
# listener ``duty_switch`` arms.
_DS_T0 = datetime(2026, 1, 10, 0, 0, tzinfo=UTC)


_DS_OPTS = ("Heating", "DHW (Hot Water)", "Heating + DHW")


# The count gates' inputs, read at the mode write. Where the space set-point
# is a water temperature (unit return or flow) and a return sensor reads, the
# heated test is the inlet over the command's set-point, at ``HEATED_MARGIN_K``
# exactly. On a return unit that command is the 55 degC heating ceiling here; on
# a flow unit it is the swap's settled write (R11-OWNER-STEP-KICK), read from
# the run. On the default indoor unit the set-point is the planned room temperature (21),
# which any running pump's return exceeds. There, and without a return sensor,
# the test is the age of the replaced mode record at ``SOURCE_LEG_MIN_S`` exactly.
def _ds_plan(*steps):
    """A plan of (start second, space kW, hot-water kW) steps."""
    return SimpleNamespace(
        timestamps=[_DS_T0 + timedelta(seconds=s) for s, _space, _dhw in steps],
        power_schedule=[space for _s, space, _dhw in steps], dhw_power_schedule=[dhw for _s, _space, dhw in steps],
        optimal_setpoints=[21.0] * len(steps))


# One leg rule (R10-DUTY-SWITCH-PLANNER-PRICE carry c3ad1545): the planner's
# leg_ends, under the rule the learner's pairs give, reads the legs the
# arbiter serves, exercised in tests/features.py.
_DS_LEG = {"d": _ds_legs.DHW, "s": _ds_legs.SPACE}


# Only the arbiter (reports and reads the split), the sensor (publishes), and
# the coordinator name the module. The coordinator's factory reset voids the
# store, hands the planner's read to solve config (R10-DUTY-SWITCH-PLANNER-PRICE),
# and passes the settled running class (R11-OUTSIDE-HONEST-STARTS-RUNS). Arbiter
# and planner read the estimate through one leg rule.
_ds_pkg = _DsPath("custom_components/heatpump_optimizer")


_CP_T0 = datetime(2026, 1, 10, 23, 0, tzinfo=UTC)


_CP_OPTS = ("Heating", "DHW (Hot Water)", "Heating + DHW")


# -- the experiment's kinds, clocks and gates ---------------------------------
_CP_LEAKY = _cp_sid.HousePlant(ua=0.35, capacity=12.0, gains=0.3)


_CP_TIGHT = _cp_sid.HousePlant(ua=0.12, capacity=4.0, gains=0.3)


_CP_WEE = _cp_sid.HousePlant(ua=0.05, capacity=1.2, gains=0.3)


def _cp_cfg(**kw):
    return _cp_sid.SysIdConfig(**kw)


# -- the coordinator's wiring -------------------------------------------------
_CP_COORD_DATA = {"tibber_token": "x", "weather_entity": "weather.home"}


_CP_PROBE_CFG = {
    "pump_duty_mode": "control", "space_setpoint_unit": "flow",
    "space_setpoint_entity": "number.water_set", "heat_pump_power_entity": "sensor.hp_power",
}


def _cp_coord(samples=482, **config):
    c = _cp_cmod.HeatPumpOptimizerCoordinator(FakeHass(), _CpEntry(data={**_CP_COORD_DATA, **config}))
    learners_of(c).house_heat_loss_samples = samples
    with_config(c, {"system_identification_enabled": True})

    c.arm_system_identification()
    return c


def _cp_sysid_cycle(host):
    async def _unusable(hass, fn, *args):
        raise _cp_cmod.ProcessWorkerUnavailable("features: executor route")

    real, _cp_cmod._await_process = _cp_cmod._await_process, _unusable
    try:
        return _cp_aio.run(host._run_system_identification(np.array([1.0])))
    finally:
        _cp_cmod._await_process = real


_CPD_CAP = _CpNS(plan_writes_power=lambda: False)


def _cp_begin(house, cop=3.0, kind="fit"):
    s = _cp_sid.SystemIdentification(_cp_cfg())
    s.arm(_CP_T0, learner_samples=0 if kind == "fit" else 482, probe=None if kind == "fit" else _cp_dr.DrawRange())
    s.phase, s._baseline_temp = _cp_sid.PHASE_SETTLING, 21.0
    s._begin_step_phase(_CP_T0, 2.0, 5.0, cop, house)
    return s.phase == _cp_sid.PHASE_STEP, s._step_power, s.phase


class _CpOnCfg(dict):
    system_identification_enabled = True


_FB_T0 = datetime(2026, 1, 12, 8, 0, tzinfo=UTC)


_FB_SET = "number.fb_return_set"


_FB_RETURN = "sensor.fb_return"


_FB_IDS = __import__("itertools").count()


_FB_LIMIT_KEYS = ("space_setpoint_low_limit_entity", "space_setpoint_high_limit_entity")


_FB_LIMITS = ("sensor.fb_low_limit", "sensor.fb_high_limit")


class _FbCoord:
    """The published surface the arbiter reads, with the meter and defrost
    flag the simulation sets each pass."""

    def __init__(self, *, unit="return", power_entity=True, feedback=None, lift=0.5,
                 ceiling=32.0, plan_kw=0.53, step=0.1, mode=None, limits=(None, None)):
        self.tasks = _entry_tasks()
        self.hass = FakeHass({
            _FB_SET: FakeState("26.0", attributes={"min": 15, "max": 45, "step": step}),
            _FB_RETURN: FakeState("25.9", unit="°C"),
        })
        config = {
            "pump_duty_mode": "control", "space_setpoint_entity": _FB_SET,
            "space_setpoint_unit": unit, "heat_pump_return_temp_entity": _FB_RETURN,
            **({"heat_pump_supply_temp_entity": _FB_RETURN} if unit == "flow" else {}),
            "flow_min_lift_k": lift, "flow_heat_c": ceiling,
        }
        # The controller's own limits on the set-point as sensors (a Luxtronik's
        # inputs 10104 and 10103): a FakeState, or a state string, per side.
        for key, entity, limit in zip(_FB_LIMIT_KEYS, _FB_LIMITS, limits):
            if limit is not None:
                config[key] = entity
                self.hass.states.set(entity, limit if isinstance(limit, FakeState)
                                     else FakeState(str(limit), unit="°C"))
        if power_entity:
            config["heat_pump_power_entity"] = "sensor.fb_power"
        if feedback is not None:
            config["space_setpoint_power_feedback"] = feedback
        self._config = EntryConfig.from_mapping(config)
        self._mode = mode or _PA_AUTO
        self._current_action = {"mode": "eco"}
        stamps = [_FB_T0 + timedelta(minutes=15 * i) for i in range(24)]
        plan = list(plan_kw) if isinstance(plan_kw, (list, tuple)) else [plan_kw] * 24
        self._optimization_result = _PaNS(
            timestamps=stamps, power_schedule=plan,
            dhw_power_schedule=[0.0] * 24, optimal_setpoints=[21.0] * 24)
        self._thermal_model = _PaNS(
            params=_PaNS(min_electrical_power=0.53), curve_flow_temp=lambda _o: 34.0)
        self._thermal_params = _PaNS(
            dhw_setpoint=48.0, dhw_tank_setpoint=48.0, dhw_max_temp=48.0, min_electrical_power=0.53, max_electrical_power=2.2,
            **SEPARATE_TANK)
        self._current_state = _PaNS(outdoor_temperature=4.0, room_temperature=21.0)
        # Weak-referenceable, as a real entry is: a space write arms off_restore.
        self.entry = _pa_entry(entry_id=f"fb{next(_FB_IDS)}")
        self.power = None
        self.defrosting = False

    def arbiter_inputs(self):
        return _fb_pa.ArbiterInputs(
            hass=self.hass, config=self._config, mode=self._mode,
            plan=self._optimization_result, plan_stale=False, entry_released=False,
            state=self._current_state, thermal=self._thermal_model,
            params=self._thermal_params, action=self._current_action,
            measured_power_kw=self.power, disinfecting=False, defrosting=self.defrosting)


def _fb_draw_kw(hz):
    return 0.0 if hz <= 0 else 0.5 + (hz - 26.0) * 0.0269


def _fb_bounds(run, inp, level):
    """The lowest and the highest target the loop's limits leave ``run`` with its water at ``level``, °C."""
    return _fb_pa._loop_limits(inp).of(run, level)[1:]


def _fb_ask(held, target, base):
    """The loop wants ``target`` this pass, ``base`` being today's."""
    held.loop.run.due, held.loop.run.base_c = target, base


def _fb_move(held, target, base):
    """That target lands over the slot's record."""
    _fb_ask(held, target, base)
    _fb_pa._loop_landed(held, "space_setpoint", target, held.written.get("space_setpoint"))


def _fb_sim(*, minutes=180, hyst=0.5, stop_hyst=None, clamp=(10.0, 50.0), revert_at=None,
            defrost=(), seed=7, read=False, **coord_kw):
    """Run the controller and the arbiter for ``minutes``; a dict of traces.

    One pass at each minute, plus a listener pass at a random second in about
    a third of the minutes; the physics steps every 10 s. ``revert_at`` (min)
    drops the register to 35.0 degC with the compressor still running (the
    SHI's 600 s volatility); ``defrost`` is a set of minutes the flag reads on;
    ``read``, that the arbiter reads the start hysteresis.
    """
    rng = _fb_random.Random(seed)
    coord = _FbCoord(**coord_kw)
    coord._current_state.space_start_hysteresis_k = hyst if read else None
    held = _fb_pa.state_for(coord)
    held.loaded = True
    stop_hyst = hyst if stop_hyst is None else stop_hyst
    ret, reg, hz, prog = 25.9, 26.0, 0.0, 0.0
    starts, writes, trace, issues_seen = 0, [], [], []
    seen = 0
    for minute in range(minutes):
        passes = [0] + ([rng.randint(5, 55)] if rng.random() < 0.34 else [])
        for second in range(0, 60, 10):
            now = _FB_T0 + timedelta(minutes=minute, seconds=second)
            for at in passes:
                if second <= at < second + 10:
                    coord.power = round(_fb_draw_kw(hz), 3)
                    coord.defrosting = minute in defrost
                    coord.hass.states.get(_FB_RETURN).state = f"{ret:.2f}"
                    _fb_aio.run(_fb_pa._arbitrate(
                        coord, held, coord.arbiter_inputs(), "control",
                        now + timedelta(seconds=at - second)))
                    for _d, _s, data in coord.hass.services.calls[seen:]:
                        if (data or {}).get("entity_id") == _FB_SET:
                            sent = float(data["value"])
                            reg = min(max(sent, clamp[0]), clamp[1])
                            writes.append((minute, sent, round(ret, 2)))
                            coord.hass.states.get(_FB_SET).state = f"{reg:.1f}"
                    seen = len(coord.hass.services.calls)
                    if held.retry:
                        issues_seen.append(minute)
            if revert_at is not None and minute == revert_at and second == 0:
                reg = 35.0
                coord.hass.states.get(_FB_SET).state = "35.0"
            dt = 10.0 / 60.0
            if hz <= 0 and ret <= reg - hyst + 1e-9:
                hz, prog, starts = 52.0, 3.0, starts + 1
            elif hz > 0 and ret >= reg + stop_hyst - 1e-9:
                hz = 0.0
            elif hz > 0 and prog > 0:
                prog -= dt
            elif hz > 0:
                hz = min(max(hz + 0.9 * (reg - ret) * dt, 26.0), 90.0)
            ret += (25.0 + 3.0 * _fb_draw_kw(hz) - ret) * dt / 60.0
        run = held.loop.run
        trace.append((minute, hz, _fb_draw_kw(hz), reg, ret,
                      None if run is None else run.start))
    return {"coord": coord, "held": held, "starts": starts, "writes": writes,
            "trace": trace, "issues": issues_seen}


def _sc_loop(*, step=1.0, sensor=1.0, plan=0.5, low=0.53, top=4.0, pmin=None, stop_k=2.0, start_k=2.0, supply=45.0, kw=1.5,
             const=False, hours=3.0, load=None, outage=None, dark=(), k=2.5, cap=1.0, bias=0.0, flat=False, kill=None, reboot=None, hot=0, hyst=True, lift=None, stopped=False, released=False):
    """A flow set-point pump, its water and the arbiter in a closed loop (#5064); one row a minute and the totals.

    Supply = water + ``k`` K per electrical kW (COP 4), lagged two minutes. The pump moves its power 0.4 kW per minute and
    K of set-point less its own reading, ``bias`` under the sensor's. It stops ``stop_k`` over the set-point and starts
    ``start_k`` under it after three minutes off, each start running three minutes at 1.5 kW. ``const`` freezes the sensor,
    ``flat`` turns the option off, ``outage`` is the minutes the set-point entity is unavailable, ``dark`` those in which the meter reads 0 kW.
    ``kill`` stops the compressor once, ``reboot`` restarts Home Assistant (only the written record survives), and the first
    ``hot`` minutes are planned hot water, the compressor running on into the heating. A plan of 0 kW is heating that runs on
    a refused hot-water step (#5079). ``hyst``: the pump's start hysteresis is read, which says nothing on ``stop_k``; ``lift`` is
    the configured one, K. ``stopped``: the pump has just stopped on a target under its water. ``released``: a start hysteresis
    of 0.5 K is read, which no coarse step resolves, so the law writes what the released version writes."""
    pmin, rng = low if pmin is None else pmin, _fb_random.Random(7)
    c = _FbCoord(unit="flow", feedback=not flat, ceiling=55.0, plan_kw=plan, step=step, lift=start_k + 0.5 if lift is None else lift)
    c._current_state.space_start_hysteresis_k = 0.5 if released else start_k if hyst else None
    c._optimization_result.power_schedule = [0.0] * (hot // 15) + [plan] * (24 - hot // 15)
    c._optimization_result.dhw_power_schedule = [2.0] * (hot // 15) + [0.0 if plan else 2.0] * (24 - hot // 15)
    c._thermal_model.params.min_electrical_power = c._thermal_params.min_electrical_power = low
    c._thermal_params.max_electrical_power = top
    st, held = c.hass.states.get(_FB_SET), _fb_pa.state_for(c)
    st.attributes.update(min=20, max=60)
    held.loaded, held.loop.low_stop = True, _FB_T0 if stopped else None
    water, sup, reg, on, off_min, prog = supply - k * kw, supply, supply, True, 9.0, 0.0
    load, starts, sent, seen, rows = 4.0 * max(plan, pmin) * 0.9 if load is None else load, 0, [], 0, []
    duty, serve = _fb_pa._step_duty, lambda *a: "space" if not plan and a[2] >= _FB_T0 + timedelta(minutes=hot) else duty(*a)
    for m in range(int(hours * 60)):
        if m == kill:
            on, off_min, kw = False, 0.0, 0.0
        if m == reboot:
            __import__("sys").modules[type(held).__module__].STATES.pop(c, None)
            old, held = held, _fb_pa.state_for(c)
            held.written, held.dropped, held.loaded = dict(old.written), dict(old.dropped), True
            held.loop.low_stop = old.loop.low_stop
        passes, used = [0] + ([rng.randint(5, 55)] if rng.random() < 0.34 else []), 0.0
        for s in range(0, 60, 10):
            for at in (p for p in passes if s <= p < s + 10):
                c.power = round(kw if on and m not in dark else 0.0, 3)
                c.hass.states.get(_FB_RETURN).state = f"{math.floor((supply if const else sup) / sensor + 0.5) * sensor:.2f}"
                st.state = "unavailable" if outage and outage[0] <= m < outage[1] else f"{reg:.1f}"
                _fb_pa._step_duty = serve
                try:
                    _fb_aio.run(_fb_pa._arbitrate(c, held, c.arbiter_inputs(), "control", _FB_T0 + timedelta(minutes=m, seconds=at)))
                finally:
                    _fb_pa._step_duty = duty
                for _d, _s, data in c.hass.services.calls[seen:]:
                    if (data or {}).get("entity_id") == _FB_SET:
                        reg = min(max(float(data["value"]), 20.0), 60.0)
                        sent.append((m, reg, round(sup, 2)))
                seen = len(c.hass.services.calls)
            dt = 1 / 6
            if not on:
                off_min += dt
                if off_min >= 3 and sup - bias <= reg - start_k:
                    on, prog, kw, starts = True, 3.0, max(1.5, pmin), starts + 1
            elif prog > 0:
                prog -= dt
            elif sup - bias >= reg + stop_k:
                on, off_min, kw = False, 0.0, 0.0
            else:
                kw = min(max(kw + 0.4 * (reg - sup + bias) * dt, pmin), top)
            used += kw * dt
            water += (4.0 * kw - load) * dt / 60 / cap
            sup += (water + k * kw - sup) * min(1.0, dt / 2)
        rows.append((m, used, sup, reg, held.loop.offset_k))
    return {"rows": rows, "sent": sent, "starts": starts / hours, "kw": sum(r[1] for r in rows) / len(rows),
            "first": sum(r[1] for r in rows[:60]) / 60, "top": max(r[1] for r in rows), "writes": len(sent) / hours}


_MR_T0 = datetime(2026, 1, 12, 8, 0, tzinfo=timezone.utc)


_MR_MIN0 = int(_MR_T0.timestamp() // 60)


def _mr_pass(minute, written=35.0, drawn=2.0, *, level=2.0, duty="space", origin="plan",
             inlet=30.0, defrost=False):
    return _mr_dr.PassRecord(
        _MR_T0 + timedelta(minutes=minute), written, 25.0, 45.0, 31.0, level, 0.5, 4.0, 45.0,
        inlet, drawn, 4.0, duty, "heat", defrost, origin)


_mr_plain = _mr_dr.DrawRange()


# The window is untouched: the same intervals folded with and without map
# rows leave every reader of the window identical.
class _MrParams:
    min_electrical_power, max_electrical_power, flow_lift_power_floor_kw = 0.5, 4.0, 0.4


_mr_now = _MR_T0 + timedelta(hours=1)


def _dhw_ctx(*, prices, outdoor, n, dt, c_dhw, p_dhw_max, params,
             min_run_power=0.1, max_lead_steps=24, humidity=None,
             import_prices=None):
    """The DHW planners' shared record for direct calls (#1776). The floor
    repair ranks at ``import_prices``, defaulting to the same series. The
    store is ``params``' own (its UA and limits) at capacity ``c_dhw``."""
    return _DhwPlanContext(
        prices=prices, import_prices=prices if import_prices is None
        else import_prices,
        outdoor_temps=outdoor, humidity=humidity,
        n_steps=n, dt=dt, store=_dhw_store_with(params.dhw_store, capacity_kwh_per_c=c_dhw),
        p_dhw_max=p_dhw_max, min_run_power=min_run_power,
        max_lead_steps=max_lead_steps)


def _pa_unload(coord, final=True):
    """The unload as ``async_unload_entry`` runs it: the restore, which writes the baseline
    row back (ADR-004), the arbiter's release (``async_shutdown``), which writes nothing,
    then the restore once more behind the released latch. ``final`` is a disable's unload;
    any other defers the row by the unload grace (owner ruling "B", #3529)."""
    coord.entry.runtime_data = coord
    _pa_aio.run(_pa_orr.async_unload(coord.hass, coord.entry, coord._config, final=final))
    _pa_aio.run(_pa.release(coord))
    _pa_aio.run(_pa_orr.async_unload(coord.hass, coord.entry, coord._config, final=final))


def _pa_enter_off(coord):
    """The coordinator's own path into Off: the hook's restore, then the mode."""
    coord.entry.runtime_data = coord
    _pa_aio.run(_pa_orr.async_mode_change(coord.hass, coord.entry, coord._config, coord._mode, _PA_OFF))
    coord._mode = _PA_OFF


_R11AR_IDS = _r11ar_it.count()


_R11AR_TUYA = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]


#: What each entity reads before the optimizer's first write.
_R11AR_BASE = {
    "select.pump_mode": "Heating + DHW", "number.dhw_set": "50", "number.water_set": "45",
    "switch.hp": "on", "number.freq": "70", "number.valve": "22", "switch.vvc": "on",
    "number.offset": "0", "switch.dis": "off",
    "mqtt:ecl110/displace/set": "0", "mqtt:ecl110/command": "0",
}


#: The four entities the cycle's own seams write (supply, frequency, valve, hot-water circulation pump).
_R11AR_FOUR = ("switch.hp", "number.freq", "number.valve", "switch.vvc")


def _r11ar_config(duty="control", windows="08:00-09:00", frost=False):
    return {
        **_r11ar_golden.coordinator_scenarios()["coord_all_features"],
        "dhw_setpoint": 50.0, "pump_duty_mode": duty,
        "heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set",
        "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow",
        "heat_pump_switch_entity": "switch.hp",
        "compressor_freq_entity": "number.freq", "freq_control_mode": "control",
        "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve",
        "vvc_pump_entity": "switch.vvc", "heat_curve_displace_entity": "number.offset",
        "ecl110_displace_set_topic": "ecl110/displace/set", "ecl110_command_topic": "ecl110/command",
        "dhw_disinfection_switch_entity": "switch.dis", "dhw_disinfection_mode": "control",
        "dhw_windows": windows,  # the null arm's window covers the clock: the circulation pump stays on
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        # The harness reads no outdoor sensor, so the frost hold (on by default) would hold every idle
        # step's supply on; these checks are about what an Off or an unload hands back, not the hold.
        "frost_hold": frost,
    }


def _r11ar_states(base=_R11AR_BASE, options=_R11AR_TUYA):
    return {
        "select.pump_mode": FakeState(base["select.pump_mode"], attributes={"options": list(options)}),
        "number.dhw_set": FakeState(base["number.dhw_set"], attributes={"min": 40, "max": 63}),
        "number.water_set": FakeState(base["number.water_set"], attributes={"min": 25, "max": 63}),
        "switch.hp": FakeState(base["switch.hp"]),
        "number.freq": FakeState(base["number.freq"], attributes={"min": 20, "max": 90}),
        "number.valve": FakeState(base["number.valve"], attributes={"min": 15, "max": 30}),
        "switch.vvc": FakeState(base["switch.vvc"]),
        "number.offset": FakeState(base["number.offset"], unit="K", attributes={"min": -10, "max": 10, "step": 1}),
        "switch.dis": FakeState(base["switch.dis"]),
        "mqtt:ecl110/displace/set": FakeState(base["mqtt:ecl110/displace/set"]),
        "mqtt:ecl110/command": FakeState(base["mqtt:ecl110/command"]),
        "sensor.indoor": FakeState("21.0", unit="°C"),
        "sensor.outdoor": FakeState("-5.0", unit="°C"),
    }


def _r11ar_key(data):
    """The written thing a call names: its entity, or ``mqtt:<topic>`` for a publish."""
    data = data or {}
    return data.get("entity_id") or (f"mqtt:{data['topic']}" if "topic" in data else None)


def _r11ar_hass(base=_R11AR_BASE, options=_R11AR_TUYA):
    """A FakeHass whose disinfection switch follows a write at once (the module reads every write back)."""
    hass = FakeHass(_r11ar_states(base, options))
    real = hass.services.async_call

    async def device(domain, service, data=None, **kw):
        out = await real(domain, service, data, **kw)
        if (data or {}).get("entity_id") == "switch.dis" and service in ("turn_on", "turn_off"):
            hass.states.get("switch.dis").state = "on" if service == "turn_on" else "off"
        return out
    hass.services.async_call = device
    return hass


def _r11ar_settle(hass):
    """Apply every recorded call to the state machine, as the device would; return them."""
    calls = list(hass.services.calls)
    for _domain, service, data in calls:
        data = data or {}
        ent = _r11ar_key(data)
        if service == "publish" and ent is not None:
            payload = str(data["payload"])
            if payload.startswith("{"):
                payload = str(_r11ar_json.loads(payload)["command"]["displace"])
            hass.states.get(ent).state = payload
            continue
        st = hass.states.get(ent) if isinstance(ent, str) else None
        if st is None:
            continue
        if service == "select_option":
            st.state = str(data["option"])
        elif service in ("set_value", "set_temperature"):
            v = data.get("value", data.get("temperature"))
            st.state = str(int(v) if float(v).is_integer() else v)
        elif service in ("turn_on", "turn_off"):
            st.state = "on" if service == "turn_on" else "off"
    hass.services.calls.clear()
    return calls


def _r11ar_n(calls, entity):
    """The writes ``entity`` received among ``calls``."""
    return sum(1 for _d, _s, data in calls if _r11ar_key(data) == entity)


async def _r11ar_cycle(c, minute, post=False):
    """The cycle's write half at T0+minute: the arbiter and supply (and the MQTT and heat-curve arms the
    action publishes), frequency, valve, circulation pump; ``post`` adds the disinfection follower."""
    _r11ar_dt.freeze(_R11AR_T0 + timedelta(minutes=minute))
    c._last_optimization = _R11AR_T0 + timedelta(minutes=minute)  # a fresh plan
    await c._apply_action()
    await c.async_publish_current_action(reason="scheduled_update")  # the step tail's publish (it left _apply_action)
    await c._command_frequency()
    await c._command_valve_target()
    await c._async_drive_pumps()
    if post:
        c._legionella.disinfect.observe(_r11ar_Reader(c.hass, dict(c.entry.data)))
        await c._legionella.async_track_cycle(None)


def _r11ar_coord(hass, entry):
    c = _R11arCoord(hass, entry)
    entry.runtime_data = c
    learners_of(c).freq_map.recommend = lambda *_a, **_k: 45.0  # input: a frequency map with evidence
    c._freq_last_write = None  # input: no write inside the rate limit (construction stamps the wall clock)
    return c


async def _r11ar_drive(c, null=False, duties="dd--dd--", disinfect=False, idle=True):
    """Write phase: a hot-water-only step, then an idle step, of the harness's plan.

    Null arm: the plan starts two hours ahead, so the arbiter serves its baseline row. The action keeps the
    supply on and the valve at its reading, the frequency map answers the reading, and the circulation pump's
    window covers the clock. Every write equals the baseline, so nothing can be owed back."""
    c._mode = _R11AR_AUTO
    c._optimization_result = _r11ar_plan(duties, start=_R11AR_T0 + timedelta(hours=2) if null else _R11AR_T0)
    c._current_action = {"heat_pump_on": True, "displace_value": 0.0 if null else 2.0,
                         "valve_target": 22.0 if null else 20.0}
    if null:
        learners_of(c).freq_map.recommend = lambda *_a, **_k: 70.0
    written = set()
    await _r11ar_cycle(c, 1)
    if disinfect and not null:
        # A planned disinfection run starts the pump's program (the integration holds the switch on); the
        # arbiter's next pass raises the tank to the cycle temperature (pump_arbiter._dhw_target).
        await c._legionella.disinfect.turn_on(dhw_blocked=False)
    written |= {_r11ar_key(d) for _do, _s, d in _r11ar_settle(c.hass)}
    if not idle:
        return written - {None}
    if not null:
        c._current_action = {"heat_pump_on": False, "displace_value": 3.0, "valve_target": 18.0}
    await _r11ar_cycle(c, 31)
    written |= {_r11ar_key(d) for _do, _s, d in _r11ar_settle(c.hass)}
    written.discard(None)
    return written


def _r11ar_try(fn, *args):
    """``fn(*args)``, or the exception it raised: a check on a missing symbol fails by name, not by crash."""
    try:
        return fn(*args)
    except Exception as err:  # noqa: BLE001
        return err


def _r11ar_ok(res, pred):
    return not isinstance(res, BaseException) and bool(pred(res))


def _hsr_opt(cost, clamp, p_min, loss=0.4):
    params = _HsrTP()
    params.mixing_valve_mode = "none"
    params.buffer_tank_volume = 750.0
    params.min_electrical_power, params.max_electrical_power = p_min, 5.5
    params.dhw_enabled, params.house_heat_loss_scale = False, loss
    return _hsr_om.HeatPumpOptimizer(
        _HsrTM(params), _hsr_om.OptimizationConfig(clamp_planned_levels=clamp, cycling_cost=cost))


# R11-D12-no-indoor-house: the no-indoor coordinator rig, read by the inputs and actuation seams.
import asyncio as _nh_aio  # noqa: E402
from harness import FakeEntry as _NhEntry, FakeHass as _NhHass, FakeState as _NhState  # noqa: E402
from homeassistant.util import dt as _nh_dt  # noqa: E402
from heatpump_optimizer import coordinator as _nh_cm  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult as _NhResult  # noqa: E402
from heatpump_optimizer.const import CONF_ROOM_TEMPERATURE_ENTITIES as _NH_KEY  # noqa: E402

#: The rig's instant and solve: floor 19.0, day target 21.0 at noon.
_NH_NOW = datetime(2026, 2, 1, 12, 0, 0, tzinfo=UTC)


def _nh_await(c, method):
    """Run one coordinator coroutine at _NH_NOW; keep what escaped it on ``c._nh_err``."""
    _nh_dt.freeze(_NH_NOW)
    c._nh_err = None
    try:
        _nh_aio.run(getattr(c, method)())
    except Exception as err:  # noqa: BLE001
        c._nh_err = err
    finally:
        _nh_dt.freeze(None)
    return c


def _nh_plan(room, upper=(), start=_NH_NOW):
    """A previous plan carrying room (and floor) trajectories from ``start``."""
    n = len(room)
    return _NhResult(
        power_schedule=[0.0] * n, room_temp_trajectory=list(room), slab_temp_trajectory=list(room),
        timestamps=[start + timedelta(minutes=15 * i) for i in range(n)], prices=[0.0] * n,
        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
        optimal_setpoints=list(room), status="optimal",
        upper_temp_trajectory=list(upper), lower_temp_trajectory=list(upper),
    )



def _nh_cycle(indoor=None, rooms=None, *, stale=False, two_zone=False, plan=None, outdoor=5.0, **config):
    """One ``_update_current_state`` at _NH_NOW; ``indoor`` None leaves the slot unmapped."""
    states = {"sensor.outdoor": _NhState(f"{outdoor}", unit="°C", last_updated=_NH_NOW)}
    cfg = {"outdoor_temp_entity": "sensor.outdoor", **config}
    if indoor is not None:
        cfg["indoor_temp_entity"] = "sensor.indoor"
        states["sensor.indoor"] = _NhState(
            f"{indoor}", unit="°C", last_updated=_NH_NOW - timedelta(days=30 if stale else 0))
    if rooms is not None:
        cfg[_NH_KEY] = list(rooms)
        for entity, temp in rooms.items():
            states[entity] = _NhState("heat", last_updated=_NH_NOW, attributes={
                "current_temperature": temp, "temperature": 22.0, "hvac_action": "heating"})
    c = _nh_cm.HeatPumpOptimizerCoordinator(
        _NhHass(states), _NhEntry(data={"tibber_token": "x", "weather_entity": "weather.home", **cfg}))
    c._snapshots_loaded = True
    if two_zone:
        getattr(c, "_ctx", c)._thermal_params.two_zone_enabled = True
    c._optimization_result = plan
    _nh_await(c, "_update_current_state")
    s = getattr(c, "_ctx", c)._current_state
    c._nh = (s.room_temperature, s.upper_floor_temperature, c._reading_ok(_nh_cm.CONF_INDOOR_TEMP_ENTITY))
    return c


_NH_ROOMS_COLD = {"climate.a": 17.0, "climate.b": 17.5}
_NH_ROOMS_WARM = {"climate.a": 22.5, "climate.b": 23.0}

# --- heat price per plan step (#4167): the solve and COP-spy fixtures the plan seam's heat-price
# and D12 COP-input spans share
from heatpump_optimizer import optimizer as _dsp_om  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _DspOpt, OptimizationConfig as _DspCfg  # noqa: E402
from profiles import solve_inputs  # noqa: E402

from dataclasses import replace as _hp_replace  # noqa: E402

from profiles import prices as _hp_prices, weather as _hp_weather  # noqa: E402

# Reached through the optimizer, whose published plan this block pins.
_hp = _dsp_om.heat_price
_HpDhwPlanner, _HpState, _HpTM, _HpTP = _dsp_om.DhwPlanner, _dsp_om.ThermalState, _dsp_om.ThermalModel, _dsp_om.ThermalParameters
_hp_mode = _sa_pa.pump_mode
from heatpump_optimizer.defrost import DefrostDerate as _HpDerate  # noqa: E402

_HP_T0 = datetime(2025, 1, 13)
_HP_MAP = "-7 2 7\n35 2.0 3.0 4.0\n55 1.5 2.2 3.0\n"
_HP_STEPS = (0, 7, 40, 95)


def _hp_solve(params=None, profile="winter_typical", price_known=None, humidity=None, pv_surplus=None, **fields):
    """One 24 h solve of a default house with ``fields`` on its parameters."""
    base = params if params is not None else _HpTP()
    model = _HpTM(_hp_replace(base, **fields))
    opt = _DspOpt(model, _DspCfg(horizon_hours=24, time_step_minutes=15))
    out, wind, rain, sun = _hp_weather("winter_cold", _HP_T0)
    state = _HpState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out[0]),
                     dhw_temperature=48.0, buffer_tank_temperature=40.0)
    res = opt.optimize(inputs=solve_inputs(
        initial_state=state, prices=_hp_prices(profile, _HP_T0), outdoor_temps=out, wind_speeds=wind,
        precipitation=rain, solar_radiation=sun, start_time=_HP_T0, price_known=price_known,
        humidity=humidity, pv_surplus=pv_surplus))
    return model, res, (out, wind, rain, sun)


from heatpump_optimizer.thermal_model import charging_outlet_c as _hp_outlet  # noqa: E402


def _hp_sim_cops(model, res, weather, i, humidity=None):
    """The COPs ``simulate_step`` prices step ``i``'s heat at, from the plan's own start-of-step state.

    Those are the calls whose flow is the outlet charging that state's tank behind a valve, or no flow without one.
    Other calls, such as a capacity bound's, price no step heat."""
    out, wind, rain, sun = weather
    buf = res.buffer_temp_trajectory[i] if res.buffer_temp_trajectory else 40.0
    state = _HpState(room_temperature=res.room_temp_trajectory[i], slab_temperature=res.slab_temp_trajectory[i],
                     outdoor_temperature=float(out[i]), buffer_tank_temperature=buf)
    seen = []
    law, p = model.compute_cop, model.params

    flow = None
    if res.buffer_temp_trajectory and _mv.is_throttling(p.mixing_valve_mode):
        flow = float(_hp_outlet(buf, p.charge_offset_space_k, p.pump_max_outlet_c))

    def spy(outdoor_c, humidity=None, flow_temp=None):
        cop = law(outdoor_c, humidity, flow_temp=flow_temp)
        if (flow_temp is None) == (flow is None):
            seen.append((None if flow_temp is None else float(flow_temp), float(cop)))
        return cop

    model.compute_cop = spy
    try:
        model.simulate_step(state, res.power_schedule[i] or 1.0, float(out[i]), float(wind[i]), float(rain[i]),
                            float(sun[i]), humidity=None if humidity is None else float(humidity[i]))
    finally:
        del model.compute_cop
    return flow, seen


def _hp_coord():
    return Coord(FakeHass({}), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"}))


def _hp_learned_derate():
    """A defrost derate learned in the humid frosting band the winter_cold profile spans (-17 to -3 degC,
    90 % humidity), past its trust ramp; the dry bucket keeps no evidence, so no humidity reads no derate."""
    derate = _HpDerate()
    for t in (-17.0, -12.0, -8.0, -3.0):
        for _ in range(30):
            derate.observe(t, 90.0, 0.75)
    return derate
import sys  # noqa: E402
import heatpump_optimizer.optimizer as _wf_mod  # noqa: E402
import heatpump_optimizer.thermal_model as _wf_tm  # noqa: E402
from golden import make as _wf_mk, START as _WF_START, SCENARIOS as _WF_SC  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner as _WfPlanner  # noqa: E402
from profiles import solve_inputs  # noqa: E402

_WF_ADOPT_ATOL = 1e-4  # _co_optimize's adoption tolerance, the replan vs the entry schedule
_WF_WOOD_CAP_K = 0.05
_WF_DRAW_CAP_KW = 2e-4


def _wf_window(calls, start, end):
    """The credited draws of one build: the one _dhw_planner_draws call made
    between its start and end, else None (no call, or several)."""
    inside = calls[start:end]
    return inside[0] if len(inside) == 1 else None


def _wf_one(found, what):
    """The single member of ``found`` (by identity), or the refusal naming it."""
    uniq = list({id(x): x for x in found}.values())
    if len(uniq) != 1:
        return None, f"{len(uniq)} {what} (ran on nothing / ambiguous)"
    return uniq[0], None


def _wf_pair(builds, joints, walks, shipped):
    """(P, walk, B, Q, refusal): the build that priced the published plan."""
    walk, why = _wf_one([w for w in walks if w.out is shipped.walk], "published walks")
    if why:
        return None, None, None, None, why
    dhw_in, why = _wf_one([d for d, out in joints if out[1] is shipped.dhw], "published joint inputs")
    if why:
        return None, walk, None, None, why
    b, why = _wf_one([x for x in builds if x.schedule is dhw_in], "published builds")
    if why:
        return None, walk, None, None, why
    q = [x for x in builds if x.requirement is shipped.kept[1]]
    q = q[0] if len(q) == 1 else None
    p = b
    if (q is not None and np.shape(q.schedule) == np.shape(b.schedule)
            and np.allclose(q.schedule, b.schedule, atol=_WF_ADOPT_ATOL)):
        p = q
    return p, walk, b, q, None


def _wf_verdict(builds, joints, walks, shipped, n):
    """(wood ok, draws ok, detail) of the two checks over one solve's records."""
    p, walk, b, q, why = _wf_pair(builds, joints, walks, shipped)
    if why:
        return False, False, why
    wood = None if p.wood is None else np.asarray(p.wood, dtype=float)
    read = np.asarray(walk.read, dtype=float)
    m = min(wood.size, read.size) if wood is not None else 0
    gap = float(np.max(np.abs(wood[:m] - read[:m]))) if m else float("nan")
    applied = np.asarray(walk.applied, dtype=float)
    cred = None if p.credited is None else np.asarray(p.credited, dtype=float)
    dm = min(cred.size, applied.size) if cred is not None else 0
    dgap = float(np.max(np.abs(cred[:dm] - applied[:dm]))) if dm else float("nan")
    site = f"P={p.site} B={b.site} Q={q.site if q is not None else None}"
    return (
        m > 1 and gap <= _WF_WOOD_CAP_K,
        dm > 1 and applied.size == n and dgap <= _WF_DRAW_CAP_KW,
        f"max |priced - published coil read| {gap:.4f} K over {m} steps; "
        f"max |credited - applied| {dgap:.6f} kW over {dm} steps ({applied.size} coil calls); {site}",
    )


# The live solve: the tests/golden.py wood_coil scenario with a fading external
# heat, every record spied where production makes it.
_wf_real_sim = _wf_tm.ThermalModel.simulate_trajectory_with_dhw
_wf_real_red = _wf_tm.dhw_coil_draw_reduction
_wf_real_pd = _WfPlanner._dhw_planner_draws
_wf_real_build = _WfPlanner._build_dhw_requirements
_wf_real_joint = _wf_mod._realize_joint
_wf_real_lowest = _wf_mod._lowest_arm
_wf_applied: list = []
_wf_pd: list = []
_wf_builds: list = []
_wf_joints: list = []
_wf_walks: list = []
_wf_shipped: list = []


def _wf_sim_spy(self, *a, **k):
    if k.get("coil_wood_read") is None:
        n = len(k["space_power_schedule"] if "space_power_schedule" in k else a[1])
        k["coil_wood_read"] = np.full(n, np.nan)
    _wf_applied.clear()
    out = _wf_real_sim(self, *a, **k)
    _wf_walks.append(SimpleNamespace(out=out, read=k["coil_wood_read"], applied=list(_wf_applied)))
    return out


def _wf_red_spy(*a, **k):
    out = _wf_real_red(*a, **k)
    _wf_applied.append(out[0])
    return out


def _wf_pd_spy(self, raw, wood, dt):
    out = _wf_real_pd(self, raw, wood, dt)
    _wf_pd.append(np.array(out, dtype=float, copy=True))
    return out


def _wf_build_spy(self, *a, **k):
    start = len(_wf_pd)
    out = _wf_real_build(self, *a, **k)
    caller = sys._getframe(2).f_code.co_name  # _dhw_build's caller: the build site
    _wf_builds.append(SimpleNamespace(
        schedule=out[0].schedule, requirement=out[1], wood=k.get("wood_temps"),
        credited=_wf_window(_wf_pd, start, len(_wf_pd)), site=caller))
    return out


def _wf_joint_spy(*a, **k):
    out = _wf_real_joint(*a, **k)
    _wf_joints.append((k["dhw"] if "dhw" in k else a[2], out))
    return out


def _wf_lowest_spy(*a, **k):
    out = _wf_real_lowest(*a, **k)
    _wf_shipped.append(out)
    return out


def room_fired_mass_trace(
    days: int = 7,
    firing_kwh: float = 40.0,
    tau_h: float = 10.0,
    fire_hour: float = 7.0,
    burn_h: float = 1.5,
    surface_coeff: float = 0.08,
    dt_h: float = 0.25,
    room_c: float = 21.0,
) -> list[dict[str, float | bool]]:
    """Daily fired thermal-mass trace (dE/dt = charge - E/tau) over ``days``."""
    steps = int(round(days * 24.0 / dt_h))
    rows: list[dict[str, float | bool]] = []
    stored = 0.0
    for i in range(steps):
        t = i * dt_h
        tod = t % 24.0
        on = firing_kwh > 0.0 and fire_hour <= tod < fire_hour + burn_h
        charge = (firing_kwh / burn_h) if on else 0.0
        decay = float(np.exp(-dt_h / tau_h))
        stored_next = charge * tau_h + (stored - charge * tau_h) * decay
        delivered = charge * dt_h + stored - stored_next
        mean_kw = max(0.0, delivered / dt_h)
        stored = max(0.0, stored_next)
        release_kw = stored / tau_h
        rows.append({
            "t_h": t,
            "flag": on,
            "surface_c": room_c + release_kw / surface_coeff,
            "release_kw": release_kw,
            "mean_kw": mean_kw,
            "stored_kwh": stored,
        })
    return rows


def room_instant_trace(
    days: int = 7,
    rated_kw: float = 1.0,
    duty: float = 0.15,
    period_min: float = 40.0,
    factor: float = 1.0,
    dt_h: float = 0.25,
) -> list[dict[str, float | bool]]:
    """Modulated/cycled instant room-source trace over ``days``."""
    steps = int(round(days * 24.0 / dt_h))
    sub = 60
    rows: list[dict[str, float | bool]] = []
    for i in range(steps):
        on_frac = sum(
            ((i * dt_h * 60.0 + m * (dt_h * 60.0 / sub)) % period_min) < duty * period_min
            for m in range(sub)
        ) / sub
        power_kw = rated_kw * on_frac
        rows.append({
            "t_h": i * dt_h,
            "flag": on_frac >= 0.5,
            "power_w": power_kw * 1000.0,
            "release_kw": power_kw * factor,
        })
    return rows

from dataclasses import replace as _pl_replace  # noqa: E402
from datetime import datetime as _bl_dt  # noqa: E402
from profiles import prices as _bl_prices  # noqa: E402
from heatpump_optimizer import dhw_planner as _pl_dp  # noqa: E402
from heatpump_optimizer import thermal_model as _bl_tm  # noqa: E402

_BL_N = 96
_BL_START = _bl_dt(2026, 1, 15, tzinfo=UTC)
_BL_STATE = _bl_tm.ThermalState(room_temperature=20.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5,
                                slab_temperature=21.0, buffer_tank_temperature=35.0, dhw_temperature=50.0)
_bl_hours = np.arange(_BL_N) / 4.0


def _bl_params(derate=0.2, **over):
    return _bl_tm.ThermalParameters(dhw_enabled=True, min_electrical_power=1.0, max_electrical_power=5.0,
                                    cop_partload_derate=derate, **over)


def _bl_planner(params, **over):
    return _pl_dp.DhwPlanner(_bl_tm.ThermalModel(params), SimpleNamespace(pv_export_price=0.0, clamp_planned_levels=False), **over)


def _bl_build(planner, space, legionella_hours=None, p_max=5.0, **inputs):
    """One hot-water build on a 24 h horizon beside ``space``, with the context the program was handed."""
    state = _pl_replace(_BL_STATE, dhw_hours_since_legionella=legionella_hours)
    horizon = SimpleNamespace(
        initial_state=state, prices=np.asarray(_bl_prices("winter_typical", _BL_START), dtype=float)[:_BL_N],
        n_steps=_BL_N, dt=0.25, step_hours=_bl_hours, start_time=_BL_START, power_caps_extra=None, outdoor_temps=np.full(_BL_N, -5.0),
        wind_speeds=np.zeros(_BL_N), precipitation=np.zeros(_BL_N), solar_radiation=np.zeros(_BL_N),
        external_heat_kw=None, valve_targets=None, humidity=None, dhw_pins=None, step_weekdays=None,
        holiday_flags=None, **inputs)
    # Patched on the class: at a derate the build runs on a second planner.
    real, seen = _pl_dp.DhwPlanner._plan_dhw_min_cost, []
    _pl_dp.DhwPlanner._plan_dhw_min_cost = lambda self, ctx, *a, **k: seen.append(ctx) or real(self, ctx, *a, **k)
    try:
        plan = planner._build_dhw_requirements(horizon, p_max=p_max, space_demand=space)[0]
    finally:
        _pl_dp.DhwPlanner._plan_dhw_min_cost = real
    return plan.schedule, seen[0]



# The coordinator the plan and the actuation seam scripts both build on a few entity states.
from harness import FakeEntry as _rb_entry, FakeHass as _rb_hass  # noqa: E402


def _rb_coord(states=None, **extra):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", **extra}
    return Coord(_rb_hass(dict(states or {})), _rb_entry(data=cfg))

# -- R12-SEAM money: the settlement fixtures the seam scripts share ----------------------
from zoneinfo import ZoneInfo as _MsZone  # noqa: E402

from heatpump_optimizer.accuracy import AccuracySample as _MsSample  # noqa: E402

_MS_Z = _MsZone("Europe/Stockholm")


def _ms_at(month, day, hour, minute=0):
    return datetime(2026, month, day, hour, minute, tzinfo=_MS_Z)


def _ms_coord(**extra):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home",
           "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", **extra}
    return Coord(FakeHass(), FakeEntry(data=cfg))


def _ms_pending(when, rows=None, **extra):
    spot = rows[0][1] if rows else extra.get("spot_price", 1.0)
    out = {"when": when, "spot_price": spot, "grid_fee": rows[0][2] if rows else 0.25,
           "price": None, "space_power": 1.5, "dhw_power": 0.5, "power": 2.0,
           "space_reason": "cheap_price", "dhw_reason": "dhw_preheat", **extra}
    if rows:
        out["price_steps"] = [r if len(r) == 5 else (*r, extra.get("pv_surplus_kw")) for r in rows]
    return out


def _ms_settle(pending, hours, kw=2.0, coord=None):
    coord = coord or _ms_coord()
    coord._accumulate_energy(_MsSample(when=pending["when"], actual_power_kw=kw), hours, pending)
    return coord


def _ms_line(coord, name, month="2026-01"):
    return coord._ledger.line(month, name)


def _ms_close(a, b):
    return abs(a - b) < 1e-9


_ms_t = _ms_at(1, 10, 10, 50)
#: A price step ten minutes into the half hour from ``_ms_t``, and its mean.
_ms_hourly = [(_ms_t, 1.0, 0.2, None), (_ms_at(1, 10, 11), 3.0, 0.2, None)]
_ms_mean = 1.0 / 3 + 3.0 * 2 / 3


def _m47_try(call):
    """``call()``'s value, or the exception it raised, so a raise fails one check."""
    try:
        return call()
    except Exception as err:  # noqa: BLE001 - a raise is a delivered outcome
        return f"raised {type(err).__name__}: {err}"


def _cg_rounds(solve, moving):
    """The plans of each exchange of ``solve()``, the one it entered with first, and what each missed."""
    runs, misses, inside = [], [], []
    planner_class, real_build, real_x = _pl_dp.DhwPlanner, _pl_dp.DhwPlanner._build_dhw_requirements, _hsr_om._combi_flux_exchange
    breach = _hsr_om._walked_breach

    def build(self, *a, **k):
        plan, req = real_build(self, *a, **k)
        if runs and k.get("tank_exo_kw") is not None:
            if moving:
                plan = _pl_replace(plan, schedule=plan.schedule + 1e-3 * len(runs[-1]))
            runs[-1].append(np.array(plan.schedule))
        return plan, req

    def exchange(opt, h, planner, space, dhw, *a, **k):
        runs.append([np.array(dhw)])
        misses.append([])
        inside.append(True)
        try:
            return real_x(opt, h, planner, space, dhw, *a, **k)
        finally:
            inside.pop()

    def missed(*a):
        got = breach(*a)
        if inside:
            misses[-1].append(got)
        return got

    planner_class._build_dhw_requirements = build
    _hsr_om._combi_flux_exchange, _hsr_om._walked_breach = exchange, missed
    try:
        solve()
    finally:
        planner_class._build_dhw_requirements = real_build
        _hsr_om._combi_flux_exchange, _hsr_om._walked_breach = real_x, breach
    return runs, misses


def _cg_settled(plans):
    """The first build that repeats the plan before it, 0 where none does."""
    return next((i for i in range(1, len(plans)) if np.allclose(plans[i], plans[i - 1], atol=1e-4)), 0)
# Batch C's small cases (tests/features_surface.py, features_plan.py, features_model.py): what a check asks
# with, and the smallest house of two groups and of two floors.
from heatpump_optimizer import sysid as _br_sysid  # noqa: E402
from heatpump_optimizer import thermal_model as _br_tm  # noqa: E402
from heatpump_optimizer import zone_groups as _br_zg  # noqa: E402


def _br_say(ask, *args, **kwargs):
    """What ``ask`` answers, or the name of what stopped it."""
    try:
        return ask(*args, **kwargs)
    except Exception as err:  # noqa: BLE001 - a stop is an answer here, and never the right one
        return f"stopped: {type(err).__name__}: {err}"


def _br_min(minutes):
    return _R9F13_NOW + timedelta(minutes=minutes)


def _br_tables(results):
    """The ``_br_table`` of one script: a check of ``results`` over ``(arguments, wanted)`` rows."""
    def _br_table(name, ask, *rows):
        """One check over ``(arguments, wanted)`` rows; the rows that read otherwise are its detail."""
        wrong = [(args, got, want) for args, want in rows
                 for got in (_br_say(ask, *args),) if repr(got) != repr(want)]
        results.check(name, not wrong, repr(wrong)[:300])
    return _br_table


class _BrSwap:
    """``owner``'s attributes swapped for the width of a ``with``."""

    def __init__(self, owner, **fields):
        self.owner, self.fields = owner, fields

    def __enter__(self):
        self.real = {name: getattr(self.owner, name) for name in self.fields}
        for name, value in self.fields.items():
            setattr(self.owner, name, value)

    def __exit__(self, *_exc):
        for name, value in self.real.items():
            setattr(self.owner, name, value)


async def _br_answer(value):
    return value


_br_two = _br_tm.ThermalParameters(two_zone_enabled=True, lower_floor_heat_loss=0.07, lower_floor_thermal_mass=4.0)
_br_probe, _br_none = SimpleNamespace(lower_floor_temp_entity="sensor.l"), SimpleNamespace(lower_floor_temp_entity=None)
_br_slab = _br_zg.ZoneGroupSpec("s", "s", thermal_mass_kwh_per_k=3.0, emitter_kind="slab", slab_mass_kwh_per_k=4.0,
                                slab_transfer_kw_per_k=0.4, area_share=3.0)
_br_rads = _br_zg.ZoneGroupSpec("r", "r", thermal_mass_kwh_per_k=2.0)
_br_start = _br_tm.ThermalState(room_temperature=20.0, buffer_tank_temperature=45.0, outdoor_temperature=-5.0)
_br_cfg = _br_sysid.SysIdConfig()


def _br_coord(name, extra=None, **fields):
    coord = _r9f13_make(f"br_{name}", extra)[2]
    for field, value in fields.items():
        setattr(coord, field, value)
    return coord


def _br_at_noon(ask):
    """``ask()`` with the clock at ``_R9F13_NOW``; a coroutine is run to its end."""
    _r11ar_dt.freeze(_R9F13_NOW)
    try:
        got = ask()
        return _pa_aio.run(got) if _pa_aio.iscoroutine(got) else got
    finally:
        _r11ar_dt.freeze(None)


def _bb_later(value):
    """A coroutine function that answers ``value`` whatever it is asked."""
    async def answer(*_args, **_kw):
        return value
    return answer


def nzone_substeps_of(params, dt_hours: float, held: bool = False) -> int:
    """Sub-step count for ``params.zones`` at ``dt_hours``."""
    from heatpump_optimizer.zone_groups import zone_arrays
    from heatpump_optimizer.zone_physics import nzone_substeps
    return int(nzone_substeps(params, zone_arrays(params.zones), dt_hours, held))


def nzone_flow_curve(model, wind, rain, outdoor, hold=None):
    """Flow-setpoint curve for ``model`` at the given weather."""
    from heatpump_optimizer.valve_store import nzone_flow_set
    from heatpump_optimizer.zone_groups import zone_loss
    return nzone_flow_set(model.params, zone_loss(model, wind, rain), outdoor, hold)


def zone_arrays_of(params):
    """Compiled zone arrays for ``params.zones``."""
    from heatpump_optimizer.zone_groups import zone_arrays
    return zone_arrays(params.zones)


def patch_direct_excess(fn):
    """Patch direct_excess_kw on both zone_physics and valve_store."""
    from contextlib import ExitStack, contextmanager
    from unittest import mock
    from heatpump_optimizer import valve_store, zone_physics
    @contextmanager
    def _cm():
        with ExitStack() as stack:
            for mod in (zone_physics, valve_store):
                stack.enter_context(mock.patch.object(mod, "direct_excess_kw", fn))
            yield
    return _cm()


def valve_monotone_dt(params) -> float:
    """Maximum monotone explicit-Euler step for ``params``."""
    from heatpump_optimizer import valve_store, zone_physics
    z = zone_arrays_of(params)
    ua = valve_store.valve_ua(params)
    worst = max(ua / valve_store.buffer_capacity(params), float((ua * z.emitter_share / z.c_node).max()))
    return float(zone_physics.EULER_MONOTONE_MAX_RATIO / worst)
