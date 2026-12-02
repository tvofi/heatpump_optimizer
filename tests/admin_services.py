#!/usr/bin/env python3
"""The actions that write configuration or learned state are admin-only.

R11-OWNER-HACS-ADMIN-SERVICES (the HACS default-catalog review): the eight
actions that write an entry's options, its entity assignment, or its learned
and stored state are registered through Home Assistant's
``async_register_admin_service``. Driven through the real registration path
(``async_setup`` -> ``services.async_register_services``) on every install
shape the config flow can build:

- a logged-in non-admin's call of each admin action raises ``Unauthorized``,
  the handler is never entered and the entry's data and options are unchanged;
- a user id the auth store does not hold raises ``UnknownUser``;
- an administrator's call, and a call with no user (an automation), reaches
  the handler, and its response comes back;
- the read-only actions run for both users (the null control);
- the gated set, read off the registry, is exactly the eight.

    PYTHONPATH=tests/hastub python3 tests/admin_services.py
"""
from __future__ import annotations

import asyncio
import copy
import sys

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from homeassistant.core import Context  # noqa: E402
from homeassistant.exceptions import HomeAssistantError, Unauthorized, UnknownUser  # noqa: E402
from homeassistant.helpers import service as ha_service  # noqa: E402

import heatpump_optimizer as integration  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState, Results, ha_setup_entry  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import services as services_mod  # noqa: E402

R = Results("admin services")
DOMAIN = const.DOMAIN

#: The actions the gate must cover, by what each writes (the PR body's table).
ADMIN = {
    "set_thermal_parameters": "handle_set_thermal_params",  # entry options
    "apply_schedule": "handle_apply_schedule",  # entry options
    "apply_topology": "handle_apply_topology",  # entry options
    "assign_entity": "handle_assign_entity",  # entry options (entity assignment)
    "factory_reset": "handle_factory_reset",  # options, learned state, stores
    "debug_collect": "handle_debug_collect",  # entry option on start, bundle on stop
    "reset_heat_loss_learners": "handle_reset_heat_loss",  # learned state
    "restore_learned_snapshot": "handle_restore_snapshot",  # learned state
}
READ_ONLY = {
    "simulate_plan": "handle_simulate_plan",
    "diagnose_interval": "handle_diagnose_interval",
}

# Every handler is spied on before registration, so a refused call is shown
# not to have entered it -- not only to have raised.
ENTERED: list[str] = []


def _spy(name, original):
    async def spy(hass, call):
        ENTERED.append(name)
        return await original(hass, call)

    return spy


for _service, _fn in {**ADMIN, **READ_ONLY}.items():
    setattr(services_mod, _fn, _spy(_service, getattr(services_mod, _fn)))

# ---------------------------------------------------------------------------
# install shapes, from the config flow's keys (config_flow.py, const.py): hot
# water on or off, a combi tank, two zones, a backup heater (hybrid), an
# outside heat source (wood furnace with flue detection), each bare and with the
# optional sensors. The config flow has no key that turns space heating off, so
# no hot-water-only shape exists to build.
# ---------------------------------------------------------------------------
BASE = {
    "name": "Home",
    const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
    const.CONF_PRICE_ENTITY: "sensor.prices",
    const.CONF_WEATHER_ENTITY: "weather.home",
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
}
SHAPES = {
    "space heating only": {const.CONF_DHW_ENABLED: False},
    "space and hot water": {
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
    },
    "combi tank": {
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        const.CONF_DHW_COMBI_TANK_ENABLED: True,
        const.CONF_BUFFER_TANK_VOLUME: 504.0,
        const.CONF_MIXING_VALVE_MODE: "smart_write",
    },
    "two zones": {const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON},
    "hybrid (backup heater)": {
        const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY: "switch.backup",
    },
    "outside source (wood furnace)": {
        const.CONF_WOOD_FURNACE_ENABLED: True,
        const.CONF_EXTERNAL_HEAT_ENABLED: True,
        const.CONF_EXTERNAL_HEAT_ENTITY: "sensor.flue",
    },
}
OPTIONAL_SENSORS = {
    const.CONF_POWER_ENTITY: "sensor.power",
    const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
}
STATES = {
    "sensor.indoor": "21.0", "sensor.outdoor": "2.0", "sensor.dhw": "48.0",
    "sensor.power": "1200", "sensor.buffer": "35.0", "sensor.buffer2": "34.0",
    "sensor.flue": "20.0", "switch.backup": "off",
    "weather.home": "cloudy",
}


def _seed(hass) -> None:
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.5 + 0.1 * (h % 4)}
        for h in range(48)
    ]}))
    for entity_id, state in STATES.items():
        hass.states.set(entity_id, FakeState(state))


def _payloads(entry_id: str) -> dict[str, dict]:
    """A schema-valid call of each admin action; factory_reset runs last."""
    return {
        "set_thermal_parameters": {"house_thermal_mass": 20.0},
        "apply_schedule": {"entry_id": entry_id},
        "apply_topology": {"entry_id": entry_id, "layout": "no_valve"},
        "assign_entity": {
            "entry_id": entry_id, "key": const.CONF_BUFFER_TANK_TEMP_ENTITY,
            "entity_id": "sensor.buffer2",
        },
        "debug_collect": {"entry_id": entry_id, "action": "status"},
        "reset_heat_loss_learners": {"entry_id": entry_id},
        "restore_learned_snapshot": {"entry_id": entry_id},
        "factory_reset": {"entry_id": entry_id, "scope": "learners"},
    }


