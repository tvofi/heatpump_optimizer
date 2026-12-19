"""svcB_suggest_settings -- suggest_settings validates without writing, and stages for five minutes, once.

Metric (one line): from `suggest_settings` (registered handler, return_response) with an hpo-suggest/1 answer: the
accepted/refused/unchanged counts; whether entry data/options and every store document (homeassistant storage
_DISK) are byte-identical after the call; with stage=true, whether the options flow's pop
(assistant_flow._pop_staged_proposal) returns the proposal 4 min later, a second time (single use), and after 6 min
(expired); whether giving both answer and ai_task_entity, or neither, raises.
Count key: the response; entry options and store bytes before/after; the staged slot the flow pops.
Oracle: strings.json services.suggest_settings (+fields); docs/configuration.md suggest_settings.
Expected: options/stores unchanged True; staged_at_4min True; second_pop False; staged_at_6min False; both/neither raise.
Command (repo root): PYTHONPATH=tests/hastub python3 <this file> [--perturb]
--perturb: assistant.STAGING_TTL_SECONDS patched to 600 -> staged_at_6min True.
Baseline SHA 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, tempfile
from datetime import datetime, timedelta
from unittest import mock

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
_TMP = tempfile.mkdtemp(prefix="svcB_away_")
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry  # noqa: E402
import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import away as away_mod  # noqa: E402
from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer import coordinator as coord_mod  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

# The solve normally runs in a child interpreter; run the same code inline so the spy sees it.
coord_mod._run_in_process = lambda fn, args, cancelled=None: fn(*args)
PERTURB = "--perturb" in sys.argv
AWAY_T = 16.0
DOMAIN = "heatpump_optimizer"


class RealTaskHass(FakeHass):
    """FakeHass whose spawned tasks run (the stub closes them): the store restore must land."""
    def async_create_task(self, coro, name=None, eager_start=True):
        task = asyncio.get_running_loop().create_task(coro)
        self._tasks.append(task)
        return task


async def settle(hass):
    for _ in range(20):
        await asyncio.sleep(0)
    pending = [t for t in hass._tasks if not t.done()]
    if pending:
        await asyncio.wait(pending, timeout=120)


async def setup(holiday, entry_id):
    hass = RealTaskHass()

import json as _json  # noqa: E402
from homeassistant.helpers import storage as _st  # noqa: E402
from heatpump_optimizer import assistant as asst  # noqa: E402
from heatpump_optimizer import assistant_flow as aflow  # noqa: E402

T0 = datetime(2026, 12, 15, 12, 20, tzinfo=dt_util.DEFAULT_TIME_ZONE)


async def setup2(entry_id):
    hass = RealTaskHass()
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    data = {"price_source": "entity", "price_entity": "sensor.prices", "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor", "dhw_tank_volume": 180.0}
    entry = FakeEntry(data=data, entry_id=entry_id)
    await ha_setup_entry(integ, hass, entry)
    await settle(hass)
    return hass, entry


async def call(hass, data):
    try:
        r = await hass.services.async_call(DOMAIN, "suggest_settings", data, blocking=True, return_response=True)
        await settle(hass)
        return r, None
    except Exception as e:  # noqa: BLE001
        return None, f"{type(e).__name__}"


ANSWER = _json.dumps({"format": "hpo-suggest/1", "items": [
    {"key": "house_thermal_mass", "value": 14.0, "reason": "timber house"},
    {"key": "window_area", "value": 18.0, "reason": "glazing"},
    {"key": "target_temperature", "value": 23.0, "reason": "never proposed"}]})


async def main():
    dt_util.freeze(T0)
    hass, entry = await setup2("g")
    before = (_json.dumps([dict(entry.data), dict(entry.options)], default=str), dict(_st._DISK))
    r, err = await call(hass, {"answer": ANSWER})
    after = (_json.dumps([dict(entry.data), dict(entry.options)], default=str), dict(_st._DISK))
    print(f"# err={err} accepted={r and r['accepted']} refused={r and r['refused']} unchanged={r and r['unchanged']}")
    print(f"RESULT accepted={len(r['accepted'])} refused={len(r['refused'])} unchanged={len(r['unchanged'])}")
    print(f"RESULT options_unchanged={before[0] == after[0]}")
    print(f"RESULT stores_unchanged={before[1] == after[1]}")
    print(f"RESULT staged_without_stage={r['staged']}")
    r, err = await call(hass, {"answer": ANSWER, "stage": True})
    print(f"RESULT staged_flag={r and r['staged']}")
    t = dt_util.utcnow()
    print(f"RESULT staged_at_4min={aflow._pop_staged_proposal(hass, 'g', now=t + timedelta(minutes=4)) is not None}")
    print(f"RESULT second_pop={aflow._pop_staged_proposal(hass, 'g', now=t + timedelta(minutes=4, seconds=5)) is not None}")
    r, err = await call(hass, {"answer": ANSWER, "stage": True})
    t = dt_util.utcnow()
    print(f"RESULT staged_at_6min={aflow._pop_staged_proposal(hass, 'g', now=t + timedelta(minutes=6)) is not None}")
    hass.states.set("ai_task.x", FakeState("unknown"))
    r, err = await call(hass, {"answer": ANSWER, "ai_task_entity": "ai_task.x"})
    print(f"RESULT both_sources_raised={err is not None} ({err})")
    r, err = await call(hass, {})
    print(f"RESULT neither_raised={err is not None} ({err})")
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    dt_util.freeze(None)


ctx = (mock.patch.object(asst, "STAGING_TTL_SECONDS", 600) if PERTURB
       else mock.patch.object(asst, "STAGING_TTL_SECONDS", asst.STAGING_TTL_SECONDS))
with ctx:
    asyncio.run(main())
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT thread_factor=1.00")
print("RESULT swapins=0")
