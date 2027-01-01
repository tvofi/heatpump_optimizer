"""D16.M2, the writers outside the arbiter's pass: supply switch, compressor frequency, curve offset, MQTT displace,
mixing valve. Metric: delivered values that differ from the plan's step or the action cut for it, per state.
Key: the delivered call against the plan arrays (kW, supply on where either schedule is above 0) and the action.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/writers.py
Expected: violations 0. Baseline 9b111749. Machine: 4-core Linux container.
Hooks heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._command_frequency, ._command_valve_target,
.async_publish_current_action, ._apply_action. Perturbation: the plan's run booked two steps later, --late -> up."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D16/s1")
from rig import *  # noqa: F401,F403
from harness import learners_of
c0, t0 = time.process_time(), time.thread_time()
LATE = "--late" in sys.argv
bad = n = 0
EXTRA = dict(compressor_freq_entity="number.freq", freq_control_mode="control", heat_curve_displace_entity="number.curve",
             heat_curve_target_kind="offset", ecl110_displace_set_topic="t/set", ecl110_displace_min=-5.0, ecl110_displace_max=5.0,
             mixing_valve_mode="smart_write", mixing_valve_write_entity="number.valve", mixing_valve_target=22.0)


async def cycle(c, now):
    dt_util.freeze(now)
    await c._update_current_state()
    await c._apply_action()
    await c._async_step_tail()


for st in KW:
    c = coordinator(st, switch="off" if sum(KW[st]) else "on", extra=EXTRA, outdoor=8, plan_obj=plan(st, k=4 if LATE else 2, steps=2))
    c._optimization_result.dhw_temp_trajectory = [45.0] * N
    for ent, v, a in (("number.freq", "20", {"min": 20.0, "max": 100.0, "step": 1}), ("number.curve", "0", {"min": -4, "max": 4, "step": 1}),
                      ("number.valve", "20", {"min": 15, "max": 30, "step": 0.5})):
        c.hass.states.set(ent, FakeState(v, attributes=a, unit={"number.freq": "Hz"}.get(ent, "°C")))
    for f in range(20, 101, 4):
        for _ in range(40):
            learners_of(c).freq_map.observe(float(f), f / 20.0, 20.0, 100.0)
    c._freq_last_write = None
    s, d = KW[st]
    want = {"displace": -2.0, "valve": 21.5}
    c._current_action = {"mode": "eco", "power": s, "dhw_power": d, "heat_pump_on": s + d > 0, "displace_value": want["displace"], "valve_target": want["valve"]}
    asyncio.run(cycle(c, at(2)))
    got = {}
    for dom, svc, data in c.hass.services.calls:
        got[data.get("entity_id") or data.get("topic")] = svc if "turn_" in svc else data.get("value", data.get("payload", data.get("option")))
    exp = {"switch.hp": "turn_on" if s + d else "turn_off", "number.curve": -2, "t/set": "-2", "number.valve": 21.5}
    miss = {k: (got.get(k), v) for k, v in exp.items() if str(got.get(k)) != str(v)}
    hz = got.get("number.freq")
    if (s + d > 0) != (hz is not None) or (hz is not None and abs(hz - min(100.0, 20.0 * (s + d))) > 4.0):
        miss["number.freq"] = (hz, 20.0 * (s + d))
    n += 5; bad += len(miss)
    print(f"{st}: Hz={hz} for {s + d} kW; differs={miss}; raw={got}")
print(f"RESULT writer_violations{'_late' if LATE else ''}={bad} of {n} writes")
footer(c0, t0)
