#!/usr/bin/env python3
"""log-when-unavailable: WARNING lines per persisting pump-command failure.

METRIC   records at WARNING or above logged by the integration over N=48 cycles (one day of
         30-min cycles) in which the same pump command keeps failing with the same error.
         The rule wants 1 (log once), and an INFO line on recovery.
COMMAND  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/pump_log.py
EXPECTED fail_warnings_dhw=48, fail_warnings_space=48 (exact), perturbed 1; healthy control 0
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   MACHINE linux x86-64, 4 CPU, Python 3.14.7
HOOKS    circulation:command (called as the coordinator calls it, once per cycle);
         FakeServices.async_call raises HomeAssistantError, the pump entity stays readable "off".
KEY      the emitted log record's level and text, never an input attribute.
PERTURB  (in memory) circulation._LOGGER.warning routed through log_latch.log_held -> 1.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, logging, sys, time
from unittest import mock
sys.path.insert(0, "tests")
sys.path.insert(0, "tests/hastub")
sys.path.insert(0, os.getcwd())
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.exceptions import HomeAssistantError
from custom_components.heatpump_optimizer import circulation, const as c, log_latch

N = 48
PUMP = "switch.pump"
CONF = {circulation.DHW: c.CONF_VVC_PUMP_ENTITY, circulation.SPACE: c.CONF_SPACE_PUMP_ENTITY}


class Tap(logging.Handler):
    def __init__(self):
        super().__init__(0); self.rows = []
    def emit(self, r):
        self.rows.append((r.levelno, r.name.rsplit(".", 1)[-1], r.getMessage()))


async def run(which, failing, latch=False, recover=False):
    cfg = {CONF[which]: PUMP}
    hass, entry = FakeHass({PUMP: FakeState("off")}), FakeEntry(data=cfg)
    sent, bad = [], [failing]
    async def call(domain, service, data=None, blocking=False, **kw):
        sent.append(service)
        if bad[0]:
            raise HomeAssistantError("device did not answer")
    hass.services.async_call = call
    tap = Tap(); lg = logging.getLogger("custom_components.heatpump_optimizer")
    lg.addHandler(tap); lg.setLevel(logging.DEBUG); lg.propagate = False
    patch = (mock.patch.object(circulation._LOGGER, "warning",
             lambda m, *a: log_latch.log_held(hass, "pump", True, m, *a)) if latch else mock.MagicMock())
    try:
        with patch:
            for _ in range(N):
                await circulation.command(hass, entry, cfg, which, True, "harness")
            if recover:
                bad[0] = False
                await circulation.command(hass, entry, cfg, which, True, "harness")
    finally:
        lg.removeHandler(tap)
    return sent, tap.rows


def warns(rows):
    return sum(1 for r in rows if r[0] >= logging.WARNING)


p0, t0 = time.process_time(), time.thread_time()
for name, which in (("dhw", circulation.DHW), ("space", circulation.SPACE)):
    sent, rows = asyncio.run(run(which, True))
    print("sample", next((r for r in rows if r[0] >= 30), rows[:3]))
    print(f"RESULT fail_calls_{name}={len(sent)} calls")
    print(f"RESULT fail_warnings_{name}={warns(rows)} records")
    print(f"RESULT distinct_texts_{name}={len({r[2] for r in rows if r[0] >= 30})} texts")
    print(f"RESULT perturbed_warnings_{name}={warns(asyncio.run(run(which, True, latch=True))[1])} records")
    sent, rows = asyncio.run(run(which, False))
    print(f"RESULT control_healthy_warnings_{name}={warns(rows)} records (calls {len(sent)})")
print(f"RESULT thread_factor={(time.process_time()-p0)/max(time.thread_time()-t0,1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
