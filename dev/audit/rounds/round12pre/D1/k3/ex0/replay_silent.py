"""D1 k3 ex0 -- fabric-learning replays swallow any model exception at DEBUG, every cycle.

Metric: visible = log records at WARNING or above emitted by heatpump_optimizer.coordinator over
  N=6 consecutive calls of the real coordinator._replay_interval and coordinator._hybrid_replayed
  (3 each) while ThermalModel.simulate_step raises a deterministic TypeError (a programming error,
  not a worker fault); skipped = how many of those calls returned None (the learner skips its
  interval). Key: records the production except arms emit at a level a default HA log shows.
Command: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/ex0/replay_silent.py [--perturb]
Expected: baseline visible=0, skipped=6, debug_records=12 (6 replay lines + 6 harness-bypass "worker unusable"
  lines); --perturb (the two except arms log via
  _LOGGER.warning instead of _LOGGER.debug -- one word per line) visible=6. Null control: an
  unpatched simulate_step -> skipped=0, visible=0 in both arms.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
Instrumented symbol: heatpump_optimizer.coordinator:_replay_interval, :_hybrid_replayed
  (the process worker is bypassed to the executor fallback via _run_in_process raising
  ProcessWorkerUnavailable, so the injected fault runs in this interpreter through the real
  _await_off_loop).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import importlib.util
import logging
import sys
import time

sys.path.insert(0, "tests")
PERTURB = "--perturb" in sys.argv
_t0p, _t0t = time.process_time(), time.thread_time()


def load_patched(modname, edits):
    spec = importlib.util.find_spec(modname)
    with open(spec.origin, encoding="utf-8") as fh:
        src = fh.read()
    for old, new in edits:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[modname] = mod
    exec(compile(src, spec.origin, "exec"), mod.__dict__)
    return mod


import heatpump_optimizer  # noqa: E402,F401
if PERTURB:
    co = load_patched("heatpump_optimizer.coordinator", [
        ('        _LOGGER.debug("Hybrid source learning simulation failed: %s", err)',
         '        _LOGGER.warning("Hybrid source learning simulation failed: %s", err)'),
        ('        _LOGGER.debug("%s learning simulation failed: %s", label, err)',
         '        _LOGGER.warning("%s learning simulation failed: %s", label, err)'),
    ])
else:
    import heatpump_optimizer.coordinator as co
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402


class Counter(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.debug = self.visible = 0

    def emit(self, record):
        if record.levelno >= logging.WARNING:
            self.visible += 1
        else:
            self.debug += 1


counter = Counter()
lg = logging.getLogger(co._LOGGER.name)
lg.addHandler(counter)
lg.setLevel(logging.DEBUG)
lg.propagate = False


def _no_worker(*a, **k):
    raise co.ProcessWorkerUnavailable("bypassed by harness")


co._run_in_process = _no_worker

hass = FakeHass({"sensor.indoor": FakeState("21.4"), "sensor.outdoor": FakeState("-3.0")})
coord = co.HeatPumpOptimizerCoordinator(hass, FakeEntry(data={
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}))
asyncio.run(coord._update_current_state())
state = coord._ctx._current_state
now = dt_util.now()
interval = co.FabricInterval(state, now, now, 0.25, 2.0)


async def cycle():
    skipped = 0
    for _ in range(3):
        if await co._replay_interval(coord, state, 2.0, now, 0.25, "House scale", None) is None:
            skipped += 1
        if await co._hybrid_replayed(coord, interval, object(), None) is None:
            skipped += 1
    return skipped


real_step = ThermalModel.simulate_step


def broken(self, *a, **k):
    raise TypeError("injected programming error in simulate_step")


# Null control first: the healthy model, both seams.
counter.debug = counter.visible = 0
null_skipped_replay = sum(
    asyncio.run(co._replay_interval(coord, state, 2.0, now, 0.25, "House scale", None)) is None
    for _ in range(3))
null_skipped_hybrid = sum(
    asyncio.run(co._hybrid_replayed(coord, interval, object(), None)) is None for _ in range(3))
null_visible = counter.visible

ThermalModel.simulate_step = broken
counter.debug = counter.visible = 0
skipped = asyncio.run(cycle())
visible, debug = counter.visible, counter.debug
ThermalModel.simulate_step = real_step

print(f"RESULT perturbed={int(PERTURB)}")
print(f"RESULT visible={visible} count")
print(f"RESULT debug_records={debug} count")
print(f"RESULT skipped={skipped} count")
print(f"RESULT null_control_skipped={null_skipped_replay + null_skipped_hybrid} count")
print(f"RESULT null_control_visible={null_visible} count")
_pc, _tc = time.process_time() - _t0p, time.thread_time() - _t0t
print(f"RESULT thread_factor={(_pc / _tc) if _tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    with open("/proc/vmstat", encoding="ascii") as fh:
        print("RESULT swapins=" + next(l.split()[1] for l in fh if l.startswith("pswpin")))
except (OSError, StopIteration):
    print("RESULT swapins=unknown")
