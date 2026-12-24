"""D17-k1 B0: the four options steps of group B and their after-save routing,
plus the pre-fill offer switch's round trip through its own page.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/B/b0_nav.py [--perturb]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.

Oracles (strings.json selector.after_save; docs/configuration.md "After
saving ... *Menu* returns to the menu the page belongs to ... *Close* saves
and closes. The choice itself is never stored"; options.step.modbus_prefill
data_description.prefill_offer "this switch is stored, so it survives a
restart"):
  route_ok_<step>  = 1 when after_save=menu lands on the page's own menu
                     (menu_sensors / menu_overview_setup) AND close returns
                     create_entry AND after_save is in neither stored options.
  menu_lists_<step>= 1 when the parent menu offers the step.
  offer_kept       = 1 when an entry storing prefill_offer=True, reopened and
                     submitted untouched (the frontend posts what the form shows),
                     still stores True; offer_off_saved = 1 when switching it off saves False.
Metric key: the flow result type/step_id and entry.options as production writes them.
--perturb: monkeypatches HeatPumpOptimizerOptionsFlow._save_or_menu to ignore
the after-save choice (always menu): route_ok_* must drop to 0.
"""
import asyncio
import sys

sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/B")
from _common import FakeEntry, FakeHass, FakeState, config_flow, const, options_flow, submit, tail  # noqa: E402

import voluptuous as vol  # noqa: E402
from golden import _nested_schema  # noqa: E402
from heatpump_optimizer import settings_index  # noqa: E402

if "--perturb" in sys.argv:
    _orig = config_flow.HeatPumpOptimizerOptionsFlow._save_or_menu

    async def _always_menu(self, user_input, step_id=None):
        user_input = dict(user_input)
        user_input[const.CONF_AFTER_SAVE] = const.AFTER_SAVE_MENU
        return await _orig(self, user_input, step_id)
    config_flow.HeatPumpOptimizerOptionsFlow._save_or_menu = _always_menu

DATA = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_TIBBER_TOKEN: "tok"}


def untouched(schema):
    out = {}
    for marker, value in schema.schema.items():
        key = str(getattr(marker, "schema", marker))
        inner = _nested_schema(value)
        if inner is not None:
            out[key] = untouched(inner)
            continue
        default = getattr(marker, "default", vol.UNDEFINED)
        if default is not vol.UNDEFINED:
            out[key] = default() if callable(default) else default
            continue
        sug = (getattr(marker, "description", None) or {}).get("suggested_value")
        if sug is not None:
            out[key] = sug
    return out


def g7_states():
    raw = {404: ("0194h", "520"), 406: ("0196h", "420"), 712: ("02c8h", str(5 * 256 + 30)),
           713: ("02c9h", str(7 * 256)), 711: ("02c7h", str(0b11111110))}
    s = {f"sensor.hp_gchv_r{a}_{h}": FakeState(v) for a, (h, v) in raw.items()}
    s["sensor.hp_dhw_tank_temperature"] = FakeState("48.0")
    return s


def fresh(options=None, states=None):
    entry = FakeEntry(data=dict(DATA), options=dict(options or {}))
    hass = FakeHass(states=states or {})
    hass.config_entries.entries.append(entry)
    return options_flow(entry, hass), entry, hass


async def page_route(step, choice):
    flow, entry, hass = fresh()
    shown = await getattr(flow, f"async_step_{step}")(None)
    post = untouched(shown["data_schema"])
    post[const.CONF_AFTER_SAVE] = choice
    res = await submit(flow, step, post)
    return res, entry


async def prefill_route(choice):
    flow, entry, hass = fresh(states=g7_states())
    await flow.async_step_modbus_prefill(None)
    preview = await submit(flow, "modbus_prefill", {const.CONF_MODBUS_PREFILL_PREFIX: "hp"})
    post = untouched(preview["data_schema"])
    post[const.CONF_AFTER_SAVE] = choice
    res = await submit(flow, "modbus_prefill", post)
    return res, entry


async def main():
    parents = {"entities": "menu_sensors", "entities_metering": "menu_sensors",
               "entities_pump": "menu_sensors", "modbus_prefill": "menu_overview_setup"}
    for step, parent in parents.items():
        if step == "modbus_prefill":
            rm, em = await prefill_route(const.AFTER_SAVE_MENU)
            rc, ec = await prefill_route(const.AFTER_SAVE_CLOSE)
        else:
            rm, em = await page_route(step, const.AFTER_SAVE_MENU)
            rc, ec = await page_route(step, const.AFTER_SAVE_CLOSE)
        ok = (rm.get("type") == "menu" and rm.get("step_id") == parent
              and rc.get("type") == "create_entry"
              and const.CONF_AFTER_SAVE not in em.options
              and const.CONF_AFTER_SAVE not in (rc.get("data") or {}))
        print(f"# {step}: menu->{rm.get('type')}/{rm.get('step_id')} close->{rc.get('type')} "
              f"errors={rm.get('errors') or rc.get('errors')}")
        print(f"RESULT route_ok_{step}={int(ok)}")
        flow, _, _ = fresh()
        menu = await getattr(flow, f"async_step_{parent}")(None)
        print(f"RESULT menu_lists_{step}={int(step in (menu.get('menu_options') or {}))}")

    # prefill_offer round trip
    flow, entry, hass = fresh(options={const.CONF_PREFILL_OFFER: True}, states=g7_states())
    first = await flow.async_step_modbus_prefill(None)
    post1 = untouched(first["data_schema"])
    print(f"# first form posts prefill_offer={post1.get(const.CONF_PREFILL_OFFER)!r} for a stored True")
    preview = await submit(flow, "modbus_prefill", post1)
    post2 = {const.CONF_AFTER_SAVE: const.AFTER_SAVE_MENU}
    await submit(flow, "modbus_prefill", post2)
    print(f"RESULT offer_kept={int(entry.options.get(const.CONF_PREFILL_OFFER) is True)}")
    print(f"RESULT offer_install_wide={int(config_flow._prefill_offer_stored(hass))}")
    flow, entry, hass = fresh(options={const.CONF_PREFILL_OFFER: True}, states=g7_states())
    await flow.async_step_modbus_prefill(None)
    await submit(flow, "modbus_prefill", {const.CONF_MODBUS_PREFILL_PREFIX: "hp", const.CONF_PREFILL_OFFER: False})
    await submit(flow, "modbus_prefill", {const.CONF_AFTER_SAVE: const.AFTER_SAVE_MENU})
    print(f"RESULT offer_off_saved={int(entry.options.get(const.CONF_PREFILL_OFFER) is False)}")


asyncio.run(main())
tail()
