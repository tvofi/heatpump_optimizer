"""A cold house whose updates fail: does the cold alarm still come? The whole integration in Home Assistant itself.

usage, from the root of a checkout, an interpreter with homeassistant:  core_outage.py <prices|noprices> <empty dir> <port>
The store says 15.0 inside for 3 h 59 min, so the alarm is due about a minute after the start. Every 10 s for three minutes the
room reads 15.0 and the coordinator refreshes. prices: the price sensor answers, the control. noprices: after the first good
cycle the price source is gone and no known price covers now, as when an outage outlasts the published prices.
"""
import asyncio
import datetime as dt
import logging
import os
import sys
from pathlib import Path

CASE, ROOT, PORT = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3])
REPO = Path.cwd()
sys.path.insert(0, str(REPO / "dev/audit/harnesses"))
import r13_message_start as base  # noqa: E402

base.REPO = REPO


def store(eid):
    def ago(h):
        return (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=h)).isoformat()
    key, began = f"{base.DOMAIN}_{eid}_notifier", 4.0 - 1.0 / 60
    base.write(ROOT / ".storage" / key, {"version": 1, "minor_version": 1, "key": key, "data": {"sent": {}, "told": {}, "cold": {
        "floors": [[ago(0.1), 20.0]], "readings": [[ago(h), 15.0] for h in (began, 3.5, 3, 2.5, 2, 1.5, 1, 0.5, 0.1)], "since": ago(began),
        "standing": False, "gained": [[ago(began), 15.0]]}}})


async def main():
    _nightly, seeded = base.seed()
    eid, phone = seeded["entry_id"], []
    ROOT.mkdir(parents=True, exist_ok=True)
    base.prepare(ROOT, PORT, seeded, "normal", *([""] if "phone" in base.prepare.__code__.co_varnames[:5] else []))
    store(eid)
    sys.path.insert(0, str(ROOT))
    from homeassistant import bootstrap, const, runner
    from homeassistant import config_entries as ce
    from homeassistant.helpers import issue_registry as ir
    curve, real = base.prices(), ce.ConfigEntry.async_setup

    def sense(hass, prices=True):
        for name, value in (("indoor_temperature", 15.0), ("outdoor_temperature", -5.0)):
            hass.states.async_set("sensor.ci_" + name, str(value), {"unit_of_measurement": "°C"}, force_update=True)
        if prices:
            hass.states.async_set("sensor.ci_prices", ".1", {"unit_of_measurement": "EUR/kWh", "raw_today": curve, "currency": "EUR"}, force_update=True)
        else:
            hass.states.async_set("sensor.ci_prices", "unavailable", {})

    async def entry_setup(self, hass, **more):
        if self.domain==base.DOMAIN:
            from custom_components.heatpump_optimizer import notifier

            notifier.ARMED_S = 3.0
            sense(hass)
        return await real(self, hass, **more)
    ce.ConfigEntry.async_setup = entry_setup
    hass = await bootstrap.async_setup_hass(runner.RuntimeConfig(config_dir=str(ROOT), log_no_color=True, log_file=str(ROOT / "log"), skip_pip=False))

    async def send(call):
        phone.append(f"{dt.datetime.now(dt.timezone.utc):%H:%M:%S} {call.data['message']}")
    hass.services.async_register("notify", "send_message", send)
    await asyncio.sleep(5)
    await hass.async_start()
    await asyncio.sleep(14)
    entry = hass.config_entries.async_get_entry(eid)
    coord = entry.runtime_data
    print(f"{CASE}, Home Assistant {const.__version__}, entry {entry.state.value}, phone after the start: {phone}", flush=True)
    good = bad = 0
    for _ in range(int(os.environ.get("CYCLES", "18"))):
        sense(hass, CASE=="prices")
        if CASE=="noprices":
            coord._prices = []
        await coord.async_refresh()
        good, bad = good + coord.last_update_success, bad + (not coord.last_update_success)
        await asyncio.sleep(10)
    up = sorted(i.removesuffix("_" + eid) for (d, i), r in ir.async_get(hass).issues.items() if d==base.DOMAIN and r.active)
    print(f"at the end, 15.0 inside all the time: {good} updates succeeded, {bad} failed; phone {phone}; repairs {up}; house reads "
          f"{coord.measured_beside_floor(dt.datetime.now(dt.timezone.utc))}", flush=True)
    sys.stdout.flush()
    os._exit(0)
logging.disable(logging.ERROR)
asyncio.run(main())
