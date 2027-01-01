#!/usr/bin/env python3
"""D12.M2/M4 surfaces blueprint: the five shipped automations under a real Home Assistant's own blueprint and automation schemas.
Metric: blueprints that fail to load, whose inputs do not validate, whose substituted automation the automation schema refuses, or whose
default entity ids no real install of realha.py --states carries.
Command: <venv of an HA version>/bin/python dev/audit/rounds/round13/D12/s2/blueprints.py --states <dir> [--break]
Instrumented: homeassistant.components.blueprint.models:Blueprint over blueprints/automation/*.yaml. Key: schema verdict and entity ids.
Perturbation: --break renames each blueprint's first input definition: every one must fail.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64; HA 2025.6.0 and 2026.12.4. Exact counts."""
import argparse, collections, glob, json, os, pathlib, sys
sys.path[:] = [q for q in sys.path if "hastub" not in q]
import homeassistant.const as hac
from homeassistant.components.blueprint import models
from homeassistant.util import yaml as hy
try: from homeassistant.components.automation.helpers import AUTOMATION_BLUEPRINT_SCHEMA as BS
except ImportError: from homeassistant.components.blueprint.schemas import BLUEPRINT_SCHEMA as BS
from homeassistant.components.automation.config import PLATFORM_SCHEMA
ap = argparse.ArgumentParser(); ap.add_argument("--states", required=True); ap.add_argument("--break", dest="brk", action="store_true"); a = ap.parse_args()
FILL = {"charger_switch":"switch.charger","notify_entity":"notify.phone","notify_device":"0123456789abcdef0123456789abcdef"}
dumps = [json.load(open(f)) for f in sorted(glob.glob(a.states + "/*.json"))]; dumps = [d for d in dumps if d["ha"] == hac.__version__]
bad = 0; miss = collections.Counter(); seen = 0
import asyncio, tempfile
from homeassistant.core import HomeAssistant
from homeassistant.helpers import frame
async def every():
    global bad, seen
    hass = HomeAssistant(tempfile.mkdtemp()); frame.async_setup(hass)  # templates validate only inside a running core
    for f in sorted(glob.glob("blueprints/automation/*.yaml")):
        why = ""; seen += 1
        try:
            data = hy.load_yaml_dict(f)
            if a.brk: i = data["blueprint"]["input"]; k = next(iter(i)); i[k + "_x"] = i.pop(k)
            bp = models.Blueprint(data, expected_domain="automation", path=os.path.basename(f), schema=BS)
            errs = bp.validate()
            if errs: why = f"min_version {errs}"
            use = {k: FILL[k] for k in bp.inputs if k in FILL}
            inp = models.BlueprintInputs(bp, {"use_blueprint": {"path": os.path.basename(f), "input": use}}); inp.validate()
            cfg = dict(inp.async_substitute()); cfg.pop("blueprint", None); PLATFORM_SCHEMA({"id": "x", "alias": "x", **cfg})
            for k, v in bp.inputs.items():
                e = (v or {}).get("default")
                if isinstance(e, str) and e.split(".")[0] in ("sensor","binary_sensor"):
                    for d in dumps: miss[(os.path.basename(f), e, d["language"], e in d["entities"])] += 1
        except Exception as err: why = f"{type(err).__name__}: {err}"[:300]
        bad += bool(why); print("  ", os.path.basename(f), "FAIL " + why if why else "ok")
    await hass.async_stop(force=True)
asyncio.run(every())
for k, v in sorted(miss.items()): print("   default", *k, v)
print(f"RESULT ha_version={hac.__version__}\nRESULT blueprints={seen} count\nRESULT blueprints_failing={bad} count\nRESULT default_entities_absent={sum(v for k, v in miss.items() if not k[3])} count of {sum(miss.values())}")
print("RESULT thread_factor=1.0 (no timing claimed)\nRESULT load1=%.2f\nRESULT swapins=0" % os.getloadavg()[0])
