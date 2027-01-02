"""Outage heartbeat over a failed first set-up. HPO_TREE names the tree."""
from lv import *
OPT = {"outage_recovery_enabled": True}

async def run(name, fail, conf):
    storage._reset_store_disk()
    e = Entry(data={**BASE, **conf})
    h = Hass(states())
    feed()
    await H.ha_setup_entry(integration, h, e)
    await settle(h)
    # a power cut: no unload, no stop; the heartbeat on disk is 3 h old
    d = doc("energy")
    d["last_tick"] = (dt_util.now() - timedelta(hours=3)).isoformat()
    put("energy", d)
    got = None
    if fail:
        h2, e2 = Hass(states()), Entry(data={**BASE, **conf})
        with NoNetwork():
            try:
                await H.ha_setup_entry(integration, h2, e2)
                got = "set up"
            except ConfigEntryNotReady as err:
                got = f"not ready: {str(err)[:70]}"
            await settle(h2)
        age = (dt_util.now() - datetime.fromisoformat(doc("energy")["last_tick"])).total_seconds() / 60
        one_line(f"{name}_heartbeat_age_after_failed_setup_min", round(age, 1))
    h2, e2 = Hass(states()), Entry(data={**BASE, **conf})
    await H.ha_setup_entry(integration, h2, e2)
    c = e2.runtime_data
    await settle(h2)
    one_line(f"{name}_first", got)
    one_line(f"{name}_recovery_window_open", bool(c._outage_recovery_until))
    one_line(f"{name}_hot_water_held_back", bool(c._outage_dhw_until))
    await H.ha_unload_entry(integration, h2, e2)
    await settle(h2)

async def main():
    logging.disable(logging.ERROR)
    await run("prices_at_once", False, OPT)
    await run("router_later", True, OPT)
asyncio.run(main())
