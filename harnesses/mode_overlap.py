"""Two mode choices overlap: Off waits on a slow switch restore, then the user picks Auto.
Metric last_choice_lost: 1 when the mode in force is not the last one chosen. Key: coord._mode and the store.
--service: both choices come through the set_mode action, as an automation or a dashboard button sends them.
--null: the switch answers at once. --reverse: nothing is armed (Off writes nothing)."""
from common import *

async def main():
    cfg = base_cfg(**{C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"})
    hass, coord, _ = so.make_hass_and_coord(cfg)
    put(hass, "switch.hp", "on")
    slow = 0.0 if "--null" in sys.argv else 0.05
    calls = []
    real = hass.services.async_call
    async def call(domain, service, data=None, *a, **k):
        if domain == "switch":
            calls.append(service)
            if slow: await asyncio.sleep(slow)
            put(hass, "switch.hp", "on" if service == "turn_on" else "off")
            return None
        return await real(domain, service, data, *a, **k)
    hass.services.async_call = call
    if "--reverse" not in sys.argv:
        ok = await off_restore.async_arm(hass, coord.entry, {**cfg}, "pump_arbiter_supply")
        put(hass, "switch.hp", "off")
        print("armed", ok)
    print("start", coord._mode)
    choose = lambda mode: coord.async_set_mode(mode, refresh=False)
    if "--service" in sys.argv:
        from heatpump_optimizer import services as sv
        async def no_refresh(): pass
        coord.async_request_refresh = no_refresh
        sv._loaded_coordinators = lambda _hass: [("e", coord)]
        from types import SimpleNamespace as NS
        choose = lambda mode: sv.handle_set_mode(hass, NS(data={"mode": mode}))
    off = asyncio.ensure_future(choose(C.MODE_OFF))
    await asyncio.sleep(0.01)
    auto = asyncio.ensure_future(choose(C.MODE_AUTO))
    await asyncio.gather(off, auto)
    print("switch calls", calls, "chosen last", C.MODE_AUTO, "in force", coord._mode)
    print(f"RESULT last_choice_lost={int(coord._mode != C.MODE_AUTO)}")
asyncio.run(main())
