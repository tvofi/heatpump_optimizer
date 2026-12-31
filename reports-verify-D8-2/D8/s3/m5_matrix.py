"""D8.M5: the D8 defaults/role matrix as a script that could be tests/entity_defaults.py: deterministic, no network, one RESULT per class.

metric: violations per class over every line of `tools/audit/enumerate.py d8-cells` (language x entity x name/state/attribute).
run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3/m5_matrix.py [--ledger FILE] [--perturb]
     --perturb: MeasuredPowerSensor ships enabled and one da name is removed, in memory; enabled_unanswered and name_unresolved rise
expected: every class 0 but default_follows_input_too_late=9; cells_examined=1152; exact.
baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; linux x86_64, 4 cpu. hooks: every platform's async_setup_entry.
"""
import socket, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import *  # noqa: F401,F403
import m4_defaults as M


def _no_net(*a, **k):
    raise AssertionError("network")


socket.create_connection = _no_net
C = const
EXTRA = {
    "hybrid": ({C.CONF_HYBRID_SOURCE_ENABLED: True}, {}),
    "duty observe": ({C.CONF_PUMP_DUTY_MODE: "observe"}, {}),
    "slab on both floors": ({C.CONF_TWO_ZONE_MODE: "on", C.CONF_UPPER_EMITTER: C.EMITTER_FLOOR, C.CONF_LOWER_EMITTER: C.EMITTER_FLOOR}, {}),
    "no hot water": ({"dhw_enabled": False, C.CONF_DHW_TANK_VOLUME: 0}, {}),
}
if "--perturb" in sys.argv:
    from heatpump_optimizer import sensor
    sensor.MeasuredPowerSensor._attr_entity_registry_enabled_default = True
    del TR["da"]["entity"]["sensor"]["measured_power"]["name"]
V = {k: [] for k in ("enabled_unanswered", "off_while_alive", "default_unstable", "name_unresolved", "state_not_an_option",
                     "attribute_not_published", "entity_never_built", "default_follows_input_too_late")}
first, options, attrs, built = {}, {}, {}, set()
houses = {**M.FEATURES, **EXTRA}
for name, (cfg, st) in houses.items():
    ents = M.house(cfg, st)
    again = {e._attr_unique_id: enabled(e) for _, e in M.house(cfg, st)}
    for plat, e in ents:
        k = (plat, e._attr_translation_key)
        built.add(k)
        on = enabled(e)
        if again[e._attr_unique_id] != on:
            V["default_unstable"].append((name, *k))
        ex = getattr(e, "extra_state_attributes", None) or {}
        attrs.setdefault(k, set()).update(ex)
        for a in ("preset_mode",):
            if hasattr(type(e), "preset_modes") or getattr(e, "_attr_preset_modes", None):
                attrs[k].add(a)
        options.setdefault(k, set()).update(getattr(e, "options", None) or getattr(e, "_attr_options", None) or ())
        if name == "none (control)":
            first[k] = on
            if on and not e.available and not ex.get("waiting_for"):
                V["enabled_unanswered"].append(k)
            if not on and e.available and M.value(e) is not None and k[1] != "upper_floor_temperature":
                V["off_while_alive"].append(k)
        elif on and k in first and not first[k]:
            V["default_follows_input_too_late"].append(k)
V["default_follows_input_too_late"] = sorted(set(V["default_follows_input_too_late"]))
cells = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d8-cells"], capture_output=True, text=True, check=True).stdout.splitlines()
ledger = []
for cell in cells:
    lang, ek, facet = cell.split(" ", 2)
    plat, key = ek.split(".", 1)
    k = (plat, key)
    body = TR[lang]["entity"].get(plat, {}).get(key, {})
    bad = None
    if k not in built:
        bad = "entity_never_built"
    elif facet == "name":
        bad = None if body.get("name") else "name_unresolved"
    elif facet.startswith("state="):
        s = facet[6:]
        bad = "name_unresolved" if not body.get("state", {}).get(s) else "state_not_an_option" if options[k] and s not in options[k] else None
        if not options[k]:
            bad = bad or "state_not_an_option"
    else:
        a = facet[5:].split(":state=")
        blk = body.get("state_attributes", {}).get(a[0])
        bad = "name_unresolved" if not blk or (len(a) > 1 and not blk.get("state", {}).get(a[1])) else "attribute_not_published" if a[0] not in attrs[k] else None
    if bad:
        V[bad].append(cell)
    ledger.append(f"{cell}\tdefault_on={first.get(k, 'conditional')}\t{bad or 'held'}")
if "--ledger" in sys.argv:
    Path(sys.argv[sys.argv.index("--ledger") + 1]).write_text("\n".join(ledger) + "\n")
print(f"RESULT houses={len(houses)} count")
print(f"RESULT entities_built={len(built)} count")
print(f"RESULT cells_examined={len(ledger)} count")
for k, v in V.items():
    print(f"RESULT {k}={len(v)} count {v[:9] if v else ''}")
footer()
