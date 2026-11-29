NOW = datetime(2026, 2, 1, 12, 0, tzinfo=UTC)
from types import SimpleNamespace
import asyncio as _asyncio
from harness import FakeEntry as _FakeEntry, FakeHass as _FakeHass
from heatpump_optimizer.coordinator import (
    HeatPumpOptimizerCoordinator as _Coord,
)
from heatpump_optimizer import mixing_valve as _mv  # noqa: E402
from heatpump_optimizer.optimizer import (  # noqa: E402
    HeatPumpOptimizer as _StoreOpt,
    OptimizationConfig as _StoreCfg,
    OptimizationResult as _StoreRes,
    _Horizon,
    _price_ranked_start,
)
from heatpump_optimizer import thermal_model as _ct_tm  # noqa: E402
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
_CT_PRICES = np.full(96, 1.5)
def _two_zone_learner(*, lower_entity=None, ratio=1.0, **extra):
    cfg = {
        "tibber_token": "x",
        "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor",
        # Two-zone is inferred from the presence of zone settings rather than a
        # flag, so a bare `two_zone_enabled` would silently do nothing.
        "upper_floor_thermal_mass": 3.0,
        "lower_floor_thermal_mass": 8.0,
    }
    if lower_entity:
        cfg["lower_floor_temp_entity"] = lower_entity
    cfg.update(extra)
    c = _Coord(_FakeHass({}), _FakeEntry(data=cfg))
    c._apply_lower_floor_loss_ratio(ratio)
    return c
from harness import FakeEntry, FakeHass
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from zoneinfo import ZoneInfo as _BoZone  # noqa: E402
_BO_TZ = _BoZone("Europe/Stockholm")
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _BoOpt  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig as _BoOptCfg  # noqa: E402
from heatpump_optimizer.tariff import peak_cost_batch as _bo_pcb  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel as _BoModel  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters as _BoParams  # noqa: E402
def _bo_opt(ct):
    return _BoOpt(_BoModel(_BoParams()), _BoOptCfg(
        peak_price_per_kw=ct.marginal_price_per_kw, peak_threshold_kw=6.0,
        peak_window_minutes=ct.window_minutes, peak_count=ct.peaks_averaged,
        peak_months=ct.months, peak_hours=ct.peak_hours,
        peak_weekdays_only=ct.weekdays_only, peak_offpeak_factor=ct.offpeak_factor,
        peak_distinct_days=ct.distinct_days,
    ))
from types import SimpleNamespace as _NS
from homeassistant.util import dt as dt_util
_T6 = datetime(2026, 3, 28, 12, 0, tzinfo=UTC)
from heatpump_optimizer import driving_grade as _gd_mod  # noqa: E402
import heatpump_optimizer as _integ
from heatpump_optimizer.const import DOMAIN as _DOMAIN
from harness import (
    ha_setup_component as _ha_setup_component,
    ha_setup_entry as _ha_setup_entry,
    ha_unload_entry as _ha_unload_entry,
)
def _seed_prices(hass, entity_id="sensor.prices", hours=48, base=0.5):
    """A Nord-Pool-style sensor with ``hours`` fresh hourly rows."""
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set(
        entity_id,
        FakeState(
            str(base),
            attributes={
                "raw_today": [
                    {
                        "start": (now + timedelta(hours=h)).isoformat(),
                        "value": round(base + 0.1 * (h % 4), 3),
                    }
                    for h in range(hours)
                ]
            },
        ),
    )
_LC_DATA = {
    "price_source": "entity",
    "price_entity": "sensor.prices",
    "weather_entity": "weather.home",
    # No outdoor sensor and no forecast: the frost hold would keep every OFF
    # back, so the switch tests built on this entry opt out; the frost hold's
    # own tests opt in (R11-OWNER-FROST-HOLD).
    "frost_hold": False,
}
from homeassistant.exceptions import (  # noqa: E402
    HomeAssistantError as _svc_hae,
    ServiceValidationError as _svc_sve,
)
_SVC_KEYS = {
    "run_optimization_no_prices": ({"entry_ids"}, "hae"),
    "run_optimization_solve_failed": ({"entry_ids"}, "hae"),
    "simulate_plan_no_plan": ({"entry_ids"}, "hae"),
    "simulate_plan_no_prices": ({"entry_ids"}, "hae"),
    "simulate_plan_invalid_windows": ({"windows", "error"}, "sve"),
    "simulate_plan_failed": ({"entry_ids", "error"}, "hae"),
    "restore_learned_snapshot_no_snapshot": ({"entry_ids"}, "hae"),
    "restore_learned_snapshot_no_refit": ({"entry_ids"}, "hae"),
    "set_thermal_params_invalid_dhw_windows": ({"windows", "error"}, "sve"),
    "set_thermal_params_house_field_two_zone": ({"field"}, "sve"),
    "set_thermal_params_zone_field_one_zone": ({"field"}, "sve"),
    "factory_reset_not_applied": ({"entry_id"}, "hae"),
}
def _svc_call(hass, service, data):
    """Drive one service call; return ("returned", value) or ("raised", err)."""
    try:
        return "returned", _asyncio.run(
            hass.services.async_call(_DOMAIN, service, data)
        )
    except _svc_hae as err:
        return "raised", err
