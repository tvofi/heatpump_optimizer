"""No price covers now for 200 minutes, or every solve fails; no wish is pressed: what is the pump left with? Run on both trees."""
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa
from homeassistant.helpers.update_coordinator import UpdateFailed
from heatpump_optimizer import off_restore


async def main():
    fresh()
    r = Rig(drop=("heat_pump_power_entity",), price=lambda t: 1.0); await r.start()
    print("RESULT found", {k: v[0] for k, v in r.act.items()}, flush=True)
    await r.cycle(30, 2); r.writes()
    print("RESULT planned", {k: v[0] for k, v in r.act.items()}, flush=True)
    async def none():
        r.c._prices = []
        raise UpdateFailed("no price covers now")
    r.c._fetch_tibber_prices = none
    for i in range(7):
        await r.cycle(30)
        print("RESULT", 30 * (i + 1), "min without prices, plan too old", r.c._plan_is_stale(), {k: v[0] for k, v in r.act.items()}, sorted(off_restore.diagnostics(r.entry).get("armed", [])), flush=True)
asyncio.run(main())
