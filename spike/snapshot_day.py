"""Snapshot health over a day by plant state (#5412): is the day's input health still good? Drives the finder's rig.
States: clean, a defrost standing at a cycle, a boost, cooling, and the faults that must still spoil it (null): offline, fault, indoor unread."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M, asyncio
from datetime import timedelta
for s in ("none", "defrost", "boost", "cooling", "external_heat", "offline", "fault", "indoor_unread"):
    r = M.Rig()
    for _ in range(3): r.cycle(); r.interval(r.hold())
    if s == "boost":
        M.dt_mod.freeze(r.t); asyncio.run(M.B.set_channel(r.co, M.B.CHANNEL_SPACE, True, refresh=False, duration=timedelta(hours=2)))
    r.interval(r.hold(), [] if s in ("none", "boost") else [(s, 20, 30)]); r.cycle()
    print(f"DAY {s}: {r.co._inputs_unhealthy() or 'healthy'}")