def _svc_why(outcome, key):
    """Why `outcome` is not a translated raise of `key` ("" when it is one)."""
    kind, err = outcome
    want_ph, want_cls = _SVC_KEYS[key]
    if kind != "raised":
        return f"returned {err!r} instead of raising"
    if want_cls == "sve" and not isinstance(err, _svc_sve):
        return f"raised {type(err).__name__}, not ServiceValidationError"
    if want_cls == "hae" and isinstance(err, _svc_sve):
        return f"raised ServiceValidationError for an operational failure: {err}"
    problems = []
    if getattr(err, "translation_domain", None) != _DOMAIN:
        problems.append(
            f"translation_domain={getattr(err, 'translation_domain', None)!r}"
        )
    if getattr(err, "translation_key", None) != key:
        problems.append(
            f"translation_key={getattr(err, 'translation_key', None)!r} "
            f"want {key!r}"
        )
    ph = getattr(err, "translation_placeholders", None) or {}
    if set(ph) != want_ph:
        problems.append(f"placeholders={sorted(ph)} want={sorted(want_ph)}")
    elif any(not isinstance(v, str) or not v for v in ph.values()):
        problems.append(f"placeholder values not non-empty strings: {ph!r}")
    if not str(err):
        problems.append("the English message is empty (str(err) must inform)")
    return "; ".join(problems)
def _svc_check(name, outcome, key):
    R.check(name, not _svc_why(outcome, key), _svc_why(outcome, key) or "ok")
import logging as _logging  # noqa: E402
class _LogCapture(_logging.Handler):
    def __init__(self):
        super().__init__(level=_logging.DEBUG)
        self.records = []

    def emit(self, record):
        self.records.append((record.levelno, record.getMessage()))
import heatpump_optimizer.coordinator as _coord_mod
class _SolveHass(_FakeHass):
    """Real tasks, a recording service registry, and a holdable executor.

    ``spawn_real`` is off while the coordinator is constructed, so the ten
    fire-and-forget store loads `__init__` spawns are closed rather than run:
    the simulated disk is class-level and shared across this whole file, and a
    timestamp some earlier case wrote is not an input these checks want.
    """

    spawn_real = False

    def __init__(self, states=None) -> None:
        super().__init__(states)
        self.state_listeners = []
        self.entered = None
        self.release = None

    def async_create_task(self, coro, name=None, eager_start=None):
        if not self.spawn_real:
            coro.close()
            return None
        try:
            loop = _asyncio.get_running_loop()
        except RuntimeError:
            coro.close()
            return None
        return loop.create_task(coro)

    async def async_add_executor_job(self, func, *args):
        if self.entered is not None:
            self.entered.set()
        if self.release is not None:
            await self.release.wait()
        return func(*args)
