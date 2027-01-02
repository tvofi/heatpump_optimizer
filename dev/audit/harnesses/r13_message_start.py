#!/usr/bin/env python3
"""A cold house over a restart, in Home Assistant itself: is the message on the phone? (R13-MESSAGE-PATH)

Home Assistant's own bootstrap sets up the whole integration and the shipped ``notifications`` blueprint. The room is at
15, the floor at 20, and the store says it was cold for 2 h before a stop of 2.5 h; a second notice is raised in the
set-up. Needs an interpreter with ``homeassistant``, which fetches the integrations' requirements as it does at home:

    python3 dev/audit/harnesses/r13_message_start.py <start> [--early] [--dir DIR] [--port N] [--nightly]

start ``normal``; ``reload``: then reloaded, and set up anew while Home Assistant runs; ``stopped``: stopped while it
starts; ``night``: started in quiet hours that end a minute later, beside a second entry's messages; ``missed``: started
after them (its wait of 15 min is 5 s here), with what they held back not found again yet. ``--early`` is the null control: messages are told from the set-up on, before any automation listens. The wait
of 60 s after the start (``notifier.ARMED_S``) is 3 s here, and a look notice's hour (``messages.STEADY``) is none. ``--nightly`` runs the nightly lane's own check A18 as well.
"""
from __future__ import annotations

import os

for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")

import argparse
import asyncio
import datetime as dt
import json
import logging
import shutil
import sys
import tempfile
from pathlib import Path


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


REPO = Path(repo_root(__file__))
DOMAIN = "heatpump_optimizer"
CONFIG = """
homeassistant: {{name: T, latitude: 59.3, longitude: 18.1, elevation: 20, unit_system: metric, time_zone: Europe/Stockholm, currency: EUR}}
http: {{server_port: {port}}}
automation: !include automations.yaml
"""
SAID = {"cold": "too cold", "other": "does not hold a setting"}


def seed():
    import homeassistant.config_entries  # noqa: F401 - the real one, before the lane's helpers put the stub on the path

    sys.path[:0] = [str(REPO / "tests")]
    import nightly_ha

    return nightly_ha, nightly_ha._seed_payload()


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data if isinstance(data, str) else json.dumps(data))


def quiet(start):
    """The quiet hours of the run, as the blueprint takes them: none, one ending a minute on, one that ended a minute ago."""
    from zoneinfo import ZoneInfo

    now = dt.datetime.now(ZoneInfo("Europe/Stockholm"))
    ends = {"night": 75, "missed": -60}.get(start)
    at = [now - dt.timedelta(hours=1), now + dt.timedelta(seconds=ends)] if ends else []
    return [t.strftime("%H:%M:%S") for t in at] or ["00:00:00", "00:00:00"]


def prepare(root, port, seeded, start, phone):
    """The home's files: its configuration, the blueprint and one automation from it, the integration and its entry."""
    from homeassistant import config_entries as ce

    now = dt.datetime.now(dt.timezone.utc)
    own = {"price_source": "entity", "price_entity": "sensor.ci_prices", "min_temperature": 20.0, "heat_pump_power_entity": None, "dhw_temp_entity": None}
    write(root / "configuration.yaml", CONFIG.format(port=port))
    write(root / "automations.yaml", [{"id": "a", "alias": "a", "use_blueprint": {"path": "hpo/n.yaml", "input": {
        "notify_entity": "notify.x", "quiet_start": quiet(start)[0], "quiet_end": quiet(start)[1], "phone_action": phone}}}])
    (root / "blueprints/automation/hpo").mkdir(parents=True)
    write(root / "blueprints/automation/hpo/n.yaml",
          (REPO / "blueprints/automation/notifications.yaml").read_text().replace('delay: "00:15:00"', 'delay: "00:00:05"'))
    shutil.copytree(REPO / "custom_components" / DOMAIN, root / "custom_components" / DOMAIN)
    write(root / ".storage/core.config_entries", {
        "version": ce.STORAGE_VERSION, "minor_version": ce.STORAGE_VERSION_MINOR, "key": "core.config_entries", "data": {"entries": [{
            "created_at": now.isoformat(), "modified_at": now.isoformat(), "data": seeded["data"] | own, "options": seeded["options"] | own,
            "disabled_by": None, "discovery_keys": {}, "domain": DOMAIN, "entry_id": seeded["entry_id"], "minor_version": 1,
            "pref_disable_new_entities": False, "pref_disable_polling": False, "source": "user", "subentries": [], "title": "Home",
            "unique_id": seeded["unique_id"], "version": seeded["version"]}]}})


def store(root, entry_id, told=()):
    """What the stop left: cold since 4.5 h ago, the last reading 2.5 h ago, and what was ``told``."""
    def ago(h):
        return (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=h)).isoformat()
    key = f"{DOMAIN}_{entry_id}_notifier"
    write(root / ".storage" / key, {"version": 1, "minor_version": 1, "key": key, "data": {"sent": {}, "told": dict(told), "cold": {
        "floors": [[ago(2.5), 20.0]], "readings": [[ago(h), 15.0] for h in (4.5, 4, 3.5, 3, 2.5)], "since": ago(4.5),
        "standing": False, "gained": [[ago(4.5), 15.0]]}}})


