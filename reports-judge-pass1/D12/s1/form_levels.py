#!/usr/bin/env python3
"""D12.M1 ledger witnesses for the levels that reach the coordinator only through the options form.

Metric (one line): a house's check passes when the options page saves and one coordinator refresh and every platform raise nothing; its detail
is the digest of the solver's inputs, every published value and every service call, so it moves with a level that reaches one of them.
Run (repository root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/form_levels.py
Read by: python3 -I tools/audit/product_reads.py generality --ledger dev/audit/rounds/round13/D12/s1/generality.tsv --repo . --jobs 1
Hooks: config_flow:HeatPumpOptimizerOptionsFlow.async_step_building_preset (era, structure, foundation: the page is opened on the stored entry and
posted back exactly as rendered, so its derived building is what the coordinator reads); coordinator:HeatPumpOptimizerCoordinator._solve_record.
CONF_PV_FORECAST_ENTITIES: product_reads.py writes the slot as a bare string; the form's field is a list, so the entry is given the one-item list the
form would store, and the mapped sensor has a live forecast like every mapped slot of plant_cycle.py.
Perturbation: product_reads.py switches one level of one house; HPO_NO_FORM=1 leaves the page unposted and the building levels stop moving.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Expected: 6 of 6 checks pass. Machine: cloud container, 4 vCPU, Linux 6.18. Counts only; tolerance 0.
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asyncio, json  # noqa: E401
from pathlib import Path
import plant_cycle as pc  # first: it sets the paths
import level_witness as lw
from harness import FakeEntry, FakeHass, Results
from heatpump_optimizer import config_flow, const, presets

FAULTS = []


def rendered(schema):
    """Every field of a page as the browser posts it: its default, else its suggested value; sections flattened."""
    out = {}
    for marker, widget in (getattr(schema, "schema", schema) or {}).items():
        inner = getattr(widget, "schema", None)
        if isinstance(getattr(inner, "schema", inner), dict):
            out.update(rendered(inner))
            continue
        try:
            v = marker.default()
        except Exception:  # noqa: BLE001  a field with no default
            v = (getattr(marker, "description", None) or {}).get("suggested_value")
        if v is not None:
            out[str(getattr(marker, "schema", marker))] = v
    return out


async def post_building(entry):
    hass = FakeHass()
    hass.config_entries.entries.append(entry)
    flow = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    flow.hass = hass
    page = await flow.async_step_building_preset(None)
    answers = rendered(page["data_schema"])
    back = await flow.async_step_building_preset(answers)
    if back.get("errors") or const.CONF_HOUSE_THERMAL_MASS not in entry.options:
        FAULTS.append(f"page not saved: {back.get('errors')} {sorted(answers)}")


def through_form(*a, **k):
    """plant_cycle's entry, with what the options form does to it before the coordinator is built on it."""
    entry = FakeEntry(*a, **k)
    pv = entry.data.get(const.CONF_PV_FORECAST_ENTITIES)
    if isinstance(pv, str):
        entry.data[const.CONF_PV_FORECAST_ENTITIES] = [pv]
    if entry.data.get(const.CONF_BUILDING_PRESET_ENABLED) and not os.environ.get("HPO_NO_FORM"):
        asyncio.run(post_building(entry))
    return entry


def houses():
    base = next(h for h in json.loads((Path(__file__).parent / "witness_houses.json").read_text()) if not h.get("solve"))
    # The matrix stores emitter kinds with no emitter answer beside them, which the page never does and refuses by name; the house goes without.
    plain = {k: v for k, v in base["config"].items() if "emitter" not in k}
    eras, structs, founds = list(presets.ERAS), list(presets.STRUCTURES), list(presets.FOUNDATIONS)
    for i, era in enumerate(eras):
        yield f"building_{i}", {**plain, const.CONF_BUILDING_PRESET_ENABLED: True, const.CONF_BUILDING_ERA: era,
                                const.CONF_BUILDING_STRUCTURE: structs[i % len(structs)], const.CONF_BUILDING_FOUNDATION: founds[i % len(founds)]}, base["row"]
    cfg = {k: v for k, v in base["config"].items() if k != const.CONF_PV_FORECAST_ENTITIES}
    yield "pv_no_forecast", {**cfg, const.CONF_PV_ENABLED: True, const.CONF_BUILDING_PRESET_ENABLED: False}, base["row"]


def main():
    lw.arm_capture()
    pc.FakeEntry = through_form
    R = Results("D12-s1 levels through the options form")
    for name, cfg, row in houses():
        FAULTS.clear()
        ok, detail = lw.shot({"config": cfg, "row": row})
        R.check(name, ok and not FAULTS, f"{detail} form={FAULTS}")
        print(f"cell {name} era={cfg.get(const.CONF_BUILDING_ERA)} structure={cfg.get(const.CONF_BUILDING_STRUCTURE)} "
              f"foundation={cfg.get(const.CONF_BUILDING_FOUNDATION)} ok={ok and not FAULTS} {detail} {FAULTS}", flush=True)
    return R.close("FORM LEVELS")


if __name__ == "__main__":
    sys.exit(main())
