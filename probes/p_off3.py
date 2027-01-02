"""The furnace switched off on the options page with its fire detection left ticked: what the page stores, and what is named then.

Arg: the tree. First the page itself (the 'building' step, only the furnace's box unticked), then p_off2's two cycles without a solve.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_off2 as p  # noqa: E402

sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/rounds/round13/D17/s1"))
o, c, rig = p.o, p.c, p.rig
WOOD = (c.CONF_WOOD_TANK_TOP_ENTITY, c.CONF_WOOD_TANK_BOTTOM_ENTITY, c.CONF_EXTERNAL_HEAT_ENTITY)
OFF = {"wood_furnace_enabled": False, "external_heat_detection_enabled": True}


def page():
    """What the page's save leaves stored once the furnace's box is unticked."""
    import asyncio
    rows = {k: p.t.K[k] for k in (*WOOD, c.CONF_BUFFER_TANK_TEMP_ENTITY)}
    before = {"wood_furnace_enabled": True, "external_heat_detection_enabled": True, c.CONF_WOOD_TANK_VOLUME: 500.0, **{k: row[0] for k, row in rows.items()}}
    rig.FLOW_STATES = {row[0]: p.FakeState(row[1], attributes=p.t.attrs(row[0], row[2]), last_updated=p.t.NOW) for row in rows.values()}
    flow, entry, _hass = rig.new_flow(rig.BASE_DATA, before)
    form = asyncio.run(flow.async_step_building(None))
    given = rig.schema_defaults(form)
    for marker, field in form["data_schema"].schema.items():  # what the page shows filled in is posted back with the rest
        sect = type(field).__name__ == "section"
        into = given.setdefault(str(marker), {}) if sect else given
        for key in (field.schema.schema if sect else {marker: field}):
            shown = (getattr(key, "description", None) or {}).get("suggested_value")
            if shown not in (None, ""):
                into[str(key)] = shown
    for key, value in list(given.items()):
        if isinstance(value, dict) and "wood_furnace_enabled" in value:
            given[key] = {**value, "wood_furnace_enabled": False}
        elif key == "wood_furnace_enabled":
            given[key] = False
    result = asyncio.run(flow.async_step_building(given))
    stored = dict(result["data"]) if result.get("type") == "create_entry" and result.get("data") else dict(entry.options)
    print("the page:", result.get("type"), result.get("errors"), {k: (before.get(k), stored.get(k)) for k in ("wood_furnace_enabled", "external_heat_detection_enabled", *WOOD)}, flush=True)


def main():
    o.HOUSES = (
        ("furnace switched off, fire detection left ticked", OFF, (), WOOD),
        ("the same, no hot water", {**OFF, "dhw_enabled": False}, (), (c.CONF_DHW_TEMP_ENTITY,)),
    )
    if "page" not in sys.argv[2:]:
        p.main()
    try:
        page()
    except Exception as err:  # noqa: BLE001
        print("the page: RAISED", type(err).__name__, str(err)[:300], flush=True)


if __name__ == "__main__":
    main()
