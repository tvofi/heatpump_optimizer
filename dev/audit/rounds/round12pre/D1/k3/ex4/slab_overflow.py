"""D1 k3 ex4: a stored slab instant at the datetime floor wedges every cycle.

Metric: failed_cycles = number of 3 consecutive coordinator refreshes (after a
real setup through the integration) whose ``last_update_success`` is False,
with the slab-state store holding ``{"slab_c": 25.0, "at": <ARM>}`` and no
floor-return sensor (so ``slab_keep.SlabKeep.async_first_seed`` ->
``slab_seed.kept`` runs every cycle until a cycle completes).
Count key: the coordinator's own ``last_update_success`` after each refresh.
Instrumented symbols: heatpump_optimizer.slab_seed:kept (its narrow
``except (KeyError, TypeError, ValueError)`` and the unguarded
``drift.utc_elapsed_seconds`` after it).
Command: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/ex4/slab_overflow.py [--perturb]
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox):
  arm floor  ("0001-01-01T00:00:00+05:00"): failed_cycles=3 (setup raises ConfigEntryNotReady/OverflowError, counted as all 3)
  null arm   ("2026-12-10T11:58:00+00:00"): failed_cycles=0
  second seam, services.handle_apply_manual_plan (narrow ``except ManualPlanError``
  around manual_plan.build_override): manual_plan_raised_edge=2 (OverflowError escapes
  the handler for expires_at 9999-12-31T23:59:59-14:00 and 0001-01-01T00:00:00+05:00),
  manual_plan_raised_null=0 (expires_at now + 20 h)
  --perturb (kept wrapped to return None on OverflowError; build_override's
  OverflowError raised as ManualPlanError): failed_cycles_floor_arm=0, manual_plan_raised_edge=0
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import time
import asyncio
import logging
import tempfile
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "tests")
TMP = tempfile.mkdtemp(prefix="ex4_slab_")
logging.basicConfig(level=logging.CRITICAL)

from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry  # noqa: E402
from homeassistant.helpers import storage as st  # noqa: E402
from homeassistant.util import dt as dtu  # noqa: E402
import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import const, slab_seed, slab_keep  # noqa: E402
from heatpump_optimizer.store import QuarantiningStore  # noqa: E402

PERTURB = "--perturb" in sys.argv
T0 = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)

if PERTURB:
    _orig = slab_seed.kept

    def _guarded(*a, **k):
        try:
            return _orig(*a, **k)
        except OverflowError:
            return None
    slab_keep.kept = _guarded

    from heatpump_optimizer import services as _svc
    from heatpump_optimizer.manual_plan import ManualPlanError
    _orig_bo = _svc.build_override

    def _bo(**kw):
        try:
            return _orig_bo(**kw)
        except OverflowError:
            raise ManualPlanError("expiry out of range", reason="invalid_expires_at") from None
    _svc.build_override = _bo


class RunHass(FakeHass):
    def async_create_task(self, coro, name=None, eager_start=True):
        return asyncio.get_running_loop().create_task(coro)


async def arm(at):
    st._reset_store_disk()
    dtu.freeze(T0)
    hass = RunHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-2.0"))
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (T0 + timedelta(hours=h)).isoformat(), "value": 0.5 + 0.1 * (h % 4)} for h in range(48)]}))
    eid = "ex4"
    await QuarantiningStore(hass, 1, f"{const.DOMAIN}_{eid}_slab_state").async_save({"slab_c": 25.0, "at": at})
    entry = FakeEntry(data={"price_source": "entity", "price_entity": "sensor.prices",
                            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
                            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}, entry_id=eid)
    failed = 0
    try:
        ok = await ha_setup_entry(integ, hass, entry)
    except Exception as exc:  # ConfigEntryNotReady: Home Assistant retries setup
        ok = False
        cause = exc.__cause__ or exc.__context__
        return 3, f"setup raised {type(exc).__name__} (cause {type(cause).__name__}: {cause})"
    coord = getattr(entry, "runtime_data", None)
    if coord is None:
        return 3, "no coordinator"
    failed += 0 if coord.last_update_success else 1
    for i in range(2):
        dtu.freeze(T0 + timedelta(minutes=15 * (i + 1)))
        await coord.async_refresh()
        failed += 0 if coord.last_update_success else 1
    err = repr(getattr(coord, "last_exception", None))[:120]
    try:
        await ha_unload_entry(integ, hass, entry)
    except Exception:
        pass
    return failed, err


def run(at):
    try:
        return asyncio.run(arm(at))
    finally:
        dtu.freeze(None)


async def manual(expires):
    """The apply_manual_plan handler, called as the service registry calls it."""
    from types import SimpleNamespace
    from homeassistant.exceptions import HomeAssistantError
    from heatpump_optimizer import services as svc
    hass = RunHass()
    call = SimpleNamespace(data=svc.SERVICE_SCHEMA_APPLY_MANUAL_PLAN({"expires_at": expires}), hass=hass)
    try:
        await svc.handle_apply_manual_plan(hass, call)
        return "ok"
    except HomeAssistantError as exc:  # a refusal in the service's own shape
        return "refused:" + type(exc).__name__
    except Exception as exc:
        return "raised:" + type(exc).__name__


def run_manual(expires):
    dtu.freeze(T0)
    try:
        return asyncio.run(manual(expires))
    finally:
        dtu.freeze(None)


t = time.process_time()
tt = time.thread_time()
f_floor, e_floor = run("0001-01-01T00:00:00+05:00")
f_null, e_null = run((T0 - timedelta(minutes=2)).isoformat())
print(f"# perturb={PERTURB} floor last_exception={e_floor} null last_exception={e_null}")
print(f"RESULT failed_cycles_floor_arm={f_floor} cycles")
print(f"RESULT failed_cycles_null_arm={f_null} cycles")
edge = [run_manual(x) for x in ("9999-12-31T23:59:59-14:00", "0001-01-01T00:00:00+05:00")]
null_m = run_manual((T0 + timedelta(hours=20)).isoformat())
print(f"# manual-plan expiry arms: edge={edge} null={null_m}")
print(f"RESULT manual_plan_raised_edge={sum(r.startswith('raised') for r in edge)} calls")
print(f"RESULT manual_plan_raised_null={int(null_m.startswith('raised'))} calls")
pc, tc = time.process_time() - t, time.thread_time() - tt
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
sw = 0
try:
    for line in open("/proc/vmstat"):
        if line.startswith("pswpin"):
            sw = int(line.split()[1])
except OSError:
    pass
print(f"RESULT swapins={sw}")
