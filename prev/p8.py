"""Stored ends nobody can read, per kind; a clock that reads long ago at boot; a block that ended while Home Assistant was down."""
import json, sys
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa
from heatpump_optimizer import boost
try:
    from heatpump_optimizer import wishes
except ImportError:
    wishes = None
NAME = "proto" if wishes else "base"
M, H = timedelta(minutes=1), timedelta(hours=1)


def key(suffix):
    return f"heatpump_optimizer_e1_{suffix}"


async def boot(label, docs, t0=T0, cycles=1):
    fresh()
    for k, v in docs.items():
        storage._DISK[key(k)] = json.dumps(v)
    r = Rig(t0=t0); await r.start(solve=False)
    h = boost.held_for(r.c)
    at_load = dict(tail=str(h.space_settle_until), frozen=boost.space_learning_frozen(r.c, r.now))
    for _ in range(cycles):
        await r.cycle(30)
    d = r.c.data; a = d.get("current_action") or {}
    print(f"RESULT {NAME} {label}: switch {r.ents['switch.away'].is_on} plan away {d.get('away_active')} until {d.get('away_override_return_time')} set {a.get('setpoint')} | boost {h.active('space', r.now)} block {h.block_active('space', r.now)} | at load {at_load} err={r.errors[:1]}", flush=True)
    return r


async def main():
    good = {"active": False, "return_time": None, "migrated_helpers": True}
    bad = "2026-13-45T99:00:00"
    past = (T0 - 2 * H).isoformat()
    far = (T0 + timedelta(days=12 * 366)).isoformat()
    for nm, end in (("unreadable", bad), ("twelve years ahead", far), ("a number", 12345), ("empty text", "")):
        if wishes:
            await boot(f"away end {nm}", {"away": good, "boost": {"away_house": {"until": end}}})
            await boot(f"boost end {nm}", {"away": good, "boost": {"space": {"until": end}}})
        else:
            await boot(f"away end {nm}", {"away": {"active": True, "return_time": end, "migrated_helpers": True}})
            await boot(f"boost end {nm}", {"away": good, "boost": {"space": {"until": end}}})
    # a two-hour space boost and a two-hour space block, each ended 30 min before this start
    ended = (T0 - 30 * M).isoformat(); began = (T0 - 150 * M).isoformat()
    await boot("space boost ended while down", {"away": good, "boost": {"space": {"until": ended, "since": began}}}, cycles=0)
    await boot("space block ended while down", {"away": good, "boost": {"block_space": {"until": ended}}}, cycles=0)
asyncio.run(main())
