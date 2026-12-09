"""Reviewer's probe (rev-4155): does gating the meter listener on the lever change what the
capacity-tariff PeakTracker receives on a lever-less install with the guard and the peak tariff on?
Live HA delivers meter events only to a registered listener, so events are fed iff registered.
Metric: tracker window samples fed by meter events, and the tracker's window mean after 3 events."""
import asyncio, importlib.util, logging, os, sys, json
sys.path[:0] = ["tests", "custom_components"]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from types import SimpleNamespace
from harness import FakeState
from heatpump_optimizer import const as c
logging.disable(logging.CRITICAL)
W = lambda v: FakeState(str(v), attributes={"unit_of_measurement": "W", "device_class": "power"})
NODHW = {k: v for k, v in S.GEN_BASE.items() if k not in (c.CONF_DHW_TANK_VOLUME, c.CONF_DHW_TEMP_ENTITY)}
COMMON = {c.CONF_PEAK_GUARD_ENABLED: True, c.CONF_PEAK_TARIFF_ENABLED: True,
          c.CONF_HOUSE_POWER_ENTITY: "sensor.house_power", c.CONF_POWER_ENTITY: "sensor.hp_power",
          c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp", c.CONF_SPACE_SETPOINT_ENTITY: "number.flow_sp",
          c.CONF_SPACE_SETPOINT_UNIT: "flow", c.CONF_PUMP_DUTY_MODE: "control"}
CSTATES = {"sensor.house_power": W(1500), "sensor.hp_power": W(1200), "switch.hp": FakeState("on"),
           "number.flow_sp": S.T(35, min=20, max=55, step=1)}
ARMS = {"nolever": {**NODHW, c.CONF_DHW_ENABLED: False},
        "ecl": {**NODHW, c.CONF_DHW_ENABLED: False, c.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl110/displace/set"}}
for arm, cfg in ARMS.items():
    states = {**S.GEN_STATES, **CSTATES}; states.pop("sensor.dhw", None)
    hass, coord = S.build({**cfg, **COMMON}, states, entry_id=f"tp_{arm}")
    async def go():
        hass.async_create_task = lambda coro, name=None, eager_start=True: asyncio.ensure_future(coro)
        await coord._async_update_data()
        await coord._async_setup_peak_guard()
        reg = coord._unsub_peak_guard is not None
        t = coord._peak_tracker
        before = (t._window_samples, round(t._window_mean() or 0, 3) if hasattr(t, "_window_mean") else None)
        for kw in (4.0, 6.0, 5.0):
            hass.states.set("sensor.house_power", W(kw * 1000))
            if reg:  # live HA: the event reaches only a registered listener
                coord._peak_guard._last_event = None
                coord._on_power_event(SimpleNamespace(data={"new_state": hass.states.get("sensor.house_power")}))
        after = (t._window_samples, round(t._window_mean() or 0, 3) if hasattr(t, "_window_mean") else None)
        return reg, before, after, coord.data.get("peak_guard_suppressing") if coord.data else None
    reg, b, a, flag = asyncio.run(go())
    print(f"ARM {arm}\tregistered={reg}\ttracker(samples, window_mean_kw) before={b} after_3_meter_events={a}\tevent_samples_fed={a[0]-b[0]}")
