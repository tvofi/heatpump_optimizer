#!/usr/bin/env python3
"""D12-p3 lead 2: does the live peak guard engage and publish suppression on a plant with no lever?

Metric (one line): effect[arm] = size of the symmetric multiset difference of actuator service calls
(domain, service, entity_id|topic, value|payload) between the ENGAGED run (two 6 kW house-power events over a
2.3 kW fuse) and the QUIET run (two 0.5 kW events), over the guard transition plus the next real cycle;
flag[arm] = coordinator.data["peak_guard_suppressing"] after that cycle.
Count key: FakeHass.services.calls (what production sent) and the coordinator's published payload.
Instrumented: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._on_power_event (-> power_guard:GuardState.update,
_async_peak_guard_transition -> async_publish_current_action -> heat_curve.publish) and ._async_update_data
(dhw_planner peak_guard_active gate).
Arms: nolever (no DHW, no curve surface, supply switch + flow set-point present), ecl (+ ECL110 /set topic),
number (+ number curve-offset entity), dhw (GEN DHW tank + sensor, no curve surface).
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/peak_guard_lever.py [--rooms]
Perturbation: adding one lever (ecl/number/dhw arm) to the nolever plant; effect must move from 0 to >0 while flag stays True.
"""
import asyncio, importlib.util, logging, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
ROOMS = "--rooms" in sys.argv
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from collections import Counter
from types import SimpleNamespace
from harness import FakeState
from heatpump_optimizer import const as c
import numpy as np
logging.disable(logging.CRITICAL)

W = lambda v: FakeState(str(v), attributes={"unit_of_measurement": "W", "device_class": "power"})
NODHW = {k: v for k, v in S.GEN_BASE.items() if k not in (c.CONF_DHW_TANK_VOLUME, c.CONF_DHW_TEMP_ENTITY)}
COMMON = {c.CONF_PEAK_GUARD_ENABLED: True, c.CONF_MAIN_FUSE_A: 10, c.CONF_MAIN_FUSE_PHASES: 1,
          c.CONF_HOUSE_POWER_ENTITY: "sensor.house_power", c.CONF_POWER_ENTITY: "sensor.hp_power",
          c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp", c.CONF_SPACE_SETPOINT_ENTITY: "number.flow_sp",
          c.CONF_SPACE_SETPOINT_UNIT: "flow", c.CONF_PUMP_DUTY_MODE: "control"}
CSTATES = {"sensor.house_power": W(1500), "sensor.hp_power": W(1200), "switch.hp": FakeState("on"),
           "number.flow_sp": S.T(35, min=20, max=55, step=1)}
ARMS = {
    "nolever": ({**NODHW, c.CONF_DHW_ENABLED: False}, {}),
    "ecl": ({**NODHW, c.CONF_DHW_ENABLED: False, c.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl110/displace/set"}, {}),
    "number": ({**NODHW, c.CONF_DHW_ENABLED: False, c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve_off",
                c.CONF_HEAT_CURVE_TARGET_KIND: "offset"},
               {"number.curve_off": FakeState("0", attributes={"unit_of_measurement": "°C", "min": -10, "max": 10, "step": 1})}),
    "dhw": ({**S.GEN_BASE}, {}),
}


def key(d, s, p):
    p = p or {}
    tgt = p.get("entity_id") or p.get("topic")
    val = p.get("value", p.get("temperature", p.get("payload", p.get("option"))))
    return (d, s, str(tgt), str(val))


def run(arm, kw):
    cfg, st = ARMS[arm]
    cfg = {**cfg, **COMMON}
    states = {**S.GEN_STATES, **CSTATES, **st}
    if cfg.get(c.CONF_DHW_ENABLED) is False:
        states.pop("sensor.dhw", None)
    if ROOMS:
        cfg[c.CONF_ROOM_TEMPERATURE_ENTITIES] = ["climate.r1", "climate.r2"]
        states["climate.r1"] = FakeState("heat", attributes={"current_temperature": 20.1, "temperature": 21.0})
        states["climate.r2"] = FakeState("heat", attributes={"current_temperature": 20.6, "temperature": 21.0})
    hass, coord = S.build(cfg, states, entry_id=f"pg_{arm}_{kw}_{ROOMS}")

    async def go():
        tasks = []
        hass.async_create_task = lambda coro, name=None, eager_start=True: tasks.append(asyncio.ensure_future(coro)) or tasks[-1]
        await coord._async_update_data()
        await coord._async_setup_peak_guard()
        registered = coord._unsub_peak_guard is not None
        n0 = len(hass.services.calls)
        for _ in range(2):
            coord._peak_guard._last_event = None  # past the 10 s throttle
            hass.states.set("sensor.house_power", W(kw * 1000))
            coord._on_power_event(SimpleNamespace(data={"new_state": hass.states.get("sensor.house_power")}))
        if tasks:
            await asyncio.gather(*tasks)
        trans = [key(*x) for x in hass.services.calls[n0:]]
        hass.states.set("sensor.house_power", W(1500))  # same reading into the next cycle in both runs
        n1 = len(hass.services.calls)
        data = await coord._async_update_data()
        cyc = [key(*x) for x in hass.services.calls[n1:]]
        plan = coord._optimization_result
        dhw2h = None
        if plan is not None and getattr(plan, "dhw_power_schedule", None):
            dhw2h = round(float(np.sum(np.asarray(plan.dhw_power_schedule)[:8])), 3)
        flag = (data or coord.data or {}).get("peak_guard_suppressing")
        return registered, trans, cyc, flag, dhw2h, list(coord._peak_guard.evidence)
    return asyncio.run(go())


fails = 0
for arm in ARMS:
    reg, tE, cE, fE, dE, ev = run(arm, 6.0)
    _, tQ, cQ, fQ, dQ, _ = run(arm, 0.5)
    a, b = Counter(tE + cE), Counter(tQ + cQ)
    diff = (a - b) + (b - a)
    effect = sum(diff.values())
    print(f"ARM {arm}\tregistered={reg}\tflag[engaged]={fE} flag[quiet]={fQ}\ttransition_calls[engaged]={tE}\t"
          f"dhw_kwh_first2h engaged={dE} quiet={dQ}\tevidence={ev[-1:] }")
    print(f"   diff={sorted(diff.elements())}")
    lever_effect = effect + (0 if dE == dQ else 1)
    print(f"RESULT effect_{arm}={lever_effect} count (flag_engaged={fE}, rooms={ROOMS})")
    if fE and lever_effect == 0:
        fails += 1
print(f"RESULT suppressing_published_with_no_effect={fails} count")
