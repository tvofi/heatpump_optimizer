"""p15.py NAME. An Away of 30 minutes that ended two hours ago with Home Assistant up; then a start whose clock still reads 100 minutes ago, as a machine without a clock of its own starts."""
import json, sys
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa
NAME = sys.argv[1]
M = timedelta(minutes=1)


async def main():
    storage._DISK.clear()
    r = Rig(); await r.start(); r.now += 30 * M; r.touch(); await r.c.async_refresh(); await r.drain()
    end = r.now + 30 * M
    await r.call("set_away", {"active": True, "return_time": end.isoformat()}); await r.drain()
    for _ in range(5):
        r.now += 30 * M; r.touch(); await r.c.async_refresh(); await r.drain()
    for s in list(r.hass.live): pass
    print(f"RESULT {NAME} two hours past its end: switch {r.ents['switch.away'].is_on} plan away {r.c.data.get('away_active')}; files " + str({k.rsplit('_', 1)[1]: v for k, v in storage._DISK.items() if k.endswith(('_away', '_boost'))}), flush=True)
    r2 = Rig(t0=end - 10 * M); await r2.start()
    r2.now += 1 * M; r2.touch(); await r2.c.async_refresh(); await r2.drain()
    a = r2.c.data.get("current_action") or {}
    print(f"RESULT {NAME} a start with the clock behind the end: switch {r2.ents['switch.away'].is_on} plan away {r2.c.data.get('away_active')} set-point {a.get('setpoint')} err={r2.errors[:1]}", flush=True)
asyncio.run(main())
