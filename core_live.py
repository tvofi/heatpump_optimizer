"""The whole integration in Home Assistant itself with the shipped notifications blueprint; what reaches the phone in each case.

usage, from the root of a checkout, an interpreter with homeassistant:  core_live.py <case> <empty dir> <port>
  flap     a healthy house at 21: one failed price read while the prices still cover today and tomorrow, twice; the space set-point
           entity unavailable for one cycle, twice
  outage   a room at 15 whose cold began 4.5 h ago, and no price that covers now: refreshes that fail one after another
  night1, night2   the same directory twice: a notice told in quiet hours, then Home Assistant started again before they end and its
           check only finding the cause again after them
STEADY_S=5 shortens the hour a look message waits, where the checkout has one. ENDS: quiet hours end so many seconds on.
Built on the fixer's harness r13_message_start.py (its home, its seed), with quiet hours and notices of its own.
"""
import asyncio
import datetime as dt
import json
import logging
import os
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

CASE, ROOT, PORT = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3])
REPO = Path.cwd()
sys.path.insert(0, str(REPO / "dev/audit/harnesses"))
import r13_message_start as base  # noqa: E402

base.REPO = REPO
MORE = {"space_setpoint_entity": "number.ci_space"} if CASE=="flap" else {}


async def main():
    _nightly, seeded = base.seed()
    seeded["data"] |= MORE
    seeded["options"] |= MORE
    eid, phone = seeded["entry_id"], []
    if CASE != "night2":
        ROOT.mkdir(parents=True, exist_ok=True)
        base.prepare(ROOT, PORT, seeded, "normal", *([""] if "phone" in base.prepare.__code__.co_varnames[:5] else []))
    if CASE in ("night1", "night2"):
        now = dt.datetime.now(ZoneInfo("Europe/Stockholm"))
        auto = json.loads((ROOT / "automations.yaml").read_text())
        if CASE=="night1":
            auto[0]["use_blueprint"]["input"] |= {"quiet_start": (now - dt.timedelta(hours=1)).strftime("%H:%M:%S"), "quiet_end": (now + dt.timedelta(seconds=int(os.environ.get("ENDS", "150")))).strftime("%H:%M:%S")}
            (ROOT / "automations.yaml").write_text(json.dumps(auto))
        print("quiet hours", auto[0]["use_blueprint"]["input"]["quiet_start"], "to", auto[0]["use_blueprint"]["input"]["quiet_end"])
    if CASE=="outage":
        base.store(ROOT, eid)
    sys.path.insert(0, str(ROOT))
    from homeassistant import bootstrap, const, runner
    from homeassistant import config_entries as ce
    from homeassistant.helpers import issue_registry as ir

    curve, real = base.prices(), ce.ConfigEntry.async_setup
    room = 15.0 if CASE=="outage" else 21.0

    def sense(hass, prices=True, space="35"):
        for name, value, unit, extra in (("indoor_temperature", room, "°C", {}), ("outdoor_temperature", -5.0, "°C", {})):
            hass.states.async_set("sensor.ci_" + name, str(value), {"unit_of_measurement": unit, **extra}, force_update=True)
        if prices:
            hass.states.async_set("sensor.ci_prices", ".1", {"unit_of_measurement": "EUR/kWh", "raw_today": curve, "currency": "EUR"}, force_update=True)
        else:
            hass.states.async_set("sensor.ci_prices", "unavailable", {})
        hass.states.async_set("number.ci_space", space, {"unit_of_measurement": "°C", "min": 20, "max": 50, "step": 1} if space != "unavailable" else {})

    async def entry_setup(self, hass, **more):
        if self.domain==base.DOMAIN:
            from custom_components.heatpump_optimizer import notifier

            notifier.ARMED_S = 3.0
            if (wait := os.environ.get("STEADY_S")) and hasattr(notifier.messages, "STEADY"):
                notifier.messages.STEADY = dt.timedelta(seconds=float(wait))
            sense(hass)
        return await real(self, hass, **more)
    ce.ConfigEntry.async_setup = entry_setup
    hass = await bootstrap.async_setup_hass(runner.RuntimeConfig(config_dir=str(ROOT), log_no_color=True, log_file=str(ROOT / "log"), skip_pip=False))

    async def send(call):
        phone.append(f"{dt.datetime.now(ZoneInfo('Europe/Stockholm')):%H:%M:%S} {call.data['message']}")
    hass.services.async_register("notify", "send_message", send)
    print(f"{CASE}, Home Assistant {const.__version__}", flush=True)
    await asyncio.sleep(12)
    await hass.async_start()
    await asyncio.sleep(16)
    entry = hass.config_entries.async_get_entry(eid)
    coord = entry.runtime_data
    from custom_components.heatpump_optimizer import issues, notifier

    def say(what):
        kept = notifier._NOTIFIERS.get(coord) or notifier._NOTIFIERS.get(entry)
        up = sorted(i.removesuffix("_" + eid) for (d, i), r in ir.async_get(hass).issues.items() if d==base.DOMAIN and r.active)
        print(f"{dt.datetime.now(ZoneInfo('Europe/Stockholm')):%H:%M:%S} {what}: phone {phone} | told {sorted(kept._outbox.told) if kept else '-'} | repairs {up}", flush=True)
        phone.clear()
    print("entry", entry.state.value)
    say("after the start")
    if CASE=="flap":
        for again in (1, 2):
            sense(hass, prices=False)
            await coord.async_refresh()
            print("   last update success", coord.last_update_success, "prices known", len(coord._prices or []))
            await asyncio.sleep(13)
            say(f"price read failed once ({again})")
            sense(hass)
            await coord.async_refresh()
            await asyncio.sleep(12)
            say("prices back")
        for again in (1, 2):
            sense(hass, space="unavailable")
            await coord.async_refresh()
            await asyncio.sleep(13)
            say(f"set-point entity unavailable for one cycle ({again})")
            sense(hass)
            await coord.async_refresh()
            await asyncio.sleep(12)
            say("set-point back")
    if CASE=="outage":
        say("before")
        coord._prices = []
        for i in range(4):
            sense(hass, prices=False)
            await coord.async_refresh()
            await asyncio.sleep(1)
            cold = (notifier._NOTIFIERS.get(coord) or notifier._NOTIFIERS.get(entry))._cold
            print(f"   refresh {i}: success {coord.last_update_success}, cold readings {len(cold.readings)}, last {cold.readings[-1][0] if cold.readings else None}", flush=True)
    if CASE=="night1":
        issues.set_issue(hass, "floor_return_silent", True, entry_id=eid, placeholders={"entity_id": "sensor.x", "minutes": "60"})
        await asyncio.sleep(12)
        say("the notice told in quiet hours")
        await hass.async_stop(force=True)
    if CASE=="night2":
        while True:
            now = dt.datetime.now(ZoneInfo("Europe/Stockholm")).strftime("%H:%M:%S")
            if now > auto[0]["use_blueprint"]["input"]["quiet_end"]:
                break
            await asyncio.sleep(1)
        await asyncio.sleep(5)
        say("quiet hours have ended")
        issues.set_issue(hass, "floor_return_silent", True, entry_id=eid, placeholders={"entity_id": "sensor.x", "minutes": "60"})
        await asyncio.sleep(15)
        await coord.async_refresh()
        await asyncio.sleep(15)
        say("the check found it again")
    sys.stdout.flush()
    os._exit(0)
logging.disable(logging.ERROR)
asyncio.run(main())
