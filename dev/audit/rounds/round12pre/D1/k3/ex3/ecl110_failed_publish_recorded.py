"""D1 k3 ex3: an ECL110 MQTT publish that raised is recorded as the command in force.

Metric: boundary_retries = MQTT publish attempts made by a step-boundary call
(`async_publish_ecl110_command(..., boundary=True)`) for the SAME displace right
after a cycle call whose every `mqtt.publish` raised. Key: calls that reach
`hass.services.async_call("mqtt", "publish", ...)`, counted at the service
registry. A boundary call skips only "a command in force" (heat_curve.already_sent),
so a correct seam retries the refused displace there (>=1); the baseline
records the refused payload as sent (heat_curve.publish returns True regardless
of publish_ecl110_topics' verdict) and the boundary call sends nothing (0).
Instrumented symbols: heatpump_optimizer.heat_curve:publish,
heatpump_optimizer.heat_curve:publish_ecl110_topics,
heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator.async_publish_ecl110_command.

Command (from the repository root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/ecl110_failed_publish_recorded.py
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/ecl110_failed_publish_recorded.py --perturb
Expected at baseline: RESULT boundary_retries=0, RESULT control_boundary_sends=0.
Under --perturb (publish returns publish_ecl110_topics' own verdict, a one-line
edit): RESULT boundary_retries=1, RESULT control_boundary_sends=0.
Null control: the broker accepts the first publish; the boundary call for the
same displace must then send nothing in both readings.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import logging  # noqa: E402
import resource  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="ex3_ecl_"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402

from heatpump_optimizer import const, fault_hold, heat_curve, off_restore  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

logging.disable(logging.CRITICAL)
PERTURB = "--perturb" in sys.argv


async def _perturbed_publish(hass, entry, config, displace_int, legacy_payload, *, mode_off=False, released=False):
    """heat_curve.publish with its MQTT verdict returned (the one-line fix)."""
    if fault_hold.holding(entry, hass, config, off=mode_off, released=released):
        return False
    await off_restore.async_arm(hass, entry, config, heat_curve.MQTT_CONSUMER)
    sent = await heat_curve.publish_ecl110_topics(
        hass, config.ecl110_displace_set_topic, config.ecl110_command_topic,
        config.ecl110_mqtt_qos, config.ecl110_mqtt_retain, displace_int, legacy_payload)
    return sent


def run(broker_fails: bool) -> int:
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0", unit="°C"))
    hass.states.set("sensor.outdoor", FakeState("-3.0", unit="°C"))
    attempts = []

    async def mqtt_publish(call):
        attempts.append(dict(call.data))
        if broker_fails and len(attempts) == 1:
            raise RuntimeError("broker refused the publish")

    hass.services.async_register("mqtt", "publish", mqtt_publish)
    cfg = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl110/displace/set",
    }
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id=f"ex3_ecl_{broker_fails}"))
    coord._current_action = {"displace_value": -3.0, "heat_pump_on": True, "mode": "x"}

    async def go():
        await coord.async_publish_ecl110_command(-3.0, True, reason="cycle", boundary=False)
        first = len(attempts)
        await coord.async_publish_ecl110_command(-3.0, True, reason="step", boundary=True)
        return first, len(attempts) - first

    first, boundary = asyncio.run(go())
    print(f"  broker_fails={broker_fails}: cycle attempts={first}, boundary attempts={boundary}, "
          f"recorded payload displace={coord._ecl110_last_payload.get('command', {}).get('displace')}")
    return boundary


def main() -> None:
    c0, th0 = time.process_time(), time.thread_time()
    patcher = mock.patch.object(heat_curve, "publish", _perturbed_publish) if PERTURB else None
    if patcher:
        patcher.start()
    try:
        retries = run(broker_fails=True)
        control = run(broker_fails=False)
    finally:
        if patcher:
            patcher.stop()
    print(f"RESULT boundary_retries={retries} publishes")
    print(f"RESULT control_boundary_sends={control} publishes")
    print(f"RESULT perturbed={int(PERTURB)}")
    print(f"RESULT thread_factor={(time.process_time() - c0) / max(time.thread_time() - th0, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")


if __name__ == "__main__":
    main()
