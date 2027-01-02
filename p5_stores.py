"""Every store of a house, one at a time: its read fails, its read hangs over an unload, two reloads in a row.
What stands on the disk afterwards is compared with what stood there before. No solve runs."""
import sys, time as _t
from operator import eq
from lv import *
from p4_house import CONF, cycle, T0
WHICH = sys.argv[1] if len(sys.argv) > 1 else "unread"
MODE = {}          # key part -> "raise" | seconds
real_load = storage.Store.async_load
PRE = "heatpump_optimizer_test_entry_"

async def load(self):
    how = next((v for k, v in MODE.items() if self._key.endswith(k)), None)
    if how is None:
        return await real_load(self)
    if how in ("raise",):
        await asyncio.sleep(0.002)
        raise OSError("input/output error")
    await asyncio.sleep(float(how))
    return await real_load(self)
storage.Store.async_load = load

def strip(d):
    """Without the stamps every save renews."""
    if isinstance(d, dict):
        return {k: strip(v) for k, v in d.items() if k not in ("last_tick", "saved_at", "at", "since_s")}
    return [strip(v) for v in d] if isinstance(d, list) else d

async def seed():
    storage._reset_store_disk(); feed()
    dt_util.freeze(T0)
    h, e = House(), Entry(data=dict(CONF))
    await H.ha_setup_entry(integration, h, e); await settle(h)
    for k in range(1, 7):
        await cycle(e.runtime_data, h, T0 + timedelta(minutes=30 * k))
    await H.ha_unload_entry(integration, h, e); await settle(h)
    return dict(DISK), h, e

async def main():
    logging.disable(logging.CRITICAL); inline_model_work()
    with no_refresh():
        good, h, e = await seed()
        keys = sorted(k.replace(PRE, "") for k in good)
        print("stores", keys)
        for part in keys:
            full = PRE + part
            DISK.clear(); DISK.update(good); MODE.clear()
            t = _t.monotonic()
            dt_util.freeze(T0 + timedelta(hours=3, minutes=1))
            note = ""
            if WHICH in ("unread", "hang"):
                MODE["_" + part] = "raise" if WHICH in ("unread",) else 7.0
                try:
                    async with asyncio.timeout(25):
                        await H.ha_setup_entry(integration, h, e)
                    if WHICH in ("unread",):
                        for k in range(7, 9):
                            await cycle(e.runtime_data, h, T0 + timedelta(minutes=30 * k))
                    await H.ha_unload_entry(integration, h, e)
                except Exception as err:
                    note = f" {type(err).__name__}: {err}"[:120]
                    try:
                        await H.ha_unload_entry(integration, h, e)
                    except Exception:
                        pass
                await asyncio.sleep(0.05)
                MODE.clear(); await settle(h, 12)
            else:
                for _ in range(2):
                    await H.ha_setup_entry(integration, h, e)
                    await H.ha_unload_entry(integration, h, e)
                await settle(h)
            same = eq(strip(json.loads(DISK[full])), strip(json.loads(good[full]))) if full in DISK else None
            others = [k.replace(PRE, "") for k in good if k not in (full,) and (k not in DISK or not eq(strip(json.loads(DISK[k])), strip(json.loads(good[k]))))]
            print(f"cell {WHICH} {part}: unchanged={same} others_changed={others}{note} {_t.monotonic()-t:.1f}s", flush=True)
            if WHICH in ("twice",):
                break
if __name__ in ("__main__",):
    asyncio.run(main())
