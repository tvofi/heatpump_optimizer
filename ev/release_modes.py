"""Reviewer's instrument (not the finder's): does a breach notice end once the mode stops solving and the limit is gone?
Run from the head's tree root: PYTHONPATH=tests/hastub:tests:custom_components:dev/audit/harnesses python3 release_modes.py
Per mode: one breaching cycle in auto (16 A x 3 fuse, house 10.9 kW, -15 C), async_set_mode, then house 0.5 kW,
+12 C and one cycle 24 h later. Null controls: economy and auto, which solve, must read 0 notices.
"""
import asyncio
import logging
from datetime import timedelta
from multiprocessing import Pool
from unittest import mock

import plan_breach_matrix as m

logging.disable(logging.CRITICAL)


def one(mode):
    m.NOW = m.datetime(2026, 2, 3, 5, 0, tzinfo=m.timezone.utc)
    c = m.build({**m.AXES["limit"]["fuse"], "dhw_enabled": True})
    m.cycle(c)
    before = len(m.published(c)[1])
    with mock.patch.object(m.dt_util, "now", lambda *a, **k: m.NOW), mock.patch.object(m.dt_util, "utcnow", lambda *a, **k: m.NOW):
        asyncio.run(c.async_set_mode(mode))
    c.hass.states.set("sensor.h", m.FakeState("0.5", unit="kW"))
    c.hass.states.set("sensor.o", m.FakeState("12.0", unit="°C"))
    for w in c._weather_forecast:
        w["temperature"] = 12.0
    m.NOW += timedelta(hours=24)
    m.cycle(c)
    seen, notices = m.published(c)
    return f"RESULT mode={mode} notices_before={before} notices_after={len(notices)} space={seen['space']} keys={sorted(notices.values())}"


if __name__ == "__main__":
    with Pool(3) as pool:
        for line in pool.imap(one, ["off", "comfort", "boost", "economy", "auto"]):
            print(line, flush=True)