async def _call(hass, service, data, user_id):
    """("returned", value) or ("raised", error), with the entered handlers."""
    before = len(ENTERED)
    try:
        out = ("returned", await hass.services.async_call(
            DOMAIN, service, dict(data), blocking=True, context=Context(user_id=user_id)))
    except Exception as err:  # noqa: BLE001 -- the outcome is what is checked
        out = ("raised", err)
    return out, ENTERED[before:]


def _state(entry) -> tuple:
    return copy.deepcopy((dict(entry.data), dict(entry.options), entry.unique_id))


async def _drive(label: str, data: dict) -> None:
    hass = FakeHass()
    _seed(hass)
    hass.auth.add_user("admin-id", is_admin=True)
    hass.auth.add_user("user-id", is_admin=False)
    entry = FakeEntry(data=data, entry_id="e1")
    ok = await ha_setup_entry(integration, hass, entry)
    R.check(f"[{label}] the entry sets up", ok is True, f"setup returned {ok!r}")
    if ok is not True:
        return
    payloads = _payloads(entry.entry_id)
    R.check(
        f"[{label}] a payload is driven for every admin action",
        set(payloads) == set(ADMIN),
        f"{sorted(set(ADMIN) ^ set(payloads))}",
    )

    # Refusals first, while nothing has changed the entry.
    for service, payload in payloads.items():
        before = _state(entry)
        (kind, value), entered = await _call(hass, service, payload, "user-id")
        R.check(
            f"[{label}] {service}: a non-admin is refused with Unauthorized, nothing written",
            kind == "raised" and type(value) is Unauthorized and value.user_id == "user-id"
            and not entered and _state(entry) == before,
            f"{kind} {value!r}, entered {entered}",
        )
        (kind, value), entered = await _call(hass, service, payload, "ghost-id")
        R.check(
            f"[{label}] {service}: an unknown user is refused with UnknownUser",
            kind == "raised" and isinstance(value, UnknownUser) and not entered
            and _state(entry) == before,
            f"{kind} {value!r}, entered {entered}",
        )

    # The null control: the read-only actions run for both users.
    for service in READ_ONLY:
        for user_id in ("user-id", "admin-id"):
            (kind, value), entered = await _call(hass, service, {}, user_id)
            R.check(
                f"[{label}] {service} (read-only) runs for {user_id}",
                entered == [service] and not isinstance(value, Unauthorized),
                f"{kind} {value!r}, entered {entered}",
            )

    # An automation's call carries no user: it passes, as it did before.
    (kind, value), entered = await _call(
        hass, "debug_collect", payloads["debug_collect"], None)
    R.check(
        f"[{label}] debug_collect with no user (an automation) runs and answers",
        entered == ["debug_collect"] and kind == "returned"
        and entry.entry_id in (value or {}).get("debug", {}),
        f"{kind} {value!r}, entered {entered}",
    )

    # An administrator reaches every handler; a refusal there is the
    # handler's own rule (no snapshot to restore), never the gate's.
    for service, payload in payloads.items():
        (kind, value), entered = await _call(hass, service, payload, "admin-id")
        R.check(
            f"[{label}] {service}: an administrator reaches the handler",
            entered == [service] and not isinstance(value, Unauthorized)
            and (kind == "returned" or isinstance(value, HomeAssistantError)),
            f"{kind} {value!r}, entered {entered}",
        )
        if service == "reset_heat_loss_learners":
            R.check(
                f"[{label}] reset_heat_loss_learners: the admin call's response comes back",
                kind == "returned" and entry.entry_id in (value or {}).get("reset", ()),
                f"{kind} {value!r}",
            )


def _registry_census() -> None:
    """The gated set, read off what registration hands the registry."""
    hass = FakeHass()
    services_mod.async_register_services(hass)
    registered = hass.services.async_services()[DOMAIN]
    gated = {
        name for name, handler in registered.items()
        if getattr(handler, "func", None) is ha_service._async_admin_handler
    }
    R.check(
        "the admin gate wraps exactly the eight actions that write configuration or learned state",
        gated == set(ADMIN),
        f"gated {sorted(gated)}",
    )
    R.check(
        "every other registered action is plain (registered: sixteen)",
        set(registered) - gated == set(registered) - set(ADMIN) and len(registered) == 16,
        f"plain {sorted(set(registered) - gated)}",
    )
    responses = {
        name: hass.services.supports_response[(DOMAIN, name)] for name in sorted(ADMIN)
    }
    R.check(
        "each admin action keeps its response mode through the helper",
        responses == {
            name: ("none" if name == "set_thermal_parameters" else "optional")
            for name in ADMIN
        },
        str(responses),
    )


_registry_census()
for _label, _shape in SHAPES.items():
    for _with_sensors in (False, True):
        _data = {**BASE, **_shape, **(OPTIONAL_SENSORS if _with_sensors else {})}
        asyncio.run(_drive(
            f"{_label}, {'with' if _with_sensors else 'without'} optional sensors", _data))

sys.exit(R.close("admin-service checks"))