def _solve_coord() -> Coord:
    """A coordinator with prices and forecasts, ready to solve.

    The horizon is anchored on the real clock rather than a fixed day, so the
    published prices are the ones `_forecast_arrays` picks up and the solve
    genuinely runs -- a horizon in the past yields "no_prices" and the
    executor is never reached at all.
    """
    hass = _SolveHass(
        {
            "sensor.indoor": FakeState("21.0", unit="°C"),
            "sensor.outdoor": FakeState("-5.0", unit="°C"),
        }
    )
    coord = Coord(
        hass,
        _FakeEntry(
            data={
                "tibber_token": "x",
                "weather_entity": "weather.home",
                "heat_pump_switch_entity": "switch.heat_pump",
                "indoor_temp_entity": "sensor.indoor",
                "outdoor_temp_entity": "sensor.outdoor",
                # R5-D12-01: the cycle's two MQTT actuations are part of
                # what the #237 guards must let through and then stop, so
                # this solve coordinator carries a CONFIGURED ECL110
                # surface -- unconfigured, the fix on this branch removes
                # the publishes and the null control's 3-call arm would
                # pin nothing about the guards.
                "ecl110_displace_set_topic": "ecl_solve/set",
                "ecl110_command_topic": "ecl_solve/command",
                # Its switch write is one of the three: at -5 °C the frost
                # hold would keep the plan's OFF back (R11-OWNER-FROST-HOLD).
                "frost_hold": False,
            }
        ),
    )
    hass.spawn_real = True
    coord._skip_solve_once = False
    _t0 = dt_util.now().replace(minute=0, second=0, microsecond=0) - timedelta(
        hours=1
    )
    coord._prices = [
        {
            "total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
            "starts_at": (_t0 + timedelta(hours=h)).isoformat(),
            "level": "NORMAL",
        }
        for h in range(48)
    ]
    coord._weather_forecast = [
        {
            "datetime": (_t0 + timedelta(hours=h)).isoformat(),
            "temperature": -5.0,
            "wind_speed": 3.0,
            "precipitation": 0.0,
            "humidity": 85.0,
        }
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [0.0] * 48

    async def _noop():
        return None

    for _name in (
        "_update_current_state",
        "_fetch_tibber_prices",
        "_fetch_weather_forecast",
        "_fetch_solar_forecast",
        "_async_learn_price_shape",
    ):
        setattr(coord, _name, _noop)
    return coord
import profiles as _mb_profiles
from heatpump_optimizer.optimizer import (  # noqa: E402
    OptimizationResult as _BrRes,
)
_br_params = ThermalParameters.from_config(_mb_profiles.house())
from heatpump_optimizer.optimizer import (
    HeatPumpOptimizer as _MbOpt, OptimizationConfig as _MbCfg)
from datetime import datetime, timezone as _tz_wf
from heatpump_optimizer.optimizer import OptimizationResult as _WfOR
from datetime import timedelta as _g9_td
_g9_t0 = datetime(2026, 1, 1, tzinfo=_tz_wf.utc)
_g9_ts = [_g9_t0 + _g9_td(hours=i) for i in range(4)]
_g9_coord = _solve_coord()
_g9_live = _WfOR(
    power_schedule=[0.2] * 4,
    room_temp_trajectory=[21.0] * 5,
    slab_temp_trajectory=[21.0] * 5,
    timestamps=_g9_ts,
    prices=[1.0] * 4,
    predicted_cost=10.0,
    baseline_cost=12.0,
    predicted_savings=2.0,
    savings_percentage=10.0,
    optimal_setpoints=[21.0] * 4,
    status="ok",
    outdoor_temps=[-5.0] * 4,
    dhw_power_schedule=[0.0] * 4,
    dhw_temp_trajectory=[50.0] * 5,
)
async def _g9_fake_await(hass, optimizer, inputs):
    _g9_captured.append(inputs)
    return _g9_live
_g9_bare = _solve_coord()
_T2_DATA = {"tibber_token": "x", "weather_entity": "weather.home"}
def _t2_coord(**config):
    """A live coordinator over the fake bus, with config overrides applied."""
    return HeatPumpOptimizerCoordinator(
        FakeHass(), FakeEntry(data=dict(_T2_DATA, **config))
    )
_T5_DATA = {"tibber_token": "x", "weather_entity": "weather.home"}
_T5_NOW = datetime(2026, 2, 1, 12, 0, 0, tzinfo=UTC)
def _t5_coord(states=None, **config):
    """A live coordinator over the fake bus, with states and config applied."""
    return HeatPumpOptimizerCoordinator(
        FakeHass(states or {}), FakeEntry(data=dict(_T5_DATA, **config))
    )
_t5_sim_limited = _t5_coord()
async def _g8_cyc_mid_solve(*_args, **_kwargs):
    # Each cycle's first solve takes the writes; their request re-runs it once
    # (#1754, D1-s1-03), and the re-run is left quiet so it ends.
    _g8_cyc_calls.append(1)
    if len(_g8_cyc_calls) % 2:
        await _g8_cyc.async_update_thermal_params(
            {"dhw_min_temperature": 38.0, "dhw_idle_min_temperature": 31.0}
        )
        await _g8_cyc.async_set_target_temperature(19.5)
    raise RuntimeError("the solve is not the point here")
from types import SimpleNamespace as _PaNS  # noqa: E402
from heatpump_optimizer import pump_arbiter as _pa  # noqa: E402
from harness import FakeEntry as _pa_entry  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO as _PA_AUTO, MODE_OFF as _PA_OFF  # noqa: E402
_PA_T0 = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)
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
        )

    async def async_set_mode(self, mode):
        self.set_modes.append(mode)
        self._mode = mode

    def device(self, entity, value):
        self.hass.states.get(entity).state = value

    def writes(self):
        return [(d, sv, (data or {}).get("option", (data or {}).get("value")))
                for d, sv, data in self.hass.services.calls]
from heatpump_optimizer import off_restore as _pa_or  # noqa: E402
_pa_orig_delete_issue = _pa.ir.async_delete_issue
_pa_orig_store = _pa._store
