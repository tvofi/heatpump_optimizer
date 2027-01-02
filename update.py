"""An update from an older release with wishes and held values on its disk. write OUT on the old tree | read IN OUT2 on either; then compare the two reads."""
import json
import sys
what, path = sys.argv[1], sys.argv[2]
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa
from heatpump_optimizer import boost, off_restore
MODES = sys.argv[-1].split(",") if what[0] == "w" else ()
H, M = timedelta(hours=1), timedelta(minutes=1)
K = dict(drop=("heat_pump_power_entity",), price=lambda t: 1.0)
ASK = {"nothing": [], "boost": [("set_boost", {"channel": "space", "duration": 180})], "block": [("set_boost", {"channel": "all", "block": True, "duration": 180})],
       "away": [("set_away", {"active": True})], "away 5 h": [("set_away", {"active": True, "return_time": 5})]}


from homeassistant.helpers import issue_registry as _ir
NOTED = []
_mk = _ir.async_create_issue
def _note(*a, **k):
    NOTED.append(a[2] if len(a) > 2 else k.get("issue_id")); return _mk(*a, **k)
_ir.async_create_issue = _note


def seen(r):
    d = r.c.data or {}; a = d.get("current_action") or {}; h = boost.held_for(r.c)
    return dict(mode=d.get("mode"), act=a.get("mode"), set=a.get("setpoint"), kw=a.get("power"), away=d.get("away_active"), ret=str(d.get("away_override_return_time"))[:16],
                boost=h.active("space", r.now), block=[h.block_active(c, r.now) for c in ("space", "dhw")], tail=str(h.space_settle_until)[:16],
                pump={k: v[0] for k, v in r.act.items()}, holds=sorted(off_restore.diagnostics(r.entry).get("armed", [])), err=r.errors[:1], notices=sorted(map(str, NOTED)), plan=[float(x) for x in (r.c._optimization_result.power_schedule if r.c._optimization_result else [])], shows=r.ents["climate.climate"].native_target_temperature)


async def write():
    out = {}
    for mode in MODES:
        for name, calls in ASK.items():
            fresh(); r = Rig({"target_temperature": 24.0, "comfort_temp_day": 21.0, "comfort_temp_night": 19.5, "max_temperature": 25.0}, **K); await r.start(); await r.cycle(30, 2)
            for svc, data in calls:
                data = dict(data)
                if "return_time" in data: data["return_time"] = (r.now + data["return_time"] * H).isoformat()
                await r.call(svc, data); await r.settle()
            if mode not in "auto": await r.call("set_mode", {"mode": mode}); await r.settle()
            await r.cycle(30); await r.drain()
            out[f"{mode}, {name}"] = {"disk": dict(storage._DISK), "now": r.now.isoformat(), "pump": {k: list(v) for k, v in r.act.items()}, "seen": seen(r)}
    json.dump(out, open(path, "w")); print("RESULT written", len(out), flush=True)


async def read():
    out = {}
    for name, d in json.load(open(path)).items():
        for down in (5, 240):
            NOTED.clear(); fresh(); storage._DISK.update(d["disk"])
            r = Rig({"target_temperature": 24.0, "comfort_temp_day": 21.0, "comfort_temp_night": 19.5, "max_temperature": 25.0}, t0=datetime.fromisoformat(d["now"]) + down * M, **K)
            for k, v in d["pump"].items(): r.act[k] = type(r.act[k])(v)
            await r.start(); await r.cycle(30); await r.drain()
            first = seen(r); await r.cycle(30); w = len(r.writes()); await r.cycle(30)
            out[f"{name}, down {down} min"] = {"first": first, "third": seen(r)}
    json.dump(out, open(sys.argv[3], "w")); print("RESULT read", len(out), flush=True)


def compare():
    a, b = (json.load(open(p)) for p in sys.argv[2:4]); same = 0
    for k in a:
        for part in ("first", "third"):
            df = {f: (a[k][part][f], b[k][part][f]) for f in a[k][part] if a[k][part][f] != b[k][part][f]}
            same += not df
            if df: print("RESULT", k, part, df)
    print("RESULT the same", same, "of", 2 * len(a))


compare() if what[0] in "c" else asyncio.run(write() if what[0] in "w" else read())
