#!/usr/bin/env python3
"""The ten roles R11-OWNER-ROLE-SLOT-PICKERS-P3 published, against literal expectations.

    PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/r11_pickers_p3_slots.py
    ... r11_pickers_p3_slots.py --null-base <checkout> [--null-extra '<json>']

Default arm: over 16 D12 cells (single/hybrid source x one/two zones x
with/without wood heater x hot water off/on), each role assigned vs not. The
role's slot is drawn exactly when assigned and its place is drawn, at a place,
device class and domain list read from no production table. Assigning it moves
nothing but its own slot. It is labelled differently from English in every
language ``topology._TRANSLATIONS`` ships. And the two other readers of the
slot table agree with it. The ``assign_entity`` service's schema accepts each
role and its handler refuses a domain the role's row does not list, and each
role's options picker offers exactly the row's domains. Prints one BAD line
per departure, then

    RESULT p3_cells=16 p3_roles=10 p3_bad=0 p3_untranslated=0 p3_surfaces_bad=0

and exits 1 on any BAD.

EXPECTED RESULT p3_cells=16
EXPECTED RESULT p3_roles=10
EXPECTED RESULT p3_bad=0
EXPECTED RESULT p3_untranslated=0
EXPECTED RESULT p3_surfaces_bad=0

``--null-base`` arm: dumps ``describe_setup`` and ``render_text_summary`` over
1536 cells (the axes above x every mixing-valve mode x no buffer / a 500 l
store x floor / radiator emitter x six languages). None of the ten roles is
assigned. The dump runs once under this checkout and once under the given one, and prints
``RESULT null_cells=<n> null_identical=<1|0>``. Perturbation: ``--null-extra
'{"heat_pump_cop_entity": "sensor.cop"}'`` assigns a role in both dumps and
prints ``null_identical=0`` against a base that predates the rows.
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import subprocess
import sys
from pathlib import Path

_FLAG = ("binary_sensor", "switch", "input_boolean", "sensor")
WANT = {
    "heat_pump_cop_entity": ("heat_pump", None, ("sensor",)),
    "heat_pump_heat_energy_entity": ("heat_pump", "energy", ("sensor",)),
    "compressor_freq_sensor": ("heat_pump", "frequency", ("sensor",)),
    "heat_pump_backup_heater_entity": ("heat_pump", None, _FLAG),
    "heat_pump_capacity_limited_entity": ("heat_pump", None, _FLAG),
    "heat_pump_dhw_booster_entity": ("dhw_tank", None, _FLAG),
    "dhw_inlet_entity": ("dhw_tank", "temperature", ("sensor",)),
    "dhw_disinfection_switch_entity": ("dhw_tank", None, ("switch", "input_boolean")),
    "buffer_room_temp_entity": ("buffer_tank", "temperature", ("sensor",)),
    "indoor_humidity_entity": ("upper_zone", "humidity", ("sensor",)),
}


def _cfg(const, hyb, tz, wood, dhw):
    return {
        const.CONF_HYBRID_SOURCE_ENABLED: hyb,
        const.CONF_TWO_ZONE_MODE: tz,
        const.CONF_WOOD_FURNACE_ENABLED: wood,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top" if wood else None,
        const.CONF_DHW_ENABLED: dhw,
    }


def surfaces() -> list[str]:
    """The assign service and the options pickers read the same rows."""
    import asyncio
    from types import SimpleNamespace

    from heatpump_optimizer import config_flow, services

    bad: list[str] = []
    pickers = {row.key: row.widget for row in config_flow._OPTION_FIELDS}
    hass = SimpleNamespace(states=SimpleNamespace(get=lambda _eid: object()))
    for key, (_place, _class, domains) in WANT.items():
        try:
            services.SERVICE_SCHEMA_ASSIGN_ENTITY({"key": key, "entity_id": ""})
        except Exception as err:  # noqa: BLE001 - any refusal is the departure
            bad.append(f"assign_entity schema refuses {key}: {err!r}")
        call = SimpleNamespace(data={"key": key, "entity_id": "climate.not_a_reading"})
        try:
            asyncio.run(services.handle_assign_entity(hass, call))
            bad.append(f"assign_entity accepted a climate entity for {key}")
        except Exception as err:  # noqa: BLE001 - the refusal's key is the check
            if getattr(err, "translation_key", None) != "assign_entity_wrong_domain":
                bad.append(f"assign_entity refused {key} for another reason: {err!r}")
        widget = pickers.get(key)
        offered = widget.config["filter"][0]["domain"] if widget is not None else None
        if offered is None or sorted(offered) != sorted(domains):
            bad.append(f"the {key} picker offers {offered}")
    return bad


def matrix() -> int:
    from heatpump_optimizer import const, topology

    cells = list(itertools.product(
        (False, True), (const.TWO_ZONE_MODE_OFF, const.TWO_ZONE_MODE_ON), (False, True), (False, True)))
    bad: list[str] = []
    for cell in cells:
        cfg = _cfg(const, *cell)
        bare = topology.describe_setup(cfg)
        if {sl["key"] for sl in bare["slots"]} & set(WANT):
            bad.append(f"{cell}: an unassigned role is drawn")
        for key, (place, dclass, domains) in WANT.items():
            ent = f"{domains[0]}.p3_role"
            full = topology.describe_setup({**cfg, key: ent})
            got = [{k: sl[k] for k in ("place", "entity", "domains", "device_class")}
                   for sl in full["slots"] if sl["key"] == key]
            shown = place != "dhw_tank" or cell[3]
            want = [{"place": place, "entity": ent, "domains": list(domains), "device_class": dclass}]
            if got != (want if shown else []):
                bad.append(f"{cell}: {key} drew {got}, shown={shown}")
            if {**full, "slots": [sl for sl in full["slots"] if sl["key"] != key]} != bare:
                bad.append(f"{cell}: assigning {key} moved more than its slot")
    every = {const.CONF_DHW_ENABLED: True, **{k: f"{w[2][0]}.p3_{i}" for i, (k, w) in enumerate(WANT.items())}}
    en = {sl["key"]: sl["label"] for sl in topology.describe_setup(every)["slots"] if sl["key"] in WANT}
    if set(en) != set(WANT):
        bad.append(f"labelled only {sorted(en)}")
    untranslated = [f"{lg}/{sl['key']}" for lg in topology._TRANSLATIONS
                    for sl in topology.describe_setup(every, lg)["slots"]
                    if sl["key"] in WANT and sl["label"] == en.get(sl["key"])]
    surface_bad = surfaces()
    for line in bad + [f"untranslated {u}" for u in untranslated] + surface_bad:
        print("BAD", line)
    print(f"RESULT p3_cells={len(cells)} p3_roles={len(WANT)} p3_bad={len(bad)} "
          f"p3_untranslated={len(untranslated)} p3_surfaces_bad={len(surface_bad)}")
    return 1 if bad or untranslated or surface_bad else 0


_DUMP = r"""
import itertools, json, sys
sys.path[:0] = sys.argv[1].split(":")
from heatpump_optimizer import const, mixing_valve, topology
extra = json.loads(sys.argv[2])
for hyb, tz, wood, dhw, vm, buf, emit, lang in itertools.product(
        (False, True), (const.TWO_ZONE_MODE_OFF, const.TWO_ZONE_MODE_ON), (False, True), (False, True),
        tuple(mixing_valve.SELECTABLE_MODES), (0, 500), ("floor", "radiators"),
        ("en", "sv", "de", "fi", "nb", "da")):
    cfg = {const.CONF_HYBRID_SOURCE_ENABLED: hyb, const.CONF_TWO_ZONE_MODE: tz,
           const.CONF_WOOD_FURNACE_ENABLED: wood, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wt" if wood else None,
           const.CONF_DHW_ENABLED: dhw, const.CONF_MIXING_VALVE_MODE: vm, const.CONF_BUFFER_TANK_VOLUME: buf,
           const.CONF_LOWER_EMITTER: emit, const.CONF_INDOOR_TEMP_ENTITY: "sensor.in",
           const.CONF_DHW_TEMP_ENTITY: "sensor.dhw", **extra}
    d = topology.describe_setup(cfg, lang)
    print(json.dumps([d, topology.render_text_summary(d)], sort_keys=True, default=str))
"""


def null_control(base: Path, extra: str) -> int:
    here = Path(__file__).resolve().parents[3]
    dumps = []
    for tree in (here, base.resolve()):
        path = f"{tree}/tests/hastub:{tree}/custom_components"
        out = subprocess.run([sys.executable, "-I", "-c", _DUMP, path, extra],
                             capture_output=True, text=True, check=True, env={**os.environ}).stdout
        dumps.append(out)
    n = dumps[0].count("\n")
    print(f"RESULT null_cells={n} null_identical={int(n > 0 and dumps[0] == dumps[1])}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--null-base", type=Path)
    ap.add_argument("--null-extra", default="{}")
    args = ap.parse_args()
    if args.null_base:
        return null_control(args.null_base, args.null_extra)
    return matrix()


if __name__ == "__main__":
    sys.exit(main())
