#!/usr/bin/env python3
"""D4-k2 cell C1: every input of every blueprints/automation/*.yaml against
D4-criteria I3, and every reference a blueprint makes into the integration.

Metric (one line each, all counts):
  inputs_total               inputs over all blueprint files
  inputs_missing_name/description   inputs without a non-empty name / description
  inputs_no_default_safe     inputs with no default although one is safe
                             (rule: an input whose selector targets an entity /
                             value the integration itself creates or defines)
  entity_default_unknown     entity-selector defaults that are not an entity_id the
                             real async_setup_entry registers (key: entity.entity_id
                             as set by entity._pin_identity on the real coordinator)
  entity_default_domain_mismatch  default whose domain differs from the selector domain
  integration_entity_selectors_unfiltered  entity selectors whose default is an
                             integration entity but which carry no
                             integration: heatpump_optimizer filter (key: the
                             selector dict as parsed from the YAML; the picker then
                             lists every entity of the domain)
  attr_refs_unknown          attributes a blueprint reads (trigger attribute:, state_attr)
                             absent from the default entity's real extra_state_attributes
  event_types_unknown        trigger event_type not in notifier.EVENT_DATA
  event_data_keys_unknown    data.<key> read in a branch not in that event's EVENT_DATA
  service_unknown            heatpump_optimizer.<svc> not in services.yaml
  select_options_mismatch    blueprint select options != the service field's options
  inputs_in_sections         inputs grouped in an HA input section (collapsible group)

Run (from the repository root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/C/blueprints.py [--bp-dir DIR]
--bp-dir lets a perturbation run against a patched copy of blueprints/automation.
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared Linux sandbox.
Expected at baseline: see RESULT lines (counts are exact, tolerance 0).
Instrumented symbols: heatpump_optimizer.{sensor,binary_sensor,...}.async_setup_entry
(entity ids and extra_state_attributes), heatpump_optimizer.notifier.EVENT_DATA.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import asyncio
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import yaml  # noqa: E402

t_cpu0, t_thr0 = time.process_time(), time.thread_time()

ap = argparse.ArgumentParser()
ap.add_argument("--bp-dir", default="blueprints/automation")
ap.add_argument("--verbose", action="store_true")
args = ap.parse_args()


class _Input(str):
    pass


class _Loader(yaml.SafeLoader):
    pass


_Loader.add_constructor("!input", lambda l, n: _Input(l.construct_scalar(n)))


# ---- the integration's real entity set --------------------------------------
def real_entities():
    import golden
    from harness import FakeEntry, FakeHass
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import const
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    import importlib

    cfg = dict(golden.coordinator_scenarios()["coord_all_features"])
    cfg.update({"wood_furnace_enabled": True, "main_fuse_amps": 20})
    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE
    dt_util.freeze(golden.START)
    try:
        hass = FakeHass()
        entry = FakeEntry(data=cfg)
        coord = HeatPumpOptimizerCoordinator(hass, entry)
        coord.data = coord._build_data_dict()
        entry.runtime_data = coord
        ents = {}
        for plat in __import__("heatpump_optimizer").PLATFORM_LIST:
            mod = importlib.import_module(f"heatpump_optimizer.{plat}")
            added = []

            def add(es, *_a, **_k):
                for e in es:
                    e.hass = hass
                added.extend(es)
            asyncio.run(mod.async_setup_entry(hass, entry, add))
            for e in added:
                try:
                    attrs = e.extra_state_attributes or {}
                except Exception as exc:  # noqa: BLE001
                    attrs = {"<error>": repr(exc)}
                ents[e.entity_id] = {"attrs": set(attrs), "uid": getattr(e, "_attr_unique_id", None),
                                     "tk": getattr(e, "_attr_translation_key", None)}
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved
    return ents


ENTS = real_entities()
from heatpump_optimizer.notifier import EVENT_DATA  # noqa: E402

services = yaml.safe_load(Path("custom_components/heatpump_optimizer/services.yaml").read_text())

counts = {k: 0 for k in (
    "inputs_total", "inputs_missing_name", "inputs_missing_description",
    "inputs_no_default_safe", "entity_default_unknown",
    "entity_default_domain_mismatch", "integration_entity_selectors_unfiltered",
    "attr_refs_unknown", "event_types_unknown", "event_data_keys_unknown",
    "service_unknown", "select_options_mismatch", "inputs_in_sections",
    "number_inputs_without_unit")}
detail: list[str] = []


def flag(key, msg):
    counts[key] += 1
    detail.append(f"{key}: {msg}")


def iter_inputs(inp):
    """Yield (name, spec, in_section) over plain inputs and HA input sections."""
    for k, v in (inp or {}).items():
        if isinstance(v, dict) and "input" in v and "selector" not in v:
            for k2, v2 in (v["input"] or {}).items():
                yield k2, v2, True
        else:
            yield k, v, False


bp_files = sorted(Path(args.bp_dir).glob("*.yaml"))
per_bp = {}
for f in bp_files:
    doc = yaml.load(f.read_text(), Loader=_Loader)
    bp = doc["blueprint"]
    inputs = dict((k, (v, s)) for k, v, s in iter_inputs(bp.get("input")))
    per_bp[f.name] = len(inputs)
    defaults = {}
    for name, (spec, in_sec) in inputs.items():
        counts["inputs_total"] += 1
        if in_sec:
            counts["inputs_in_sections"] += 1
        if not str(spec.get("name") or "").strip():
            flag("inputs_missing_name", f"{f.name}:{name}")
        if not str(spec.get("description") or "").strip():
            flag("inputs_missing_description", f"{f.name}:{name}")
        sel = spec.get("selector") or {}
        stype = next(iter(sel), None)
        sconf = sel.get(stype) or {}
        dflt = spec.get("default")
        defaults[name] = dflt
        if stype == "number" and "unit_of_measurement" not in sconf:
            flag("number_inputs_without_unit", f"{f.name}:{name}")
        if stype == "entity":
            filt = sconf.get("filter")
            filt = filt if isinstance(filt, dict) else (filt[0] if isinstance(filt, list) and filt else {})
            dom = sconf.get("domain") or filt.get("domain")
            integ = sconf.get("integration") or filt.get("integration")
            if dflt is None:
                # Safe default exists only when an integration entity is meant.
                if integ == "heatpump_optimizer":
                    flag("inputs_no_default_safe", f"{f.name}:{name}")
                continue
            if dflt not in ENTS:
                flag("entity_default_unknown", f"{f.name}:{name}={dflt}")
            if dom and str(dflt).split(".")[0] != dom:
                flag("entity_default_domain_mismatch", f"{f.name}:{name}={dflt} vs {dom}")
            if dflt in ENTS and integ != "heatpump_optimizer":
                flag("integration_entity_selectors_unfiltered", f"{f.name}:{name} (domain={dom}, no integration filter)")
        elif dflt is None and stype not in ("device",):
            # number/text/boolean/time/select with no default: always safe to give one
            flag("inputs_no_default_safe", f"{f.name}:{name} ({stype})")

    text = f.read_text()
    # attributes read: trigger attribute: X on !input <ent>, and state_attr(var, 'X')
    for trig in doc.get("trigger") or doc.get("triggers") or []:
        if "attribute" in trig and isinstance(trig.get("entity_id"), _Input):
            ent = defaults.get(str(trig["entity_id"]))
            if ent in ENTS and trig["attribute"] not in ENTS[ent]["attrs"]:
                flag("attr_refs_unknown", f"{f.name}: {ent}.{trig['attribute']}")
        if trig.get("platform", trig.get("trigger")) == "event":
            if trig["event_type"] not in EVENT_DATA:
                flag("event_types_unknown", f"{f.name}: {trig['event_type']}")
    variables = doc.get("variables") or {}
    for var, attr in set(re.findall(r"state_attr\((\w+),\s*'(\w+)'\)", text)):
        src = variables.get(var)
        ent = defaults.get(str(src)) if isinstance(src, _Input) else None
        if ent in ENTS and attr not in ENTS[ent]["attrs"]:
            flag("attr_refs_unknown", f"{f.name}: {ent}.{attr}")
    for attr in set(re.findall(r"attributes\.get\('(\w+)'\)", text)):
        trig_ents = [defaults.get(str(t.get("entity_id"))) for t in (doc.get("trigger") or [])
                     if isinstance(t.get("entity_id"), _Input)]
        for ent in {e for e in trig_ents if e in ENTS}:
            if attr not in ENTS[ent]["attrs"]:
                flag("attr_refs_unknown", f"{f.name}: {ent}.{attr}")
    # event data keys per choose branch
    def walk(o):
        if isinstance(o, dict):
            if "conditions" in o and "sequence" in o:
                conds = " ".join(map(str, o["conditions"]))
                m = re.search(r"event_type == '(\w+)'", conds)
                if m and m.group(1) in EVENT_DATA:
                    body = yaml.safe_dump(o["sequence"], default_flow_style=False) if False else str(o["sequence"])
                    for key in set(re.findall(r"\bdata\.(\w+)", body)):
                        if key not in EVENT_DATA[m.group(1)]:
                            flag("event_data_keys_unknown", f"{f.name}: {m.group(1)}.{key}")
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(doc.get("action") or doc.get("actions"))
    # services
    for svc in set(re.findall(r"heatpump_optimizer\.(\w+)", text)):
        if svc not in services:
            flag("service_unknown", f"{f.name}: {svc}")
            continue
        for fname, fspec in (services[svc].get("fields") or {}).items():
            sopts = ((fspec.get("selector") or {}).get("select") or {}).get("options")
            if not sopts:
                continue
            for name, (spec, _s) in inputs.items():
                bsel = (spec.get("selector") or {}).get("select")
                if bsel and f"!input {name}" in text and fname in text:
                    if list(map(str, bsel.get("options"))) != list(map(str, sopts)):
                        flag("select_options_mismatch", f"{f.name}:{name} vs {svc}.{fname}")

for name, n in per_bp.items():
    print(f"RESULT inputs[{name}]={n} inputs")
for line in detail:
    print("DETAIL", line)
print(f"RESULT integration_entities_registered={len(ENTS)} entities")
# What an entity picker filtered to integration: heatpump_optimizer, domain: sensor
# offers (the card editor's plan-sensor pickers), and how many carry plan_kind.
print(f"RESULT integration_sensor_entities={sum(1 for e in ENTS if e.startswith('sensor.'))} entities")
print(f"RESULT integration_sensors_with_plan_kind={sum(1 for e, v in ENTS.items() if e.startswith('sensor.') and 'plan_kind' in v['attrs'])} entities")
for k, v in counts.items():
    print(f"RESULT {k}={v} count")
cpu, thr = time.process_time() - t_cpu0, time.thread_time() - t_thr0
print(f"RESULT thread_factor={cpu / thr if thr else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    sw = [l for l in open("/proc/vmstat") if l.startswith("pswpin")][0].split()[1]
except Exception:  # noqa: BLE001
    sw = "n/a"
print(f"RESULT swapins={sw}")
