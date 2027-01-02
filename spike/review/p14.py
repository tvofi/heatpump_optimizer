"""p14.py NAME 0|1 (0: pump in heating only, hot-water boost; 1: pump in hot water only, space boost). The pump's own mode serves one duty and the optimizer does not own it. A two-hour boost of the other duty: how long the pump's switch is on, and what it is told."""
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa
from heatpump_optimizer import boost, coordinator as cmod
NAME = sys.argv[1]
M = timedelta(minutes=1)


async def one(mode, press, indoor="22.5", tank="52"):
    fresh_disk()
    r = Rig({"pump_duty_mode": "off"}, drop=("dhw_setpoint_entity",) if False else ())
    r.act["select.mode"] = (mode, {"options": OPTS}); r.vals["sensor.indoor"] = (indoor, "°C"); r.vals["sensor.tank"] = (tank, "°C")
    await r.start()
    for _ in range(4):
        r.now += 30 * M; r.touch(); await r.c.async_refresh(); await r.drain()
    sig = r.c.data.get("heat_pump_signals") or {}
    before = r.act["switch.hp"][0]; n = len(r.hass.services.calls)
    if press: await r.call("set_boost", {"channel": press, "duration": 120}); await r.drain()
    on, seen, acts = 0, set(), set()
    for k in range(24):     # two hours, a look every 5 minutes, a cycle every 30
        r.now += 5 * M; r.touch()
        if not (k + 1) % 6: await r.c.async_refresh(); await r.drain()
        on += 5 * (r.act["switch.hp"][0] in ("on",))
        a = r.c.data.get("current_action") or {}
        acts.add((a.get("mode"), a.get("heat_pump_on"), a.get("setpoint"), a.get("power"), a.get("dhw_power"), a.get("space_reason"), a.get("dhw_reason")))
    w = [(y, z.get("entity_id"), z.get("value") or z.get("option")) for x, y, z in r.hass.services.calls[n:] if x in ("switch", "number", "select")]
    print(f"RESULT {NAME} pump mode {mode}, blocked (space, hot water) {sig.get('space_blocked'), sig.get('dhw_blocked')}, boost {press}: switch before {before}, on for {on} of the boost's 120 min; flow {r.act['number.flow'][0]} tank {r.act['number.dhw'][0]}; actions {sorted(acts, key=str)}; writes {w[:8]} err={r.errors[:1]}", flush=True)


def fresh_disk():
    storage._reset_store_disk() if hasattr(storage, "_reset_store_disk") else storage._DISK.clear()


async def main():
    for mode in (("Heating", "DHW (Hot Water)")[int(sys.argv[2])],):
        for press in ((None, "dhw") if not int(sys.argv[2]) else (None, "space")):
            try: await one(mode, press)
            except Exception:
                import traceback; traceback.print_exc()
asyncio.run(main())
