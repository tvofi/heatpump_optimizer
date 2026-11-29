from types import SimpleNamespace as _PaNS  # noqa: E402
from harness import FakeEntry as _pa_entry  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO as _PA_AUTO, MODE_OFF as _PA_OFF  # noqa: E402
import asyncio as _cp_aio  # noqa: E402
from types import SimpleNamespace as _CpNS  # noqa: E402
from harness import FakeEntry as _CpEntry  # noqa: E402
from heatpump_optimizer import boost as _cp_boost  # noqa: E402
from heatpump_optimizer import coordinator as _cp_cmod  # noqa: E402
from heatpump_optimizer import draw_range as _cp_dr  # noqa: E402
from heatpump_optimizer import sysid as _cp_sid  # noqa: E402
_CP_T0 = datetime(2026, 1, 10, 23, 0, tzinfo=UTC)
_CP_OPTS = ("Heating", "DHW (Hot Water)", "Heating + DHW")
_CP_LEAKY = _cp_sid.HousePlant(ua=0.35, capacity=12.0, gains=0.3)
_CP_TIGHT = _cp_sid.HousePlant(ua=0.12, capacity=4.0, gains=0.3)
_CP_WEE = _cp_sid.HousePlant(ua=0.05, capacity=1.2, gains=0.3)
def _cp_cfg(**kw):
    return _cp_sid.SysIdConfig(**kw)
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
    # The fit on an install that cannot probe: one that can arms the probe first.
    s.arm(_CP_T0, learner_samples=0 if kind == "fit" else 482, probe=None if kind == "fit" else _cp_dr.DrawRange())
    s.phase, s._baseline_temp = _cp_sid.PHASE_SETTLING, 21.0
    s._begin_step_phase(_CP_T0, 2.0, 5.0, cop, house)
    return s.phase == _cp_sid.PHASE_STEP, s._step_power, s.phase
class _CpOnCfg(dict):
    system_identification_enabled = True
import random as _fb_random  # noqa: E402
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
import asyncio as _fb_aio  # noqa: E402
import asyncio as _mr_aio  # noqa: E402
from heatpump_optimizer import draw_range as _mr_dr  # noqa: E402
from heatpump_optimizer import pump_arbiter as _mr_pa  # noqa: E402
from heatpump_optimizer import store as _mr_store  # noqa: E402
from dataclasses import replace as _mr_dc_replace  # noqa: E402
_MR_T0 = datetime(2026, 1, 12, 8, 0, tzinfo=timezone.utc)
_MR_MIN0 = int(_MR_T0.timestamp() // 60)
def _mr_pass(minute, written=35.0, drawn=2.0, *, level=2.0, duty="space", origin="plan",
             inlet=30.0, defrost=False):
    return _mr_dr.PassRecord(
        _MR_T0 + timedelta(minutes=minute), written, 25.0, 45.0, 31.0, level, 0.5, 4.0, 45.0,
        inlet, drawn, 4.0, duty, "heat", defrost, origin)
_mr_plain = _mr_dr.DrawRange()
class _MrParams:
    min_electrical_power, max_electrical_power, flow_lift_power_floor_kw = 0.5, 4.0, 0.4
_mr_now = _MR_T0 + timedelta(hours=1)
