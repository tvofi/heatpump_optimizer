"""The one-time move of the away switch: what both stores hold after a start, from the old file or the old helpers, and with the record's save failing.

command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/design/timed-wish/move.py   (needs the finder's D17/s3/rig.py)
"""
import json
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa: F401,F403,E402

OLD = json.dumps({"active": True, "return_time": None, "migrated_helpers": True})


async def one(name, cfg=None, options=None, states=None, old=None, fail=False):
    storage._DISK.clear(); order = []
    if old: storage._DISK["heatpump_optimizer_e1_away"] = old
    real = storage.Store.async_save

    async def save(self, data):
        kind = self._key.rsplit("_", 1)[1]
        if kind in ("boost", "away"):
            order.append(kind + ("!" if fail and kind == "boost" else ""))
            if fail and kind == "boost": raise OSError("disk full")
        await real(self, data)
    storage.Store.async_save = save
    try:
        r = Rig(cfg, options=options, states=states); await r.start()
    finally:
        storage.Store.async_save = real
    on = r.ents["switch.away"].is_on; await r.restart()
    docs = {k.rsplit("_", 1)[1]: json.loads(v) for k, v in storage._DISK.items() if k.endswith(("_away", "_boost"))}
    print(f"RESULT {name}: saves {order}; on {on}, after a restart {r.ents['switch.away'].is_on}; {docs}", flush=True)


async def main():
    await one("first start")
    await one("switch on in the old file", old=OLD)
    await one("the same, the record's save fails", old=OLD, fail=True)
    await one("old helper on", options={"away_enabled": True, "away_presence_entity": "input_boolean.away"}, states={"input_boolean.away": "on"})

asyncio.run(main())
