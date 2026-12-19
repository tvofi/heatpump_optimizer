#!/usr/bin/env python3
"""g4_docs-examples -- D10 gold rule `docs-examples`: every blueprint reference resolves.

Metric: over blueprints/automation/*.yaml (parsed with a loader that accepts !input), count
  yaml_invalid           blueprints that fail to parse or lack blueprint/trigger/action
  unresolved_services    heatpump_optimizer.<svc> calls whose service the production
                         services.async_register_services does not register (driven), or whose
                         data keys are not services.yaml fields of that service
  bad_select_options     set_mode mode options (input selector options + literal data) that the
                         production SERVICE_SCHEMA_SET_MODE refuses
  unresolved_entities    *.heat_pump_optimizer_* default entity ids no production entity gets
                         (ids built by entity.HeatPumpOptimizerEntity._pin_identity for every
                         strings.json entity key on its platform)
  unresolved_events      event_type triggers not among notifier.EVENT_DATA's events, plus
                         trigger.event.data.<k> reads in a branch whose event does not fire <k>
  unresolved_attributes  attributes read off a default entity that its platform module never names
Count key: the service names / entity ids / event keys the production code delivers.
Command: cd <export root> && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g4_docs-examples.py [--perturb]
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: all six counts 0. Exact.
Machine: shared linux sandbox; counts only.
Perturbation: --perturb removes "floor_c" from notifier.EVENT_DATA[comfort_at_risk] and renames the
production translation key cost_power_headroom in memory -> unresolved_events +1, unresolved_entities +1.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast
import glob as _glob
import json
import re
import sys
import time
from unittest import mock

PERTURB = "--perturb" in sys.argv
sys.path.insert(0, ".")
PKG = "custom_components/heatpump_optimizer"
import yaml  # noqa: E402
import voluptuous as vol  # noqa: E402
from custom_components.heatpump_optimizer import services as svc_mod, notifier  # noqa: E402
from custom_components.heatpump_optimizer.entity import HeatPumpOptimizerEntity  # noqa: E402


class _L(yaml.SafeLoader):
    pass


_L.add_constructor("!input", lambda loader, node: {"__input__": loader.construct_scalar(node)})

# services the production registers
registered = []


class _S:
    def async_register(self, d, s, *a, **k):
        registered.append(s)


class _H:
    services = _S()


with mock.patch.object(svc_mod, "async_register_admin_service", lambda h, d, s, *a, **k: registered.append(s)):
    svc_mod.async_register_services(_H())
yaml_svcs = yaml.safe_load(open(f"{PKG}/services.yaml"))

# production entity ids
ent = json.load(open(f"{PKG}/strings.json"))["entity"]
event_data = {k: set(v) for k, v in notifier.EVENT_DATA.items()}
if PERTURB:
    event_data[notifier.EVENT_COMFORT_AT_RISK].discard("floor_c")
    ent["sensor"] = {("cost_power_headroom_x" if k == "cost_power_headroom" else k): v for k, v in ent["sensor"].items()}
ids = {}


class _E:
    pass


for plat, keys in ent.items():
    for k in keys:
        o = _E()
        o._platform_domain = plat
        o._attr_translation_key = k
        HeatPumpOptimizerEntity._pin_identity(o, mock.Mock(entry_id="e"), k)
        ids[o.entity_id] = plat
plat_literals = {}
for plat in ent:
    plat_literals[plat] = {n.value for n in ast.walk(ast.parse(open(f"{PKG}/{plat}.py").read()))
                           if isinstance(n, ast.Constant) and isinstance(n.value, str)}


def walk(x, path=()):
    yield path, x
    if isinstance(x, dict):
        for k, v in x.items():
            yield from walk(v, path + (k,))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from walk(v, path + (i,))


invalid, bad_svc, bad_opt, bad_ent, bad_evt, bad_attr = [], [], [], [], [], []
n_refs = 0
for bp in sorted(_glob.glob("blueprints/automation/*.yaml")):
    name = os.path.basename(bp)
    try:
        doc = yaml.load(open(bp), Loader=_L)
        assert isinstance(doc.get("blueprint"), dict) and (doc.get("trigger") or doc.get("triggers")) \
            and (doc.get("action") or doc.get("actions"))
    except Exception as e:  # noqa: BLE001
        invalid.append(f"{name}: {e}")
        continue
    inputs = doc["blueprint"].get("input", {})
    # default entity ids
    defaults = {}
    for iname, spec in inputs.items():
        d = spec.get("default") if isinstance(spec, dict) else None
        if isinstance(d, str) and ".heat_pump_optimizer_" in d:
            n_refs += 1
            defaults[iname] = d
            if d not in ids:
                bad_ent.append(f"{name}: input {iname} default {d}")
    # service calls
    for p, node in walk(doc):
        if isinstance(node, dict):
            target = node.get("service") or node.get("action")
            if isinstance(target, str) and target.startswith("heatpump_optimizer."):
                n_refs += 1
                svc = target.split(".", 1)[1]
                if svc not in registered:
                    bad_svc.append(f"{name}: {target} not registered")
                    continue
                fields = set((yaml_svcs.get(svc) or {}).get("fields") or {})
                for k, v in (node.get("data") or {}).items():
                    if k not in fields:
                        bad_svc.append(f"{name}: {target} data key {k} not a field")
                    if svc == "set_mode" and k == "mode":
                        opts = [v] if isinstance(v, str) else \
                            inputs.get(v["__input__"], {}).get("selector", {}).get("select", {}).get("options", []) + \
                            [inputs.get(v["__input__"], {}).get("default")]
                        for o in opts:
                            try:
                                svc_mod.SERVICE_SCHEMA_SET_MODE({"mode": o})
                            except vol.Invalid:
                                bad_opt.append(f"{name}: set_mode mode {o!r} refused")
    # events
    triggers = doc.get("trigger") or doc.get("triggers") or []
    for t in triggers:
        if t.get("platform") == "event" or t.get("trigger") == "event":
            n_refs += 1
            if t["event_type"] not in event_data:
                bad_evt.append(f"{name}: event {t['event_type']} never fired")
    text = open(bp).read()
    branches = re.split(r"event_type == '", text)
    for chunk in branches[1:]:
        ev = chunk.split("'", 1)[0]
        for k in set(re.findall(r"trigger\.event\.data\.(\w+)|data\.(\w+)", chunk)):
            key = k[0] or k[1]
            if key in ("get",):
                continue
            n_refs += 1
            if key not in event_data.get(ev, set()):
                bad_evt.append(f"{name}: branch {ev} reads data.{key} the event does not fire")
    # attributes read off defaults
    for attr in set(re.findall(r"attribute: (\w+)|state_attr\(\w+, '(\w+)'\)|attributes\.get\('(\w+)'\)", text)):
        a = next(x for x in attr if x)
        n_refs += 1
        plats = {ids.get(d) for d in defaults.values()} - {None}
        if not any(a in plat_literals[pl] for pl in plats):
            bad_attr.append(f"{name}: attribute {a} not named by {sorted(plats)}")

print(f"# baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 perturb={PERTURB}")
for lst, tag in ((invalid, "INVALID"), (bad_svc, "SERVICE"), (bad_opt, "OPTION"), (bad_ent, "ENTITY"),
                 (bad_evt, "EVENT"), (bad_attr, "ATTRIBUTE")):
    for x in lst:
        print(tag, x)
print(f"RESULT blueprints={len(_glob.glob('blueprints/automation/*.yaml'))}")
print(f"RESULT references_checked={n_refs}")
print(f"RESULT yaml_invalid={len(invalid)}")
print(f"RESULT unresolved_services={len(bad_svc)}")
print(f"RESULT bad_select_options={len(bad_opt)}")
print(f"RESULT unresolved_entities={len(bad_ent)}")
print(f"RESULT unresolved_events={len(bad_evt)}")
print(f"RESULT unresolved_attributes={len(bad_attr)}")
print(f"RESULT thread_factor={time.process_time() / (time.thread_time() or 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")))
except Exception:
    print("RESULT swapins=na")
