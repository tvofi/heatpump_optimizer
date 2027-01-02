"""The notice that no plan is out after a start, over a reload, with the production first refresh: the solver fails in
every cycle (or lands, the null), the production timer is fired when it is due, and the entry is reloaded once."""
from lvbase import *  # noqa: F403
from heatpump_optimizer import optimizer as om
from homeassistant.helpers import storage

KEY = "no_plan_after_start"
Coordinator = cm.HeatPumpOptimizerCoordinator


async def setup_true(hass, entry):
    """Production set-up and first refresh; only the network and the background solve are left out."""
    async def prices(self):
        keep = self._fetch_tibber_prices
        feed(self)
        for name in ("_fetch_tibber_prices", "_fetch_weather_forecast", "_fetch_solar_forecast"):
            self.__dict__.pop(name, None)
        del keep
        return 0

    async def nothing(self, *a, **k):
        return None
    with mock.patch.object(Coordinator, "_fetch_tibber_prices", prices), \
            mock.patch.object(Coordinator, "_fetch_weather_forecast", nothing), \
            mock.patch.object(Coordinator, "_fetch_solar_forecast", nothing), \
            mock.patch.object(Coordinator, "async_request_refresh", nothing):
        assert await ha_setup_entry(integration, hass, entry)
    await hass.settle()
    return entry.runtime_data


def due(hass):
    """The no-plan timers armed now."""
    return [t for t in getattr(hass, "timers", None) or [] if getattr(t[1], "func", None) is issues.async_warn_unplanned]


def rows():
    return [i for i in REG.rows() if i.startswith(KEY)]


async def case(label, notice_first, fails_after, ignore=False, turned_off=False):
    storage._reset_store_disk()
    REG.issues.clear()
    dt_util.freeze(T0)
    hass = new_hass()
    entry = FakeEntry(data=house(), entry_id="01HOUSE")
    hass.config_entries.entries.append(entry)
    real = om.HeatPumpOptimizer.optimize

    def boom(self, *a, **k):
        raise RuntimeError("the solver gives up")
    om.HeatPumpOptimizer.optimize = boom
    try:
        coord = await setup_true(hass, entry)
        armed = len(due(hass))
        log = []
        for m in (1, 31) + ((59,) if notice_first else ()):
            dt_util.freeze(T0 + timedelta(minutes=m))
            await whole_cycle(coord)
        if notice_first:
            dt_util.freeze(T0 + timedelta(minutes=60))
            for delay, action in due(hass):
                await action(dt_util.now())
        before = rows()
        if ignore:
            REG.ignore(DOMAIN, before[0])
        at = 61 if notice_first else 35
        dt_util.freeze(T0 + timedelta(minutes=at))
        assert await ha_unload_entry(integration, hass, entry)
        await hass.settle()
        if hasattr(hass, "timers"):
            hass.timers[:] = [t for t in hass.timers if t[1] is None]  # the unload's own cancels, and nothing of the old load
        if turned_off:
            entry.options = {**entry.options, "mode": "off"}
        coord = await setup_true(hass, entry)
        again = len(due(hass))
        log.append(f"+0 {'up' if rows() else '-'}")
        if not fails_after:
            om.HeatPumpOptimizer.optimize = real
        for m in (1, 31, 61, 91, 1441, 2881):
            dt_util.freeze(T0 + timedelta(minutes=at + m))
            await whole_cycle(coord)
            if m in (61,):
                for delay, action in due(hass):
                    await action(dt_util.now())
            row = [REG.issues[(DOMAIN, i)] for i in rows()]
            log.append(f"+{m} {'up' if row else '-'}{' (ignored)' if row and row[0].dismissed_version else ''}")
        plan = coord.data.get("space_plan") or coord.data.get("horizon")
        print(f"[{label}] timers armed by the first load {armed}, by the load after the reload {again}; "
              f"failed solves {coord._pipeline.hub.failures if hasattr(coord._pipeline.hub, 'failures') else coord._solve_failures}; a plan is out: {bool(plan)}")
        print(f"[{label}] RESULT before the reload: {before}; after it: {' '.join(log)}")
    finally:
        om.HeatPumpOptimizer.optimize = real


async def main():
    print("tree has clear_unraised (head):", HEAD)
    await case("notice up, then a reload; no solve ever lands", True, True)
    await case("notice up and ignored, then a reload; no solve ever lands", True, True, True)
    await case("a setting saved 35 minutes after the start; no solve ever lands", False, True)
    await case("null: notice up, then a reload whose first solve lands", True, False)
    await case("notice up, then the optimizer turned Off and a reload", True, True, turned_off=True)

asyncio.run(main())
