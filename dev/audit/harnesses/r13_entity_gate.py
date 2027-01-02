#!/usr/bin/env python3
"""An input added in Options and a reload's stamp, asked of the real registry, sensors and card.

WHAT IT ANSWERS. Two round-13 findings whose own harnesses model the piece the fix
moves, so they read the same at both ends. ``m4_defaults.py`` (#5128) keeps its own
registry dictionary; here the platforms set up over Home Assistant's registry (the
stub's) as a first set-up left it. ``m8_card.mjs`` (#5400) hands the card a
last-optimization state without attributes; here the card reads what the real sensor
publishes.

METRICS. ``left_off``: sensors whose input was added in Options, answering with a value
and still disabled by the integration. ``stale_verdicts_disagreeing``: of 20 pairs of a
reload time and a plan age at a 60-minute interval, those the card's ``planAge`` and
the coordinator's limit judge differently.

NULL CONTROL: ``--null`` adds no input and moves no stamp: both read 0 at either end.

Run from the tree's root: PYTHONPATH=tests/hastub:tests python3 dev/audit/harnesses/r13_entity_gate.py [--null]
Expected: 0 and 0; at 4989674191b5, before the fix, 9 and 7 (0 and 0 with ``--null``).
"""
from __future__ import annotations

import asyncio
import importlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

for _pool in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pool, "1")

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.helpers import entity_registry as er  # noqa: E402

from heatpump_optimizer import coordinator as cm  # noqa: E402
from heatpump_optimizer.sensor import LastOptimizationSensor  # noqa: E402

T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
BASE = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", "dhw_tank_volume": 180.0,
        "optimization_interval": 60}
LATER = {"mixing_valve_mode": "manual", "mixing_valve_target": 22.0, "ecl110_displace_set_topic": "a/set",
         "ecl110_state_topic": "a/state", "lower_floor_temp_entity": "sensor.lower", "floor_return_temp_entity": "sensor.floor",
         "dhw_temp_entity": "sensor.tank", "buffer_tank_temp_entity": "sensor.buffer"}
STATES = {"sensor.indoor": "21.4", "sensor.outdoor": "-3.0", "sensor.lower": "22.1", "sensor.floor": "27.5",
          "sensor.tank": "51.0", "sensor.buffer": "37.0"}


def house(config):
    """A real coordinator over ``config`` with one input cycle read."""
    hass = FakeHass()
    for entity_id, value in STATES.items():
        hass.states.set(entity_id, FakeState(value, unit="°C"))
    entry = FakeEntry(data=config)
    coord = entry.runtime_data = cm.HeatPumpOptimizerCoordinator(hass, entry)
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    return coord


def sensors(coord):
    added = []
    asyncio.run(importlib.import_module("heatpump_optimizer.sensor").async_setup_entry(coord.hass, coord.entry, added.extend))
    for entity in added:
        entity.hass = coord.hass
    return added


def left_off(later):
    """The sensors still off after the set-up that follows the options save."""
    coord = house({**BASE, **later})
    registry = er.async_get(coord.hass)
    first = house(BASE)
    for entity in sensors(first):
        key = entity._attr_unique_id.removeprefix(first.entry.entry_id)
        on = getattr(entity, "entity_registry_enabled_default", getattr(entity, "_attr_entity_registry_enabled_default", True))
        registry.add(entity.entity_id, unique_id=coord.entry.entry_id + key, platform="heatpump_optimizer",
                     disabled_by=None if on else "integration")
    return sorted(e._key for e in sensors(coord)
                  if getattr(e, "entity_registry_enabled_default", False) and e.available and e.native_value is not None
                  and registry.entities[e.entity_id].disabled_by == "integration")


CARD = """
import fs from "fs"; import path from "path"; import vm from "vm"; import { pathToFileURL } from "url";
const rig = await import(pathToFileURL(path.resolve("tests/card_rig.mjs")).href);
const env = rig.makeCardContext(); rig.loadCard(env.ctx, fs.readFileSync(rig.CARD_PATH, "utf8"));
const planAge = vm.runInContext("planAge", env.ctx), M = 60000, { t0, attributes, limit, reloads } = JSON.parse(process.argv[1]);
const at = Date.parse(t0), iso = (m) => new Date(at + m * M).toISOString(); let wrong = 0;
for (const reload of reloads) for (const age of [80, 100, 140, 170, 190]) {
  const plan = { statEntity: (s) => s === "_last_optimization" ? { state: iso(0), last_changed: iso(0), attributes }
    : { state: iso(60), last_changed: iso(reload), attributes: {} } };
  const a = planAge(plan, at + age * M), card = a.stale === undefined ? a.minutes > a.limit : a.stale;
  if (card !== age > limit) wrong++;
}
console.log(wrong); process.exit(0);
"""


def card_disagrees(reloads):
    """Of the 20 pairs, those where the card's verdict is not the coordinator's."""
    coord = house(BASE)
    last = LastOptimizationSensor(coord, coord.entry)
    probe = {"t0": T0.isoformat(), "attributes": getattr(last, "extra_state_attributes", None) or {},
             "limit": cm.plan_stale_limit_minutes(coord.effective_config), "reloads": reloads}
    out = subprocess.run(["node", "--input-type=module", "-e", CARD, json.dumps(probe)], capture_output=True, text=True, check=True)
    return int(out.stdout.strip().splitlines()[-1])


def main() -> int:
    null = "--null" in sys.argv
    off = left_off({} if null else LATER)
    wrong = card_disagrees([0, 0, 0, 0] if null else [0, 10, 30, 50])
    print(f"RESULT left_off={len(off)} sensors {off}")
    print(f"RESULT stale_verdicts_disagreeing={wrong} of 20")
    return 1 if off or wrong else 0


if __name__ == "__main__":
    sys.exit(main())
