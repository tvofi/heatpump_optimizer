"""The reviewer's stop: the unchanged off_restore.async_let_go, with valves AND the pump's power switch on ONE radio that sends one order at a time.
The designer's stop.py gave every order its own wire. Here each order takes the radio for `air` s; a valve that does not answer holds it for `dead` s
(tries and time-outs of its stick), and is then given up. The pump's switch is on the same radio, or on a wire of its own.
Run from the tree's root."""
import asyncio, os, sys
from types import SimpleNamespace
ROOT = os.getcwd(); sys.path[:0] = [ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "hastub")]
from harness import FakeEntry, FakeHass, FakeState                                       # noqa: E402
from custom_components.heatpump_optimizer import off_restore as o                        # noqa: E402


class Loop(asyncio.SelectorEventLoop):
    t = 0.

    def __init__(self):
        super().__init__(); real = self._selector.select
        def select(timeout=None):
            if timeout: self.t += timeout
            return real(0)
        self._selector.select = select

    def time(self): return self.t


async def once(shape, n, air, dead, asleep, shared, reason="stop"):
    """shape: 'beside' as the note says; 'pump first' the valves start when the pump's order has been answered (or after 2 s)."""
    loop = asyncio.get_running_loop(); valves = [f"valve.r{i}" for i in range(n)]; at = {}; radio = asyncio.Lock(); pump_done = asyncio.Event()
    hass = FakeHass({v: FakeState("closed") for v in valves} | {"switch.hp": FakeState("off")})
    async def turn(hass, entity, value):
        hp = entity=="switch.hp"
        if hp and not shared:
            await asyncio.sleep(air)
        else:
            async with radio:
                if entity in valves[:asleep]:
                    await asyncio.sleep(dead); return False
                await asyncio.sleep(air)
        at[entity] = loop.time()
        if hp: pump_done.set()
        return True
    for d in (o._CONSUMERS, o._STALE, o._COOLING_RESTORES, o._STOP_RESTORES, o._WRITERS, o._BEFORE_STOP, o._RELEASES, o._KEEPS): d.clear()
    o.register_consumer("switch.hp", lambda _c: o.Restorer("switch.hp", turn, neutral=1.0), stop=True)
    entry = FakeEntry(data={}, entry_id=f"{shape}{n}{air}{dead}{asleep}{shared}{reason}"); entry.runtime_data = SimpleNamespace()
    assert await o.async_arm(hass, entry, {}, "switch.hp")
    t0 = loop.time()
    async def opens():
        if shape=="pump first":
            try: await asyncio.wait_for(pump_done.wait(), 2.)
            except TimeoutError: pass
        await asyncio.wait([asyncio.ensure_future(turn(hass, v, 1.)) for v in valves], timeout=max(o.STOP_WAIT_S - (loop.time() - t0), 0.01))
    async def both():
        await asyncio.gather(o.async_let_go(hass, entry, {}, reason), opens())
    await both()
    told = {k: v - t0 for k, v in at.items() if v - t0 <= o.STOP_WAIT_S + 1e-6}
    hp = told.pop("switch.hp", None)
    return len(told), ("never" if hp is None else f"{hp:.1f} s"), loop.time() - t0


if __name__=="__main__":
    import logging; logging.disable(logging.CRITICAL)
    print("one radio, one order at a time; each: valves told to open within the 10 s, when the pump's power is back")
    print(f"{'valves':>6s}{'air s':>7s}{'asleep':>7s}{'held s':>7s}" + "".join(f"{s:>27s}" for s in ("beside, pump on the radio", "pump first, on the radio", "beside, pump on a wire")))
    for n in (4, 8, 16):
        for air in (.2, 1., 3.):
            for asleep, dead in ((0, 0.), (1, 5.), (2, 8.)):
                line = f"{n:6d}{air:7.1f}{asleep:7d}{dead:7.0f}"
                for shape, shared in (("beside", True), ("pump first", True), ("beside", False)):
                    loop = Loop(); got, hp, took = loop.run_until_complete(once(shape, n, air, dead, asleep, shared))
                    for t in asyncio.all_tasks(loop): t.cancel()
                    loop.run_until_complete(asyncio.sleep(0)); loop.close()
                    line += f"{f'{got} of {n}':>14s}{hp:>13s}"
                print(line)
