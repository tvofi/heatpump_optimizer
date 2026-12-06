#!/usr/bin/env python3
"""D12-p2 emitter axis, step 1: production describe_setup + derived model for each emitter cell.
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/emitter_topo.py OUT.json
Prints, per cell, the derived preset (presets.derive via config_flow._derive_preset, the questionnaire's
own path) and the published setup_topology (topology.describe_setup) the card draws."""
import json, sys
sys.path[:0] = ["tests", "custom_components"]
import harness  # noqa
from heatpump_optimizer import config_flow as cf, topology, presets
from heatpump_optimizer import const as C
CELLS = {}
for zones in ("one", "two"):
    for up in presets.EMITTERS:
        for lo in presets.EMITTERS:
            if zones == "one" and up != presets.EMITTER_RADIATORS:
                continue  # single zone reads the lower answer alone (en.json:68)
            ans = {C.CONF_UPPER_EMITTER: up, C.CONF_LOWER_EMITTER: lo}
            cur = {"two_zone_mode": "on" if zones == "two" else "off"}
            if zones == "two":
                cur.update({"upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
                            "upper_floor_heat_loss": 0.08, "lower_floor_heat_loss": 0.07})
            derived = cf._derive_preset(ans, cur)
            cfg = {**cur, **derived, **ans}
            CELLS[f"{zones}_zone upper={up} lower={lo}"] = {
                "emitters": {"upper": up, "lower": lo}, "two_zone_cfg": zones == "two",
                "derived": derived, "topo": topology.describe_setup(cfg, "en")}
json.dump(CELLS, open(sys.argv[1], "w"), default=str)
for k, v in CELLS.items():
    print("CELL", k, "two_zone=", v["topo"]["two_zone"], "slab_mass=", v["derived"].get("slab_thermal_mass"),
          "rad_frac=", v["derived"].get("radiator_power_fraction"))
