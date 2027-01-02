"""One start on a given disk, a few calls, the disk written back. p7.py IN OUT MINUTES CALLS(json) LABEL"""
import json, sys
inp, outp, mins, calls, label = sys.argv[1:6]
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa
from heatpump_optimizer import boost
M, H = timedelta(minutes=1), timedelta(hours=1)


async def main():
    d = json.load(open(inp)) if inp not in "-" else {"disk": {}, "now": T0.isoformat()}
    fresh(); storage._DISK.update(d["disk"])
    r = Rig(t0=datetime.fromisoformat(d["now"]) + int(mins) * M); await r.start(); await r.cycle(30)
    for svc, data in json.loads(calls):
        if str(data.get("return_time", "")).startswith("+"):
            data["return_time"] = (r.now + int(data["return_time"]) * H).isoformat()
        await r.call(svc, data); await r.settle()
    await r.cycle(30); await r.drain()
    a = r.c.data.get("current_action") or {}
    h = boost.held_for(r.c)
    docs = {k.rsplit("_", 1)[1]: json.loads(v) for k, v in storage._DISK.items() if k.endswith(("_away", "_boost"))}
    print(f"RESULT {label}: away switch {r.ents['switch.away'].is_on} plan away {r.c.data.get('away_active')} set-point {a.get('setpoint')} min {r.c.data.get('min_temperature')} space boost {h.active('space', r.now)} block {h.block_active('space', r.now)} docs {docs} err={r.errors[:2]}", flush=True)
    json.dump({"disk": dict(storage._DISK), "now": r.now.isoformat()}, open(outp, "w"))
asyncio.run(main())
