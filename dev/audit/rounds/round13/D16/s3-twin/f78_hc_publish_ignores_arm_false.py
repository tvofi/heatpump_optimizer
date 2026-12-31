#!/usr/bin/env python3
"""D16-s3-78 harness (D16.M5): heat_curve.publish ignores off_restore.async_arm returning False and publishes MQTT displace during an in-flight restore.

Metric: busy_mqtt_publishes = count of mqtt.publish service calls emitted by heat_curve.publish while MQTT_CONSUMER is in off_restore held.busy (so off_restore.async_arm returns False).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3-twin/f78_hc_publish_ignores_arm_false.py
Expected: baseline busy_mqtt_publishes=2 count, baseline_sent_returned=1 flag (exact); perturbation (gating heat_curve.publish on off_restore.async_arm's boolean return) gives perturbed_busy_mqtt_publishes=0 count.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import asyncio
import os
import resource
import sys
import time
from datetime import datetime, timezone
from unittest.mock import patch

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../../../tests"))
import harness  # noqa: E402
from homeassistant.helpers import storage as hs  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    coordinator as coord_mod,
    heat_curve,
    off_restore,
)
from heatpump_optimizer.const import (  # noqa: E402
    CONF_ECL110_COMMAND_TOPIC,
    CONF_ECL110_DISPLACE_SET_TOPIC,
    MODE_AUTO,
)


def _sys_stats(t_proc0: float, t_thr0: float) -> tuple[float, float, int]:
    proc_dt = time.process_time() - t_proc0
    thr_dt = max(1e-9, time.thread_time() - t_thr0)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = int(getattr(resource.getrusage(resource.RUSAGE_SELF), "ru_nswap", 0))
    return proc_dt / thr_dt, load1, swapins


async def _run(*, check_arm: bool) -> tuple[int, int, int]:
    hs._reset_store_disk()
    t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    cfg = {
        **harness._LC_DATA,
        CONF_ECL110_DISPLACE_SET_TOPIC: "ecl110/displace/set",
        CONF_ECL110_COMMAND_TOPIC: "ecl110/displace/cmd",
    }
    hass = harness.FakeHass({
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry = harness.FakeEntry(data=dict(cfg), options={}, entry_id=f"f78_{int(check_arm)}")
    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
        coord._mode = MODE_AUTO
        entry.runtime_data = coord
        await off_restore.async_setup(hass, entry, coord.effective_config)
        # Simulate a real in-flight restore of MQTT_CONSUMER: held.busy contains MQTT_CONSUMER.
        held = await off_restore._armed_record(hass, entry)
        held.busy.add(heat_curve.MQTT_CONSUMER)
        arm_returned = await off_restore.async_arm(hass, entry, coord._ctx._config, heat_curve.MQTT_CONSUMER)
        payload = heat_curve.ecl110_legacy_payload("step", True, 3, {"mode": "auto"})
        hass.services.calls.clear()
        if check_arm:
            # Perturbed semantics matching heat_curve.py:473 / 668 / circulation.py:117:
            # abort before publishing when async_arm refuses.
            orig_topics = heat_curve.publish_ecl110_topics

            async def _gated_topics(*a, **kw):
                if not await off_restore.async_arm(hass, entry, coord._ctx._config, heat_curve.MQTT_CONSUMER):
                    return False
                return await orig_topics(*a, **kw)

            with patch.object(heat_curve, "publish_ecl110_topics", _gated_topics):
                sent = await heat_curve.publish(hass, entry, coord._ctx._config, 3, payload)
        else:
            sent = await heat_curve.publish(hass, entry, coord._ctx._config, 3, payload)
        held.busy.discard(heat_curve.MQTT_CONSUMER)
    mqtt_calls = sum(1 for dom, svc, _ in hass.services.calls if dom == "mqtt" and svc == "publish")
    return mqtt_calls, int(sent), int(arm_returned)


async def _main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    base_calls, base_sent, base_arm = await _run(check_arm=False)
    pert_calls, pert_sent, pert_arm = await _run(check_arm=True)
    tf, load1, swapins = _sys_stats(t_proc0, t_thr0)

    print(f"baseline mqtt_calls={base_calls} sent={base_sent} arm_returned={base_arm}")
    print(f"perturbed mqtt_calls={pert_calls} sent={pert_sent} arm_returned={pert_arm}")
    print(f"RESULT busy_mqtt_publishes={base_calls} count")
    print(f"RESULT baseline_sent_returned={base_sent} flag")
    print(f"RESULT baseline_arm_returned={base_arm} flag")
    print(f"RESULT perturbed_busy_mqtt_publishes={pert_calls} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))
