"""As stop_serial.py, in a house that also has a heating circulation pump: the tree's own before_stop hook orders it on first (up to 5 s of the 10), and only then the pump's power is given back.
Valves opened "beside" start at once and stand in the radio's queue ahead of the pump's power. Variant: the valves' orders are sent when the pump's order has been sent."""
import asyncio, logging, os, sys
from types import SimpleNamespace
ROOT = os.getcwd(); sys.path[:0] = [ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "hastub"), os.path.dirname(os.path.abspath(__file__))]
from harness import FakeEntry, FakeHass, FakeState                                       # noqa: E402
from custom_components.heatpump_optimizer import off_restore as o                        # noqa: E402
from stop_serial import Loop                                                              # noqa: E402


async def once(shape, n, air, dead, asleep, hook):
    loop = asyncio.get_running_loop(); valves = [f"valve.r{i}" for i in range(n)]; at = {}; radio = asyncio.Lock(); sent = asyncio.Event()
    hass = FakeHass({v: FakeState("closed") for v in valves} | {"switch.hp": FakeState("off"), "switch.circ": FakeState("off")})
    async def turn(hass, entity, value):
        if entity=="switch.hp": loop.call_soon(sent.set)                                  # queued: the next order comes after it
        async with radio:
            if entity in valves[:asleep]:
                await asyncio.sleep(dead); return False
            await asyncio.sleep(air)
        at[entity] = loop.time(); return True
    for d in (o._CONSUMERS, o._STALE, o._COOLING_RESTORES, o._STOP_RESTORES, o._WRITERS, o._BEFORE_STOP, o._RELEASES, o._KEEPS): d.clear()
    async def circ(hass, entry, config): await turn(hass, "switch.circ", 1.)
    o.register_consumer("switch.hp", lambda _c: o.Restorer("switch.hp", turn, neutral=1.0), stop=True, **({"before_stop": circ} if hook else {}))
    entry = FakeEntry(data={}, entry_id=f"{shape}{n}{air}{dead}{asleep}{hook}"); entry.runtime_data = SimpleNamespace()
    assert await o.async_arm(hass, entry, {}, "switch.hp"); t0 = loop.time()
    async def opens():
        if shape=="after": await sent.wait()
        left = o.STOP_WAIT_S - (loop.time() - t0)
        if valves: await asyncio.wait([asyncio.ensure_future(turn(hass, v, 1.)) for v in valves], timeout=max(left, .01))
    try: await asyncio.wait_for(asyncio.gather(o.async_let_go(hass, entry, {}, "stop"), opens()), o.STOP_WAIT_S + .5)
    except TimeoutError: pass
    told = {k: v - t0 for k, v in at.items() if v - t0 <= o.STOP_WAIT_S + 1e-6}; hp = told.pop("switch.hp", None); told.pop("switch.circ", None)
    return len(told), "never" if hp is None else f"{hp:.1f} s"


if __name__=="__main__":
    logging.disable(logging.CRITICAL)
    print("one radio, one order at a time: valves told within the 10 s, and when the heat pump's power is back")
    print(f"{'valves':>6s}{'air s':>7s}{'asleep':>7s}{'held s':>7s}{'beside, no hook':>24s}{'beside, hook':>24s}{'after the pump, hook':>24s}")
    for n in (4, 6, 8, 12):
        for air in (.2, 1., 2.):
            for asleep, dead in ((0, 0.), (1, 5.), (1, 10.), (2, 5.)):
                line = f"{n:6d}{air:7.1f}{asleep:7d}{dead:7.0f}"
                for shape, hook in (("beside", False), ("beside", True), ("after", True)):
                    loop = Loop(); got, hp = loop.run_until_complete(once(shape, n, air, dead, asleep, hook))
                    for t in asyncio.all_tasks(loop): t.cancel()
                    loop.run_until_complete(asyncio.sleep(0)); loop.close(); line += f"{f'{got} of {n}':>12s}{hp:>12s}"
                print(line)
