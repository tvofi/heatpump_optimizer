#!/usr/bin/env python3
"""D1 R12-pre k3 ex2: a failing disinfection-switch OFF write logs WARNING on every cycle.

Metric: number of WARNING-or-higher log records emitted under the
``heatpump_optimizer`` logger tree over N=96 consecutive idle cycles (one day
at the 15-minute interval) of ``DisinfectionSwitch.observe`` +
``DisinfectionSwitch.release`` -- the pair ``LegionellaGuard._drive_switch(False)``
runs on every idle cycle (legionella.py:418) -- for one owned switch that keeps
reading "on". Count key: log records the production module emits, not inputs.

Arms:
  raise      -- the homeassistant.turn_off call raises (device offline):
                seam disinfection.py:247 (broad except in _write)
  noreadback -- the call returns but the switch still reads "on":
                seam disinfection.py:255 (read-back branch of _write)
  null       -- the call lands and the switch reads "off": the record drains

Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex2/disinfection_warn_flood.py [--perturb]
Expected (baseline):  warnings_raise=96, warnings_noreadback=96, warnings_null=0 (exact)
Expected (--perturb): warnings_raise=1,  warnings_noreadback=1,  warnings_null=0
  --perturb routes ``disinfection._LOGGER.warning`` through the package's own
  transition latch ``log_latch.log_held(switch, <format>, True, ...)`` -- the
  shape of the one-line fix (WARNING on the transition, DEBUG while it holds).
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674
Machine: shared audit sandbox, Linux x86_64 (counts are contention-immune).
"""
import os
for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")

import asyncio
import logging
import resource
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

sys.path.insert(0, "custom_components")
os.environ.setdefault("TMPDIR", tempfile.mkdtemp(prefix="ex2_disinf_"))

from heatpump_optimizer import disinfection, log_latch  # noqa: E402

PERTURB = "--perturb" in sys.argv
N = 96
EID = "switch.pump_disinfection"


class Count(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.n = 0

    def emit(self, record):
        if record.levelno >= logging.WARNING:
            self.n += 1


class Reader:
    def __init__(self, states):
        self.states = states

    def read_bool(self, _key, *, max_age_minutes=None, entity_id=None, strict=None):
        text = self.states.get(entity_id)
        if text is None:
            return SimpleNamespace(ok=False, flag=None, problem="missing_entity")
        return SimpleNamespace(ok=True, flag=text == "on", problem=None)


class LatchedLogger:
    """--perturb: the module logger with WARNING routed through log_held."""

    def __init__(self, real, owner):
        self._real, self._owner = real, owner

    def warning(self, msg, *args, **kw):
        log_latch.log_held(self._owner, msg, True, msg, *args)

    def __getattr__(self, name):
        return getattr(self._real, name)


async def arm(kind):
    states = {EID: "on"}

    async def service(domain, svc, data, blocking=False):
        if kind == "raise":
            raise ConnectionError("device offline")
        if kind == "null" and svc == "turn_off":
            states[data["entity_id"]] = "off"
        # noreadback: returns, state unchanged

    sw = disinfection.DisinfectionSwitch({}, service, lambda e: states.get(e))
    sw.owned = [EID]
    real = disinfection._LOGGER
    if PERTURB:
        disinfection._LOGGER = LatchedLogger(real, sw)
    counter = Count()
    root = logging.getLogger("heatpump_optimizer")
    root.addHandler(counter)
    root.setLevel(logging.DEBUG)
    try:
        now = datetime(2026, 12, 1, tzinfo=timezone.utc)
        for i in range(N):
            sw.observe(Reader(states))
            await sw.release(now + timedelta(minutes=15 * i))
    finally:
        root.removeHandler(counter)
        disinfection._LOGGER = real
    return counter.n, list(sw.owned)


def main():
    c0, t0 = time.process_time(), time.thread_time()
    out = {k: asyncio.run(arm(k)) for k in ("raise", "noreadback", "null")}
    c1, t1 = time.process_time(), time.thread_time()
    print(f"# perturb={PERTURB} cycles={N}")
    for k, (n, owned) in out.items():
        print(f"RESULT warnings_{k}={n} records")
        print(f"RESULT owned_after_{k}={len(owned)} switches")
    tf = (c1 - c0) / max(t1 - t0, 1e-9)
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")


if __name__ == "__main__":
    main()
