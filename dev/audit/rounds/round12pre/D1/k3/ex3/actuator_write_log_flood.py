"""D1 k3 ex3: a persistently refused actuator write logs WARNING/ERROR on every attempt.

Metric: loud_records = log records at WARNING or above emitted by the
production write seams over N=6 consecutive attempts against a service that
raises the same error every time (the cycle/step-tick cadence of a broken
actuator entity). Key: records captured on the "custom_components.heatpump_optimizer"
logger tree with levelno >= WARNING, per seam. A seam that logs once (the
repository's `log_latch.log_held` contract: WARNING/ERROR when the condition
starts, DEBUG while it holds) emits 1 per seam.
Seams driven (instrumented symbols):
  heatpump_optimizer.heat_curve:publish_ecl110_topics  (direct /set arm and legacy arm)
  heatpump_optimizer.pump_mode:write_mode
  heatpump_optimizer.pump_arbiter:switch_supply
Command (from the repository root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/actuator_write_log_flood.py
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/actuator_write_log_flood.py --perturb
Expected at baseline: RESULT loud_records_heat_curve=12 (2 arms x 6),
loud_records_write_mode=6, loud_records_switch_supply=6, RESULT control_loud_records=0.
Under --perturb (each seam's module logger routed through log_latch.log_held,
keyed per seam: the edit each seam's except clause needs): 2, 1, 1 and control 0.
Null control: the same 6 attempts against a service that accepts: 0 records in
both readings.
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
from types import SimpleNamespace  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="ex3_flood_"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402

from heatpump_optimizer import heat_curve, pump_arbiter, pump_mode  # noqa: E402
from heatpump_optimizer.log_latch import log_held  # noqa: E402

PERTURB = "--perturb" in sys.argv
N = 6


class _Capture(logging.Handler):
    def __init__(self) -> None:
        super().__init__(level=logging.DEBUG)
        self.records: list[logging.LogRecord] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append(record)


class _LatchedLogger:
    """The perturbation: the seam's WARNING/ERROR routed through log_held."""

    def __init__(self, real: logging.Logger, owner: object, key: str) -> None:
        self._real, self._owner, self._key = real, owner, key

    def warning(self, msg, *args, **kw):
        log_held(self._owner, self._key + ":" + msg, True, msg, *args)

    error = warning

    def __getattr__(self, name):
        return getattr(self._real, name)


def make_hass(fail: bool) -> FakeHass:
    hass = FakeHass()

    async def svc(call):
        if fail:
            raise RuntimeError("entity refused the write")

    for domain, service in (("mqtt", "publish"), ("select", "select_option"),
                            ("switch", "turn_on"), ("switch", "turn_off")):
        hass.services.async_register(domain, service, svc)
    hass.states.set("select.pump_mode", FakeState("auto", attributes={"options": ["auto", "heat", "cool", "off"]}))
    hass.states.set("switch.pump", FakeState("off"))
    return hass


_SEAM_TEXT = {"heat_curve": "ECL110", "write_mode": "Writing ", "switch_supply": "toggling heat pump switch"}


def loud(cap: _Capture, seam: str) -> int:
    """WARNING+ records naming the seam's own message, whichever logger emitted them."""
    return sum(1 for r in cap.records if r.levelno >= logging.WARNING and _SEAM_TEXT[seam] in r.getMessage())


class _Owner:
    """A weak-referenceable latch owner, as log_held requires."""


async def drive(hass: FakeHass) -> None:
    entry = FakeEntry(data={}, entry_id="ex3_flood")
    key = next(k for k in ("heat", "auto") if pump_mode.option_for(hass.states.get("select.pump_mode"), k))
    for _ in range(N):
        await heat_curve.publish_ecl110_topics(hass, "ecl/set", "ecl/cmd", 0, False, -3, {"command": {}})
        await pump_mode.write_mode(hass, "select.pump_mode", key)
        await pump_arbiter.switch_supply(hass, entry, SimpleNamespace(), "switch.pump", True, "cycle")


def run(fail: bool) -> dict[str, int]:
    cap = _Capture()
    root = logging.getLogger()
    root.addHandler(cap)
    root.setLevel(logging.DEBUG)
    patches = []
    if PERTURB:
        owner = _Owner()
        for mod, k in ((heat_curve, "ecl110_publish"), (pump_mode, "write_mode"), (pump_arbiter, "switch_supply")):
            patches.append(mock.patch.object(mod, "_LOGGER", _LatchedLogger(mod._LOGGER, owner, k)))
    for p in patches:
        p.start()
    try:
        asyncio.run(drive(make_hass(fail)))
    finally:
        for p in patches:
            p.stop()
        root.removeHandler(cap)
    return {seam: loud(cap, seam) for seam in _SEAM_TEXT}


def main() -> None:
    c0, th0 = time.process_time(), time.thread_time()
    failing = run(fail=True)
    healthy = run(fail=False)
    print(f"  failing service: {failing}")
    print(f"  healthy service: {healthy}")
    print(f"RESULT loud_records_heat_curve={failing['heat_curve']} records")
    print(f"RESULT loud_records_write_mode={failing['write_mode']} records")
    print(f"RESULT loud_records_switch_supply={failing['switch_supply']} records")
    print(f"RESULT control_loud_records={sum(healthy.values())} records")
    print(f"RESULT attempts_per_seam={N}")
    print(f"RESULT perturbed={int(PERTURB)}")
    print(f"RESULT thread_factor={(time.process_time() - c0) / max(time.thread_time() - th0, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")


if __name__ == "__main__":
    main()
