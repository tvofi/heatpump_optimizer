"""D16 M5 (hold and release): a cycle that fails in its reads never hands back a stale plan's writes.

Metric: hand-back writes = service calls that write the smart_write valve entity
(number.valve) back to its pre-write baseline 21, counted over K=4 refresh cycles
(``HeatPumpOptimizerCoordinator._async_update_data``) while the plan is stale (last
solve 10 h ago, limit max(3*interval, 90 min)) and each cycle fails before
``_actuate_plan``. Count key: the value the production restore delivers to
``hass.services.async_call`` (entity_id == number.valve and value == baseline 21).
Instrumented symbols: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_update_data,
  ...:_apply_action (reference), heatpump_optimizer.off_restore:async_cycle (its only cycle caller).
Triggers (both production paths that fail the cycle in ``_async_read_inputs``):
  price  -- the price entity is unavailable and no published price covers now:
            ``_tibber_fetch_failed`` raises UpdateFailed (no harness patch).
  update -- an unexpected exception in the reads (the sensor read raises RuntimeError,
            injected) -> ``_fail_update_held`` (coordinator.py:11074, the _UPDATE_FAILED hold).
Command (from the worktree root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/k3/m5a/failed_cycle_no_handback.py
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (exact counts, tolerance 0):
  RESULT reference_apply_action_handbacks=1   (a stale plan is owed one hand-back)
  RESULT price_failed_cycle_handbacks=0       (the finding)
  RESULT update_failed_cycle_handbacks=0      (the finding)
  RESULT perturbed_price_failed_cycle_handbacks=1
  RESULT perturbed_update_failed_cycle_handbacks=1
  RESULT null_fresh_price_failed_cycle_handbacks=0 / null_fresh_perturbed_...=0
Perturbation (in memory, mock.patch.object): ``_async_read_inputs`` wrapped so that, when it
  raises, ``off_restore.async_cycle`` runs with the same arguments ``_apply_action`` passes,
  then re-raises -- the stale half of ``_apply_action`` reached on the failure path. Count 0 -> 1.
Null control: the same failing cycles on a FRESH plan (last solve 5 min ago): no hand-back is
  owed, and both arms read 0.
Machine: shared sandbox (counts only; contention-immune).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import logging
import sys
import tempfile
import time
from datetime import timedelta
from unittest import mock

_TMP = tempfile.mkdtemp(prefix="d16m5a_")
os.environ.setdefault("HPO_PLANDATA", os.path.join(_TMP, "plandata"))
sys.path.insert(0, "tests")
logging.disable(logging.CRITICAL)

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
import heatpump_optimizer.coordinator as cm  # noqa: E402
from heatpump_optimizer import off_restore  # noqa: E402
from heatpump_optimizer.const import MODE_OFF  # noqa: E402

C = cm.HeatPumpOptimizerCoordinator
K = 4
_IDS = iter(range(10_000))


def build():
    states = {
        "sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("-5.0", unit="°C"),
        "number.valve": FakeState("21"), "sensor.price": FakeState("unavailable"),
    }
    cfg = {
        "price_source": "entity", "price_entity": "sensor.price", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "max_temperature": 23.5,
        "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve",
    }
    c = C(FakeHass(states), FakeEntry(data=cfg, entry_id=f"d16m5a_{next(_IDS)}"))
    asyncio.run(c._command_valve_target())  # the plan's write: arms the restore (baseline 21), writes 23
    first = list(c.hass.services.calls)
    assert first == [("number", "set_value", {"entity_id": "number.valve", "value": 23})], first
    c.hass.states.set("number.valve", FakeState("23"))  # the device took it
    c.hass.services.calls.clear()
    c._current_action = {"heat_pump_on": True}
    return c


def handbacks(c):
    return sum(1 for d, s, data in c.hass.services.calls
               if (data or {}).get("entity_id") == "number.valve" and (data or {}).get("value") in (21, 21.0))


def age(c, stale):
    c._last_optimization = dt_util.now() - (timedelta(hours=10) if stale else timedelta(minutes=5))


async def _cycles(c, trigger):
    raised = []
    for _ in range(K):
        try:
            if trigger == "update":
                with mock.patch.object(C, "_update_current_state", side_effect=RuntimeError("injected read fault")):
                    await c._async_update_data()
            else:
                await c._async_update_data()
            raised.append(None)
        except Exception as err:  # noqa: BLE001
            raised.append(f"{type(err).__name__}: {str(err)[:48]}")
    return raised


_orig_reads = C._async_read_inputs


async def _reads_with_handback(self):
    try:
        await _orig_reads(self)
    except BaseException:
        stale = cm._plan_let_go(self)
        await off_restore.async_cycle(self.hass, self.entry, cm._ctx_of(self)._config,
                                      self._mode == MODE_OFF, stale and not cm.fault_hold.held(self.entry))
        raise


def failed_cycles(trigger, stale=True, perturb=False):
    c = build()
    age(c, stale)
    assert c._plan_is_stale() is stale
    if perturb:
        with mock.patch.object(C, "_async_read_inputs", _reads_with_handback):
            raised = asyncio.run(_cycles(c, trigger))
    else:
        raised = asyncio.run(_cycles(c, trigger))
    return handbacks(c), raised, c.hass.states.get("number.valve").state


def reference():
    c = build()
    age(c, True)
    asyncio.run(c._apply_action())
    return handbacks(c)


t0, p0 = time.thread_time(), time.process_time()
ref = reference()
print(f"RESULT reference_apply_action_handbacks={ref} writes")
for trig in ("price", "update"):
    n, raised, _ = failed_cycles(trig)
    print(f"# {trig}: cycle outcomes {raised}")
    print(f"RESULT {trig}_failed_cycle_handbacks={n} writes")
for trig in ("price", "update"):
    n, raised, _ = failed_cycles(trig, perturb=True)
    print(f"RESULT perturbed_{trig}_failed_cycle_handbacks={n} writes")
n, raised, _ = failed_cycles("price", stale=False)
print(f"RESULT null_fresh_price_failed_cycle_handbacks={n} writes")
n, raised, _ = failed_cycles("price", stale=False, perturb=True)
print(f"RESULT null_fresh_perturbed_price_failed_cycle_handbacks={n} writes")
tc, pc = time.thread_time() - t0, time.process_time() - p0
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    with open("/proc/vmstat") as fh:
        print(f"RESULT swapins={next((l.split()[1] for l in fh if l.startswith('pswpin')), 'na')}")
except OSError:
    print("RESULT swapins=na")