def prices():
    first = dt.datetime.now(dt.timezone.utc).replace(minute=0, second=0, microsecond=0) - dt.timedelta(hours=3)
    hours = [first + dt.timedelta(hours=i) for i in range(41)]
    return [{"start": a.isoformat(), "end": b.isoformat(), "value": .1 + .01 * (i % 7)} for i, (a, b) in enumerate(zip(hours, hours[1:]))]


async def run(given, root):
    nightly, seeded = seed()
    entry_id, phone, titles = seeded["entry_id"], [], []
    prepare(root, given.port, seeded, given.start, given.phone)
    ago = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=30)).isoformat()
    store(root, entry_id, {"pump_write_ignored": {"key": "up", "at": ago, "times": 1}} if given.start == "missed" else {})
    sys.path.insert(0, str(root))
    from homeassistant import bootstrap, const, core, runner
    from homeassistant import config_entries as ce

    curve, real = prices(), ce.ConfigEntry.async_setup

    async def entry_setup(self, hass, **more):
        if self.domain != DOMAIN:
            return await real(self, hass, **more)
        from custom_components.heatpump_optimizer import issues, messages, notifier

        notifier.ARMED_S, messages.STEADY = 3.0, dt.timedelta(0)
        if given.early:
            notifier.once_heard = lambda _hass, _entry, tell: tell()
        for name, value, unit, extra in (("indoor_temperature", 15.0, "°C", {}), ("outdoor_temperature", -5.0, "°C", {}),
                                         ("prices", .1, "EUR/kWh", {"raw_today": curve, "currency": "EUR"})):
            hass.states.async_set("sensor.ci_" + name, str(value), {"unit_of_measurement": unit, **extra})
        done = await real(self, hass, **more)
        issues.set_issue(hass, "pump_write_ignored", True, entry_id=self.entry_id)
        return done
    ce.ConfigEntry.async_setup = entry_setup

    def say(what):
        entry = hass.config_entries.async_get_entry(entry_id)
        from custom_components.heatpump_optimizer import notifier

        kept = notifier._NOTIFIERS.get(entry_id)
        print(f"{what:38s} on the phone: " + ", ".join(f"{k} {sum(text in m for m in phone)}" for k, text in SAID.items())
              + f" | marked told: {sorted(kept._outbox.told) if kept else '-'}", flush=True)
        phone.clear()

    print(f"{given.start}{', null control: told from the set-up on' if given.early else ''}, Home Assistant {const.__version__}", flush=True)
    hass = await bootstrap.async_setup_hass(runner.RuntimeConfig(config_dir=str(root), log_no_color=True, log_file=str(root / "log"), skip_pip=False))

    async def send(call):
        phone.append(call.data["message"])
        titles.append(call.data["title"])
    hass.services.async_register("notify", "mobile_app_ok" if given.phone else "send_message", send)
    await asyncio.sleep(12)  # the first solve runs in the background
    if given.start == "stopped":
        hass.bus.async_listen_once(const.EVENT_HOMEASSISTANT_START, core.callback(lambda _e: hass.set_state(core.CoreState.stopping)))
        await hass.async_start()
        await asyncio.sleep(5)
        return say("stopped while it starts")
    await hass.async_start()
    await asyncio.sleep(18)
    say("after the start")
    if given.start == "night":
        from custom_components.heatpump_optimizer import services

        real_answer = services.notifier.waiting  # a second entry's answer beside the first's

        def both(*asked):
            mine = real_answer(*asked)
            return mine + [{**m, "entry_id": "second", "title": "Cabin"} for m in mine]
        services.notifier.waiting = both
        await asyncio.sleep(62)
        print("the morning's messages:", titles, flush=True)
        say("when quiet hours have ended")
    if given.start == "reload":
        await hass.config_entries.async_reload(entry_id)
        await asyncio.sleep(14)
        say("reloaded, already told")
        await hass.config_entries.async_unload(entry_id)
        store(root, entry_id)
        await hass.config_entries.async_setup(entry_id)
        await asyncio.sleep(14)
        say("set up anew while it runs, not told")
    if given.nightly:
        from custom_components.heatpump_optimizer import issues

        issues.clear_issue(hass, "pump_write_ignored", entry_id)
        await hass.config_entries.async_get_entry(entry_id).runtime_data.async_refresh()
        checks = nightly.Checks()
        await nightly._async_check_a18(checks, hass, hass.config_entries.async_get_entry(entry_id))
        print("nightly A18:", checks.failures() or "passed", flush=True)


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("start", choices=("normal", "reload", "stopped", "night", "missed"))
    ask.add_argument("--early", action="store_true")
    ask.add_argument("--nightly", action="store_true")
    ask.add_argument("--phone", default="", choices=("", "mobile_app_ok", " notify.mobile_app_ok"), help="the text in the blueprint's phone action")
    ask.add_argument("--dir", type=Path)
    ask.add_argument("--port", type=int, default=18231)
    given = ask.parse_args()
    logging.disable(logging.ERROR)
    asyncio.run(run(given, Path(given.dir or tempfile.mkdtemp())))
    sys.stdout.flush()
    os._exit(0)  # Home Assistant's own threads


if __name__ == "__main__":
    main()
