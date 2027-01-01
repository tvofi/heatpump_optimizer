"""A save during the startup read, for three savers of the tree it runs in: is the document on disk kept?"""
import asyncio
import pathlib
import sys
import types

sys.path.insert(0, str(pathlib.Path("tests").resolve()))
sys.path.insert(0, str(pathlib.Path("tests/hastub").resolve()))
sys.path.insert(0, str(pathlib.Path("custom_components").resolve()))
from homeassistant.helpers import storage as S  # noqa: E402
from heatpump_optimizer import arbiter_record, notifier, room_record  # noqa: E402
from heatpump_optimizer.store import QuarantiningStore  # noqa: E402

orig = S.Store.async_load


class Hass:
    data = {}
    config = types.SimpleNamespace(path=lambda *a: "/tmp/x", config_dir="/tmp/x")


async def race(key, seed, load, save):
    hass = Hass()
    st = QuarantiningStore(hass, 1, key)
    await S.Store.async_save(st, seed)
    gate = asyncio.Event()

    async def gated(self):
        await gate.wait()
        return await orig(self)

    S.Store.async_load = gated
    reader = asyncio.create_task(load(st))
    await asyncio.sleep(0)
    writer = asyncio.create_task(save(st))
    for _ in range(4):
        await asyncio.sleep(0)
    gate.set()
    await asyncio.wait_for(asyncio.gather(reader, writer), 5)
    S.Store.async_load = orig
    return await orig(st)


async def main():
    held = arbiter_record.ArbiterState()
    seed = {"written": {}, "dropped": {}, "night_before": {"silent": True}, "log": []}
    out = await race("heatpump_optimizer_t_arb", seed, lambda st: arbiter_record.load_record(held, lambda: st, None),
                     lambda st: arbiter_record.persist_record(held, st, st))
    print("RESULT arbiter", out, "held", held.night_before, held.dropped)
    n = types.SimpleNamespace(_sent={})

    async def load_n(st):
        raw = await st.async_load()
        n._sent = dict(raw["sent"])

    def save_n(st):
        n._store = st
        return next(getattr(c, "_async_save") for c in vars(notifier).values() if isinstance(c, type) and "_async_save" in vars(c))(n)

    out = await race("heatpump_optimizer_t_not", {"sent": {"k": "2027-01-01"}}, load_n, save_n)
    print("RESULT notifier_kept", out == {"sent": {"k": "2027-01-01"}})


asyncio.run(main())
