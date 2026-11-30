from types import SimpleNamespace as _PaNS  # noqa: E402
from harness import FakeEntry as _pa_entry  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO as _PA_AUTO, MODE_OFF as _PA_OFF  # noqa: E402
from heatpump_optimizer import diagnostics as _fh_diag  # noqa: E402
from heatpump_optimizer import pump_arbiter as _fb_pa  # noqa: E402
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
import asyncio as _fb_aio  # noqa: E402
