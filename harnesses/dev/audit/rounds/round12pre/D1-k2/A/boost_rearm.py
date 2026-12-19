"""D1 step 2 perturbation: a boost expiry written by a clock ahead, read back across several restarts.

Metric: rearmed = restarts (of R, at NOW + 3 h, 6 h, 12 h, 24 h) after whose setup and one refresh the
hot-water boost is active (``boost.held_for(coord).active("dhw", now)``), the stored boost having been
written by a clock DELTA (48 h) ahead: its ``until`` reads NOW + DELTA + 2 h. Control: the same seed
written by an honest clock (until = NOW + 2 h): 0 restarts re-armed. A boost the first boot held to its
own two hours must not come back at a later restart. Key: the live BoostState the restore installed.
Also: disk_until_after = the stored ``dhw/until`` after the last boot (written back or not).

Command (repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/boost_rearm.py
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: see RESULT lines.
Instrumented: boost:restore / BoostState.restore_boost / persist, store:QuarantiningStore.async_load.
"""
from __future__ import annotations

import os
import sys

for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import asyncio  # noqa: E402
import json  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from datetime import datetime, timedelta  # noqa: E402

import store_fuzz as f  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import boost  # noqa: E402
from harness import FakeEntry, ha_setup_entry, ha_stop  # noqa: E402

RESTARTS_H = (0, 3, 6, 12, 24)


async def _boot(at):
    dt_util.freeze(at)
    hass = f.LoopHass()
    for eid, state in f.STATES.items():
        hass.states.set(eid, state)
    entry = FakeEntry(data=f.CFG, options=f.OPTIONS)
    await ha_setup_entry(f.integ, hass, entry)
    await f._drain(hass)
    coord = entry.runtime_data
    await coord.async_refresh()
    await f._drain(hass)
    active = boost.held_for(coord).active("dhw", dt_util.now())
    ha_stop(hass)
    await f._drain(hass, 5.0)
    return active


def run(seed, delta):
    key = f.fb._disk_store_key("boost")
    texts = {k: json.dumps(v) for k, v in seed.items()}
    doc = json.loads(texts[key])
    until = datetime.fromisoformat(doc["dhw"]["until"])
    doc["dhw"]["until"] = (until + delta).isoformat()
    texts[key] = json.dumps(doc)
    f.S._DISK.clear()
    f.S._VERSIONS.clear()
    f.S._DISK.update(texts)
    out = []
    for h in RESTARTS_H:
        f.POOL["pool"] = ThreadPoolExecutor(2)
        try:
            out.append(asyncio.run(_boot(f.NOW + timedelta(hours=h))))
        finally:
            f.POOL["pool"].shutdown(wait=False)
    dt_util.freeze(f.NOW)
    after = json.loads(f.S._DISK.get(key, "{}")).get("dhw", {}).get("until")
    return out, after


def main():
    seed = f.seed_disk()
    f.SOLVE["real"] = True
    for name, delta in (("control", timedelta(0)), ("ahead", timedelta(hours=48))):
        active, after = run(seed, delta)
        print(f"RESULT {name}.active_first_boot={int(active[0])} bool")
        print(f"RESULT {name}.rearmed={sum(active[1:])} count  # per restart at +{RESTARTS_H[1:]} h: {active[1:]}")
        print(f"RESULT {name}.disk_until_after={after}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
