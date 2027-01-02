"""The away switch over its whole life: every mode, its end, a restart, the move from its own store, a step of the clock.

command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/design/timed-wish/away.py   (base and spike; needs the finder's D17/s3/rig.py)
"""
import json
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa: F401,F403,E402

H = timedelta(hours=1)


def view(r):
    d = r.c.data
    return f"switch={'on' if r.ents['switch.away'].is_on else 'off'} sensor={d['away_active']} until={str(d['away_override_return_time'])[11:16]} set={d['current_action'].get('setpoint'):.1f} kW={d['current_action'].get('power'):.1f}"


def docs():
    return {k.rsplit("_", 1)[1]: v for k, v in DISK().items() if k.endswith(("_away", "_boost"))}


def DISK():
    return {k: json.loads(v) for k, v in storage._DISK.items()}


async def main():
    for mode in ("auto", "economy", "comfort", "boost", "off"):
        storage._DISK.clear(); r = Rig(); await r.start(); await r.cycle(30)
        await r.call("set_mode", {"mode": mode}); await r.settle(); home = view(r)
        await r.call("set_away", {"active": True}); await r.settle(); await r.cycle(30)
        gone = view(r); await r.call("set_away", {"active": False}); await r.settle()
        print(f"RESULT {mode}: home {home} | away {gone} | back {view(r)} errors={len(r.errors)}", flush=True)
    storage._DISK.clear(); r = Rig(); await r.start(); await r.cycle(30)
    await r.call("set_away", {"active": True, "return_time": (r.now + 2 * H + timedelta(minutes=10)).isoformat()}); await r.settle()
    end = r.now + 2 * H + timedelta(minutes=10); over = 0
    for m in range(1, 181):
        r.now += timedelta(minutes=1); r.touch()
        for t in list(getattr(r.hass, "timers", [])):
            if getattr(t[1], "__name__", "") == "_due" and r.now >= end:
                r.hass.timers.remove(t); t[1](r.now); await r.drain()
        if m % 30 == 0:
            await r.c.async_refresh(); await r.drain()
        over += bool(r.now >= end and r.c.data["away_override_active"])
    print(f"RESULT away outlives its end by {over} min; {view(r)}")
    storage._DISK.clear(); r = Rig(); await r.start()
    key = [k for k in storage._DISK if k.endswith("_away")]; print("RESULT away document after a first start:", docs())
    end = (r.now + 30 * H).isoformat()
    storage._DISK[key[0]] = json.dumps({"active": True, "return_time": end, "migrated_helpers": True})
    await r.restart(); await r.cycle(30); print("RESULT an update while away:", view(r), docs())
    await r.restart(); await r.cycle(30); print("RESULT next restart:", view(r))
    r.now -= 3 * H; await r.cycle(0); print("RESULT clock back 3 h:", view(r))
    await r.call("set_away", {"active": False}); await r.settle(); await r.restart(); await r.cycle(30); print("RESULT switched off, restarted:", view(r))
    await r.call("set_away", {"return_time": (r.now + 9 * H).isoformat()}); await r.settle(); a = view(r)
    await r.restart(); await r.cycle(30); b = view(r); await r.call("set_away", {"active": True}); await r.settle(); print("RESULT time first, then the switch:", a, "| restarted", b, "| on", view(r))
    await r.call("set_away", {"active": True, "return_time": (r.now + 1 * H).isoformat()}); await r.settle(); await r.restart(minutes=90); await r.cycle(5)
    print("RESULT ended while down:", view(r), "errors", r.errors)

asyncio.run(main())
