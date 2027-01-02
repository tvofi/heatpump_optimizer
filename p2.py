"""Stored documents: what one release writes and what another reads. write OUT | read IN [OUT2]"""
import json, sys
mode, path = sys.argv[1], sys.argv[2]
out2 = sys.argv[3] if len(sys.argv) > 3 else None
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa
from heatpump_optimizer import boost
try:
    from heatpump_optimizer import wishes
except ImportError:
    wishes = None
H, M = timedelta(hours=1), timedelta(minutes=1)
AT = T0 + 30 * M


def seen(r):
    now = r.now
    h = boost.held_for(r.c)
    d = r.c.data or {}
    a = d.get("current_action") or {}
    row = {}
    for ch in ("space", "dhw"):
        row["boost_" + ch] = h.active(ch, now); row["block_" + ch] = h.block_active(ch, now)
        for b in (False, True):
            if wishes:
                w = h.wish(ch, block=b); e, l = (w.until, w.length) if w else (None, None)
            else:
                e = (h.blocked if b else h.until).get(ch); l = h.length_of(ch, block=b) if e else None
            if e: row[("block_" if b else "boost_") + ch] = f"{e.isoformat()[11:19]}/{l}"
    row.update(tail=str(h.space_settle_until)[11:19], boosted=str(h.space_boosted), since=str(h.space_since)[11:19], cool=h.cool_off, ext=h.ignore_extheat_block,
               sw=r.ents["switch.away"].is_on, ret=str(d.get("away_override_return_time"))[:19], act=d.get("away_active"), set=a.get("setpoint"), mode=a.get("mode"))
    return row


CASES = {
    "nothing": [],
    "boost space 2h": [("set_boost", {"channel": "space"})],
    "boost space 45m": [("set_boost", {"channel": "space", "duration": 45})],
    "boost both 3h": [("set_boost", {"channel": "space", "duration": 180}), ("set_boost", {"channel": "dhw", "duration": 180})],
    "block space 2h": [("set_boost", {"channel": "space", "block": True})],
    "block both 90m": [("set_boost", {"channel": "all", "block": True, "duration": 90})],
    "boost space block dhw": [("set_boost", {"channel": "space"}), ("set_boost", {"channel": "dhw", "block": True})],
    "away no end": [("set_away", {"active": True})],
    "away 30h": [("set_away", {"active": True, "return_time": "+30"})],
    "return only": [("set_away", {"return_time": "+9"})],
    "away 1h boost 2h": [("set_away", {"active": True, "return_time": "+1"}), ("set_boost", {"channel": "space"})],
    "away on then off": [("set_away", {"active": True, "return_time": "+30"}), ("set_away", {"active": False})],
}


async def write():
    disks = {}
    for name, calls in CASES.items():
        fresh(); r = Rig(); await r.start(); await r.cycle(30)
        for svc, data in calls:
            data = dict(data)
            if str(data.get("return_time", "")).startswith("+"):
                data["return_time"] = (r.now + int(data["return_time"]) * H).isoformat()
            await r.call(svc, data); await r.settle()
        await r.drain()
        disks[name] = {"disk": dict(storage._DISK), "seen": seen(r), "now": r.now.isoformat()}
    json.dump(disks, open(path, "w"), indent=0)
    print("wrote", len(disks), flush=True)


async def read():
    disks = json.load(open(path)); res = {}
    for name, d in disks.items():
        for down in (5, 59, 60, 61, 119, 120, 121, 60 * 31):
            fresh(); storage._DISK.update(d["disk"])
            r = Rig(t0=datetime.fromisoformat(d["now"]) + down * M)
            await r.start(solve=False)
            first = seen(r)
            await r.c.async_refresh(); await r.drain()
            res[f"{name} | down {down}"] = {"load": first, "cycle": seen(r), "err": r.errors, "disk": {k: v for k, v in storage._DISK.items() if k.endswith(("_boost", "_away"))}}
    json.dump(res, open(out2, "w"), indent=0)
    print("read", len(res), flush=True)

asyncio.run(write() if mode[0] in "w" else read())
