from heatpump_optimizer.thermal_model import ThermalParameters as _r9f12_tp  # noqa: E402
from harness import FakeEntry as _StoreFakeEntry, FakeHass as _StoreFakeHass
import asyncio as _asyncio
from harness import FakeEntry, FakeHass
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from homeassistant.util import dt as dt_util
_T1_DATA = {"tibber_token": "x", "weather_entity": "weather.home"}
def _t1_coord(**config):
    """A live coordinator over the fake bus, with config overrides applied."""
    c = HeatPumpOptimizerCoordinator(
        FakeHass(), FakeEntry(data=dict(_T1_DATA, **config))
    )
    return c
from homeassistant.util import dt as _rc2_dt_util  # noqa: E402
from heatpump_optimizer import services as _f14_services  # noqa: E402
from homeassistant.helpers import storage as _f14_storage  # noqa: E402
class _T1DictStore:
    def __init__(self, payload):
        self._payload = payload

    async def async_load(self):
        return self._payload
_T2_DATA = {"tibber_token": "x", "weather_entity": "weather.home"}
def _t2_coord(**config):
    """A live coordinator over the fake bus, with config overrides applied."""
    return HeatPumpOptimizerCoordinator(
        FakeHass(), FakeEntry(data=dict(_T2_DATA, **config))
    )
from heatpump_optimizer import setpoint_check as _p8_sp  # noqa: E402
from heatpump_optimizer import issues as _p8_issues  # noqa: E402
import asyncio as _pa_aio  # noqa: E402
from types import SimpleNamespace as _PaNS  # noqa: E402
from heatpump_optimizer import pump_arbiter as _pa  # noqa: E402
from harness import FakeEntry as _pa_entry  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO as _PA_AUTO, MODE_OFF as _PA_OFF  # noqa: E402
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
from heatpump_optimizer import off_restore as _pa_orr  # noqa: E402
def _pa_own(coord, signals):
    held = _pa.own(coord, signals)
    return _pa_aio.run(held) if _pa_aio.iscoroutine(held) else held
_pa_dhw = PumpSignals(mode=pump_mode.MODES[pump_mode.MODE_DHW], mode_observed=True)
def _pa_settled(coord, minutes=0):
    """Run one pass and report back exactly what was written, as a device would."""
    _pa_run(coord, minutes)
    for domain, _svc, data in coord.hass.services.calls:
        value = data.get("option", data.get("value"))
        coord.device(data["entity_id"], str(value))
    coord.hass.services.calls.clear()
_pa_heat = PumpSignals(mode=pump_mode.MODES[pump_mode.MODE_HEAT], mode_observed=True)
from heatpump_optimizer import off_restore as _pa_or  # noqa: E402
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
