"""D12.M1 surfaces: the five automation blueprints against a REAL Home Assistant and the entities the integration creates there.

Metric (one line): blueprint_faults = blueprints the core refuses, or whose default entity, event type, service or event field the integration lacks.
Run from the repository root with a venv of a real core (see realcore_setup.py):  <venv>/bin/python dev/audit/rounds/round13/D12/s1/blueprint_cells.py
Hooks: homeassistant.components.blueprint.models.Blueprint; the entity ids are those realcore_setup.py's rich plant registers.
Perturbation: HPO_RENAME=1 renames the default entity ids in memory: blueprint_faults must rise.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Expected 0 of 5 on both cores; 4 of 5 under HPO_RENAME. Machine: cloud container, 4 vCPU, Linux 6.18. Counts only.
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asyncio, re, tempfile  # noqa: E401
from pathlib import Path
import realcore_setup as rc
from homeassistant.components.blueprint import models
from homeassistant.const import __version__
from homeassistant.util import yaml as hy


def registered():
    from homeassistant.helpers import entity_registry as er
    ids, orig = set(), rc.HomeAssistant.async_stop

    async def stop(self, *a, **k):
        ids.update(er.async_get(self).entities.keys())
        return await orig(self, *a, **k)
    rc.HomeAssistant.async_stop = stop
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "custom_components").symlink_to(Path("custom_components").resolve())
        asyncio.run(rc.plant_run("rich", d))
    return ids


def main():
    ids = registered()
    src = "\n".join(p.read_text() for p in Path("custom_components/heatpump_optimizer").glob("[!.]*.py"))
    services = hy.load_yaml("custom_components/heatpump_optimizer/services.yaml")
    faults = 0
    for p in sorted(Path("blueprints/automation").glob("*.yaml")):
        bad, text = [], p.read_text()
        if os.environ.get("HPO_RENAME"):
            text = text.replace("sensor.heat_pump_optimizer_", "sensor.renamed_")
        try:
            kw = {}
            if "schema" in models.Blueprint.__init__.__code__.co_varnames:
                from homeassistant.components.automation.config import AUTOMATION_BLUEPRINT_SCHEMA
                kw["schema"] = AUTOMATION_BLUEPRINT_SCHEMA
            bp = models.Blueprint(hy.parse_yaml(text), expected_domain="automation", path=p.name, **kw)
            if e := bp.validate():
                bad.append(f"refused:{e}")
        except Exception as e:  # noqa: BLE001
            bad.append(f"raise:{type(e).__name__}:{str(e)[:150]}")
        bad += [f"entity:{e}" for e in sorted(set(re.findall(r"default: ((?:sensor|binary_sensor|switch|climate|button)\.[a-z0-9_]+)", text))) if e not in ids]
        bad += [f"event:{e}" for e in sorted(set(re.findall(r"event_type: (\S+)", text))) if e not in src and e.removeprefix("heatpump_optimizer_") not in src]
        bad += [f"service:{s}" for s in sorted(set(re.findall(r"heatpump_optimizer\.([a-z_]+)$", text, re.M))) if s not in services]
        bad += [f"field:{k}" for k in sorted(set(re.findall(r"\bdata\.([a-z_0-9]+)", text))) if f'"{k}"' not in src]
        bad += [f"attribute:{k}" for k in sorted(set(re.findall(r"attribute: ([a-z_0-9]+)", text)) | set(re.findall(r"state_attr\([^,]+, *'([a-z_0-9]+)'", text))) if f'"{k}"' not in src]
        faults += bool(bad)
        print(p.name, bad or "ok", flush=True)
    print(f"RESULT ha_version={__version__}\nRESULT registered_entities={len(ids)} count\nRESULT blueprint_faults={faults} of 5")


if __name__ == "__main__":
    main()
