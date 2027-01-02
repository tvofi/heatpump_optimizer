"""A phone that is gone or renamed, in Home Assistant itself: the shipped blueprint, one message event, one error message.

usage, from the root of a checkout, an interpreter with homeassistant: core_phone.py <empty dir> [port]
Cases, one automation each: the notify entity alone; a phone action that exists, one that does not (the phone was renamed),
one typed without ``notify.``, one with a stray space; and the notify entity missing. What was sent, what the log and
Repairs say, and whether the automation is still on.
"""
import asyncio
import json
import logging
import os
import sys
from pathlib import Path

root, port = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 18461
REPO = Path.cwd()
root.mkdir(parents=True, exist_ok=True)
(root / "blueprints/automation/hpo").mkdir(parents=True)
(root / "blueprints/automation/hpo/n.yaml").write_text((REPO / "blueprints/automation/notifications.yaml").read_text())
CASES = {"entity_only": {}, "phone_ok": {"phone_action": "notify.mobile_app_ok"}, "phone_gone": {"phone_action": "notify.mobile_app_old"},
         "phone_no_domain": {"phone_action": "mobile_app_ok"}, "phone_space": {"phone_action": " notify.mobile_app_ok "},
         "entity_gone": {"notify_entity": "notify.gone"}}
(root / "automations.yaml").write_text(json.dumps([{"id": k, "alias": k, "use_blueprint": {"path": "hpo/n.yaml", "input": {
    "notify_entity": "notify.x", "quiet_start": "00:00:00", "quiet_end": "00:00:00", **more}}} for k, more in CASES.items()]))
(root / "configuration.yaml").write_text(f"homeassistant: {{name: T, latitude: 59.3, longitude: 18.1, elevation: 20, unit_system: metric, time_zone: Europe/Stockholm}}\nhttp: {{server_port: {port}}}\nautomation: !include automations.yaml\n")


async def main():
    from homeassistant import bootstrap, runner
    from homeassistant.helpers import issue_registry as ir
    from homeassistant.core import SupportsResponse

    hass = await bootstrap.async_setup_hass(runner.RuntimeConfig(config_dir=str(root), log_no_color=True, log_file=str(root / "log"), skip_pip=False))
    sent = []

    async def entity(call):
        sent.append(("notify.send_message", call.data.get("entity_id"), call.data["message"]))

    async def phone(call):
        sent.append(("notify.mobile_app_ok", None, call.data["message"]))
    hass.services.async_register("notify", "send_message", entity)
    hass.services.async_register("notify", "mobile_app_ok", phone)
    hass.services.async_register("heatpump_optimizer", "get_messages", lambda call: {"messages": []}, supports_response=SupportsResponse.ONLY)
    await hass.async_start()
    await asyncio.sleep(3)
    data = {"entry_id": "e", "id": "house_cold", "urgency": "act_now", "group": "house", "title": "Home", "message": "M", "url": "/config/repairs", "button": "Open Repairs"}
    for name in CASES:
        for other in CASES:
            await hass.services.async_call("automation", "turn_on" if other==name else "turn_off", {"entity_id": f"automation.{other}"}, blocking=True)
        sent.clear()
        before = (root / "log").stat().st_size if (root / "log").exists() else 0
        hass.bus.async_fire("heatpump_optimizer_message", {**data, "message": name})
        await asyncio.sleep(1.5)
        said = [line[:260] for line in ((root / "log").read_bytes()[before:].decode().splitlines() if (root / "log").exists() else []) if "WARNING" in line or "ERROR" in line]
        found = [f"{d}.{i}" for (d, i), row in ir.async_get(hass).issues.items() if row.active]
        print(f"{name:16s} sent {sent} | state {hass.states.get(f'automation.{name}').state} | log {said} | repairs {found}", flush=True)
    sys.stdout.flush()
    os._exit(0)
logging.disable(logging.NOTSET)
asyncio.run(main())
