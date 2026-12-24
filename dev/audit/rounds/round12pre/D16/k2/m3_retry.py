"""D16 M3 (timing, held write released): a step-tail write that failed once at the step
boundary (the device raised; the writer's latch holds it: heat_curve 'heat_curve_write',
coordinator 'valve_write', the frequency's except arm, the MQTT arm's except) lands in the step
its action was cut for, not at the next boundary or cycle.

Metric (one line): stale_minutes = minutes of steps 1..3 (ticks at T0+15.5 .. T0+59.5 min, the
production minute tick pump_arbiter.supply_tick; no cycle in the window: the cycle ran at
T0+1 and, at optimization_interval 60, runs next at T0+61) during which the entity's state (what the device took,
applied by tests/plants._r11ar_settle) differs from the harness plan's index-1 value
(plain indexing of displace_schedule / valve_target_schedule / power_schedule+dhw via the
stubbed freq map).

Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m3_retry.py [--perturb] [--null]
Expected unperturbed: number.valve 15 and number.freq 15 (re-sent at the next boundary, step 2);
number.offset 45 and mqtt:ecl110/displace/set 45 (heat_curve.publish answers True after a failed
send, so the boundary dedupe heat_curve.already_sent suppresses every retry until the next cycle).
--perturb (in memory, one line in pump_arbiter._step_writes: held.step_pending = run is not
None, i.e. the tick re-runs the tail every minute) -> valve 1, freq 1, offset/mqtt stay 45.
--perturb2 (in memory, heat_curve.publish returns False when an arm failed) -> offset/mqtt 15.
--perturb --perturb2 -> all 1.  --null (no failure injected) -> all 0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.  Machine: shared audit box.
Count key: the entity state as set by the calls that reached hass.services.async_call.
Instrumented symbols: coordinator._async_step_tail / _command_valve_target / _command_frequency,
heat_curve.write_displace/_send, heat_curve.publish_ecl110_topics, pump_arbiter.supply_tick/_step_writes.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio, tempfile, argparse, time
from datetime import timedelta
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="d16k2_")
os.environ.setdefault("HPO_PLANDATA", TMP)

import m3_tail as M  # noqa: E402  (same plant, plan, oracle)
import plants as P  # noqa: E402
from heatpump_optimizer import pump_arbiter as pa  # noqa: E402
from heatpump_optimizer.plan_step import plan_step_start  # noqa: E402

KEYS = ["number.valve", "number.offset", "number.freq", "mqtt:ecl110/displace/set"]


def perturb():
    async def _step_writes(held, wiring, now, **tail):
        step, inp = plan_step_start(now), wiring.inputs()
        run = wiring.tail if not inp.entry_released and pa.step_gate(inp, now) else None
        if run is not None and held.step_cut != step:
            wiring.recut()
        held.step_cut = step
        held.step_pending = bool(run is not None and (await run(**tail) or True))  # the one-line edit
        return run is not None
    pa._step_writes = _step_writes


def perturb2():
    from heatpump_optimizer import heat_curve as hc, fault_hold, off_restore, log_latch

    async def publish(hass, entry, config, displace_int, legacy_payload, *, mode_off=False, released=False):
        if fault_hold.holding(entry, hass, config, off=mode_off, released=released):
            return False
        await off_restore.async_arm(hass, entry, config, hc.MQTT_CONSUMER)
        sent = await hc.publish_ecl110_topics(hass, config.ecl110_displace_set_topic, config.ecl110_command_topic,
                                              config.ecl110_mqtt_qos, config.ecl110_mqtt_retain, displace_int, legacy_payload)
        if config.heat_curve_displace_entity and not mode_off:
            persistent = config.heat_curve_target_kind == hc.HEAT_CURVE_KIND_PERSISTENT
            await (hc.write_persistent if persistent else hc.write_displace)(hass, entry, config, displace_int)
        return sent and "heat_curve_write" not in log_latch._HELD_CONDITIONS.get(entry, {})  # the edit
    hc.publish = publish


def state_of(hass, key):
    s = hass.states.get(key).state
    try:
        return float(s) if not key.startswith("mqtt:") else str(s)
    except ValueError:
        return s


async def run(key, null):
    hass, c = M.coord()
    plan = M.build_plan()
    await M.cycle(c, plan, 1, 1)
    P._r11ar_settle(hass)
    c._freq_last_write = None
    real = hass.services.async_call
    armed = {"on": not null}

    async def flaky(domain, service, data=None, **kw):
        if armed["on"] and P._r11ar_key(data or {}) == key:
            armed["on"] = False
            raise RuntimeError("device timeout (injected once)")
        return await real(domain, service, data, **kw)
    hass.services.async_call = flaky
    want = M.oracle(plan, 1)[key]
    stale, m = 0, 15.5
    while m < 60:
        now = M.at(m)
        c._last_optimization = now
        held = pa.state_for(c)
        await pa.supply_tick(held, held.wiring, now)
        P._r11ar_settle(hass)
        if state_of(hass, key) != (float(want) if not key.startswith("mqtt:") else want):
            stale += 1
        m += 1.0
    return stale


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    ap.add_argument("--perturb2", action="store_true")
    ap.add_argument("--null", action="store_true")
    a = ap.parse_args()
    if a.perturb:
        perturb()
    if a.perturb2:
        perturb2()
    for key in KEYS:
        print(f"RESULT stale_minutes_{key.replace(':', '_').replace('/', '_')}={asyncio.run(run(key, a.null))} minutes")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT perturbed={int(a.perturb)} perturbed2={int(a.perturb2)} null={int(a.null)} flag")


if __name__ == "__main__":
    main()
