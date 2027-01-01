"""A planned stop, by the unchanged off_restore.async_let_go on a clock that jumps: how many shut valves are told to open, and
does the pump's power switch wait for them? Not production code. Run from the tree's root: python3 .../spike/stop.py"""
import asyncio, os, sys
from types import SimpleNamespace
ROOT = os.getcwd(); sys.path[:0] = [ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "hastub")]
from harness import FakeEntry, FakeHass, FakeState                                       # noqa: E402
from custom_components.heatpump_optimizer import off_restore as o                        # noqa: E402


class Loop(asyncio.SelectorEventLoop):
    """Sleeps take no time: the clock jumps to the next timer."""
    t = 0.

    def __init__(self):
        super().__init__(); real = self._selector.select
        def select(timeout=None):
            if timeout: self.t += timeout
            return real(0)
        self._selector.select = select

    def time(self): return self.t


async def once(shape, n, answer, asleep):
    """shape: 'table' every valve its own stop row, before the pump's; 'table, pump first'; 'beside' all at once, beside the table.
    answer: seconds a call takes; asleep: how many valves never answer."""
    loop = asyncio.get_running_loop(); valves = [f"valve.r{i}" for i in range(n)]; at = {}
    hass = FakeHass({v: FakeState("closed") for v in valves} | {"switch.hp": FakeState("off")})
    async def turn(hass, entity, value):
        if entity in valves[:asleep]: await asyncio.sleep(1e6)
        await asyncio.sleep(answer if entity in valves else .2); at[entity] = loop.time()
        return True
    for d in (o._CONSUMERS, o._STALE, o._COOLING_RESTORES, o._STOP_RESTORES, o._WRITERS, o._BEFORE_STOP, o._RELEASES, o._KEEPS): d.clear()
    row = lambda e, **k: o.register_consumer(e, lambda _c: o.Restorer(e, turn, neutral=1.0, **k), stop=True)
    rows = [] if shape == "beside" else valves
    if shape == "table, pump first": row("switch.hp")
    for v in rows: row(v)
    if shape != "table, pump first": row("switch.hp")
    entry = FakeEntry(data={}, entry_id=f"{shape}{n}{answer}{asleep}"); entry.runtime_data = SimpleNamespace()
    for e in rows + ["switch.hp"]: assert await o.async_arm(hass, entry, {}, e)
    t0 = loop.time(); job = [o.async_let_go(hass, entry, {}, "stop")]
    if shape == "beside":
        async def opens():
            await asyncio.wait([asyncio.ensure_future(turn(hass, v, 1.)) for v in valves], timeout=o.STOP_WAIT_S)
        job.append(opens())
    await asyncio.gather(*job)
    hp = at.pop("switch.hp", None)
    return len(at), ("never" if hp is None else f"{hp - t0:.1f} s"), loop.time() - t0


if __name__ == "__main__":
    import logging; logging.disable(logging.CRITICAL)
    print(f"{'valves':>6s}{'answer s':>9s}{'asleep':>7s}" + "".join(f"{s:>34s}" for s in ("table", "table, pump first", "beside")) + "\n(each: valves told to open, when the pump's power is back, the stop's wait)")
    for n in (4, 8, 16):
        for answer in (.1, 1., 3.):
            for asleep in (0, 1):
                line = f"{n:6d}{answer:9.1f}{asleep:7d}"
                for shape in ("table", "table, pump first", "beside"):
                    loop = Loop(); got, hp, took = loop.run_until_complete(once(shape, n, answer, asleep))
                    for t in asyncio.all_tasks(loop): t.cancel()
                    loop.run_until_complete(asyncio.sleep(0)); loop.close()
                    line += f"{f'{got} of {n}':>14s}{hp:>12s}{took:8.1f}"
                print(line)
