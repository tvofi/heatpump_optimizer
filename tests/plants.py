"""Shared fixture plants of tests/features.py and the seam scripts (R11-ARBITER-PLANT).

Every statement below moved here byte-identical from tests/features.py, in its order there.
Nothing here runs a check, reads `R`, or patches a production module at import.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from harness import FakeHass, FakeState, Results, UTC, SHIPPED_CATALOGUES, TRANSLATED_LANGS, minutes_ago, with_config
import numpy as np
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer import flow_lift, pump_mode, pump_signals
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
# heating water, a 40 l coil, and an ErP standing loss of 111 W at 65 C, so a
# UA of 111/45 W/K, entered as the cooling rate it gives at the code's 25 K.
_CT_UA_KW = 0.111 / 45.0


_CT_RATE = _CT_UA_KW * 25.0 / (_ct_tm.WATER_SPECIFIC_HEAT * 544.0)


def _ct_params(combi=True, eps=0.85, potable=40.0, **kw):
    base = dict(buffer_tank_volume=504.0, mixing_valve_mode=_mv.MODE_SMART_WRITE,
                dhw_enabled=True, dhw_tank_volume=200.0, buffer_cooling_rate=_CT_RATE)
    base.update(kw)
    try:
        return ThermalParameters(dhw_combi_tank_enabled=combi, combi_dhw_effectiveness=eps,
                                 combi_potable_volume_l=potable, **base)
    except TypeError:
        return None


# The flux exchange, end to end: the joint solve's store meets the hot-water
# requirement the space side drains; with no exchange rounds it does not.
_CT_PRICES = np.full(96, 1.5)


# #924: the fixed first refresh really fetches, and a Tibber token has no
# HTTP under the stub -- the token config only ever worked because the
# counter stub ran nothing at setup. Every hass an entry is set up against
# gets the matching sensor seeded via _seed_prices.
_LC_DATA = {
    "price_source": "entity",
    "price_entity": "sensor.prices",
    "weather_entity": "weather.home",
    # No outdoor sensor and no forecast: the frost hold would keep every OFF
    # back, so the switch tests built on this entry opt out; the frost hold's
    # own tests opt in (R11-OWNER-FROST-HOLD).
    "frost_hold": False,
}


_MR_MIN, _MR_PMAX = 0.6, 3.0


_T2_DATA = {"tibber_token": "x", "weather_entity": "weather.home"}


def _t2_coord(**config):
    """A live coordinator over the fake bus, with config overrides applied."""
    return HeatPumpOptimizerCoordinator(
        FakeHass(), FakeEntry(data=dict(_T2_DATA, **config))
    )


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


class _PaCoord:
    def __init__(self, options, duties="dds-", flow=True, duty="control"):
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
        self._thermal_params = _PaNS(dhw_setpoint=48.0, dhw_max_temp=48.0, dhw_cycle_temp=None)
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
        thermal=None, params=SimpleNamespace(dhw_min_temp=40.0) if nodhw else SimpleNamespace(dhw_enabled=True, dhw_min_temp=40.0),
        action={"heat_pump_on": True}, measured_power_kw=None, disinfecting=disinfecting)


_sh_none = SimpleNamespace(active=lambda _c, _n: False)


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
# the run. On the default indoor
# unit the set-point is the planned room temperature (21), which any running
# pump's return is over, so there, and without a return sensor, the test is the
# age of the mode record the write replaced, at ``SOURCE_LEG_MIN_S`` exactly.
def _ds_plan(*steps):
    """A plan of (start second, space kW, hot-water kW) steps."""
    return SimpleNamespace(
        timestamps=[_DS_T0 + timedelta(seconds=s) for s, _space, _dhw in steps],
        power_schedule=[space for _s, space, _dhw in steps], dhw_power_schedule=[dhw for _s, _space, dhw in steps],
        optimal_setpoints=[21.0] * len(steps))


# One leg rule (R10-DUTY-SWITCH-PLANNER-PRICE carry c3ad1545): the planner's
# leg_ends, under the rule the learner's pairs give, reads the legs the
# arbiter serves, for every order and whole-step case above.
_DS_LEG = {"d": _ds_legs.DHW, "s": _ds_legs.SPACE}


# Only the arbiter (which reports and reads the split), the sensor (which
# publishes) and the coordinator (whose factory reset voids the store, and which
# hands the planner's read to a solve's configuration, R10-DUTY-SWITCH-PLANNER-PRICE,
# and the settled running class to a solve's inputs, R11-OUTSIDE-HONEST-STARTS-RUNS)
# name the module; arbiter and planner read the estimate through one leg rule.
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
    c._house_heat_loss_samples = samples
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
        self.hass = FakeHass({
            _FB_SET: FakeState("26.0", attributes={"min": 15, "max": 45, "step": step}),
            _FB_RETURN: FakeState("25.9", unit="°C"),
        })
        config = {
            "pump_duty_mode": "control", "space_setpoint_entity": _FB_SET,
            "space_setpoint_unit": unit, "heat_pump_return_temp_entity": _FB_RETURN,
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
            dhw_setpoint=48.0, dhw_max_temp=48.0, min_electrical_power=0.53, max_electrical_power=2.2)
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


def _fb_sim(*, minutes=180, hyst=0.5, stop_hyst=None, clamp=(10.0, 50.0), revert_at=None,
            defrost=(), seed=7, **coord_kw):
    """Run the controller and the arbiter for ``minutes``; a dict of traces.

    One pass at each minute, plus a listener pass at a random second in about
    a third of the minutes; the physics steps every 10 s. ``revert_at`` (min)
    drops the register to 35.0 degC with the compressor still running (the
    SHI's 600 s volatility); ``defrost`` is a set of minutes the flag reads on.
    """
    rng = _fb_random.Random(seed)
    coord = _FbCoord(**coord_kw)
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
        run = held.feedback
        trace.append((minute, hz, _fb_draw_kw(hz), reg, ret,
                      None if run is None else run.start))
    return {"coord": coord, "held": held, "starts": starts, "writes": writes,
            "trace": trace, "issues": issues_seen}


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
