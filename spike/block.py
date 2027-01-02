"""A person's hot-water block lets go for the wish as for a window: tank at its floor, outside every week window."""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as R
from cycle import SEP
from heatpump_optimizer import hot_water_by as H, boost


async def main():
    for ask in (False, True):
        R.fresh(); r = R.Rig(SEP); r.vals["sensor.tank"] = ("39", "°C"); r.entry.entry_id = f"b{ask}"
        await r.start()
        await r.call("set_boost", {"channel": "dhw", "block": True, "active": True}); await r.settle()
        if ask:
            await H.ask(r.c, r.now, 45.0); await r.settle()
        print("wish" if ask else "none", "| the block lets go because of", boost.block_release_reason(r.c, "dhw", r.now), r.errors)


if __name__ == "__main__":
    asyncio.run(main())
