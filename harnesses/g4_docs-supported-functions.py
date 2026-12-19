#!/usr/bin/env python3
"""g4_docs-supported-functions -- D10 gold rule `docs-supported-functions`, every entity and service.

Metric: of the entities the integration creates (strings.json `entity.<platform>.<key>`
names whose key the platform module's code carries as a literal) and the services
`services.async_register_services` registers (driven against a recording hass), count
  undocumented_entities  entities whose English display name is neither the first cell
                         of a table row nor a **bold** term anywhere in README.md + docs/*.md
                         (i.e. never given a description, only possibly named in prose)
  undocumented_services  registered services with no "| `<service>` |" row in README.md
  services_yaml_vs_registered  symmetric difference of services.yaml keys and registered services
  readme_admin_claim_delta     |admin services registered - the count README states ("Ten")|
  readme_thermal_fields_delta  |services.yaml set_thermal_parameters fields less entry_id - README's "all 31 fields"|
Count key: the display name the production strings.json delivers for an entity key the
production platform module uses; the service name the production register call delivers.
Command: cd <export root> && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g4_docs-supported-functions.py [--perturb]
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: undocumented_entities=3
(sensor/switch hybrid_source, switch hybrid_manual), undocumented_services=0, others 0. Exact.
Machine: shared linux sandbox; counts only.
Perturbation: --perturb appends, in memory, a README table row describing
"Second Heat Source Manual Control" -> undocumented_entities 3 -> 2; and removes the
factory_reset README table row in memory -> undocumented_services 0 -> 1.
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
sys.path.insert(0, "tests/hastub")
PKG = "custom_components/heatpump_optimizer"
import yaml  # noqa: E402

docs = {p: open(p).read() for p in ["README.md"] + sorted(_glob.glob("docs/*.md"))}
if PERTURB:
    docs["README.md"] += "\n| Second Heat Source Manual Control | switch | Suspends the source's modelling |\n"
    docs["README.md"] = docs["README.md"].replace("| `factory_reset` |", "| factory reset |")
described = set()
for t in docs.values():
    for line in t.splitlines():
        m = re.match(r"\|\s*([^|]+?)\s*\|", line)
        if m:
            described.add(m.group(1).strip("*` ").lower())
    for m in re.finditer(r"\*\*([^*]+)\*\*", t):
        described.add(m.group(1).strip().lower())

# ---- entities ---------------------------------------------------------------
ent = json.load(open(f"{PKG}/strings.json"))["entity"]
entities, unused = [], []
for plat, keys in ent.items():
    lits = {n.value for n in ast.walk(ast.parse(open(f"{PKG}/{plat}.py").read()))
            if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    pkg_lits = lits
    for k, e in keys.items():
        (entities if k in pkg_lits else unused).append((plat, k, e["name"]))
undoc_e = [x for x in entities if x[2].lower() not in described]

# ---- services ---------------------------------------------------------------
from custom_components.heatpump_optimizer import services as svc_mod  # noqa: E402

registered, admin = [], []


class _Services:
    def async_register(self, domain, service, *a, **k):
        registered.append(service)


class _Hass:
    services = _Services()


def _admin(hass, domain, service, *a, **k):
    admin.append(service)
    registered.append(service)


with mock.patch.object(svc_mod, "async_register_admin_service", _admin):
    svc_mod.async_register_services(_Hass())
yaml_svcs = yaml.safe_load(open(f"{PKG}/services.yaml"))
readme = docs["README.md"]
undoc_s = [s for s in registered if f"| `{s}` |" not in readme]
sym = sorted(set(yaml_svcs) ^ set(registered))
words = {"ten": 10, "nine": 9, "eleven": 11, "eight": 8, "twelve": 12}
m = re.search(r"\*\*(\w+) of them need an administrator\*\*", readme)
admin_claim = words.get(m.group(1).lower(), -1) if m else -1
m2 = re.search(r"all (\d+) fields of `set_thermal_parameters`", readme)
fields_claim = int(m2.group(1)) if m2 else -1
fields_real = len([f for f in yaml_svcs["set_thermal_parameters"].get("fields", {}) if f != "entry_id"])
m3 = re.search(r"(\d+) services are registered", readme)

print("# baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 perturb=%s" % PERTURB)
for x in undoc_e:
    print("UNDOCUMENTED_ENTITY", *x)
for x in unused:
    print("STRINGS_ENTITY_NOT_IN_PLATFORM_CODE", *x)
for s in undoc_s:
    print("UNDOCUMENTED_SERVICE", s)
print(f"RESULT entities={len(entities)}")
print(f"RESULT undocumented_entities={len(undoc_e)}")
print(f"RESULT registered_services={len(registered)}")
print(f"RESULT undocumented_services={len(undoc_s)}")
print(f"RESULT services_yaml_vs_registered={len(sym)}")
print(f"RESULT readme_service_count_delta={abs(int(m3.group(1)) - len(registered)) if m3 else -1}")
print(f"RESULT admin_registered={len(admin)}")
print(f"RESULT readme_admin_claim_delta={abs(admin_claim - len(admin))}")
alltext = "\n".join(docs.values())
undoc_f = [(s_, f) for s_, v in yaml_svcs.items() for f in ((v or {}).get("fields") or {}) if f"`{f}`" not in alltext]
for x in undoc_f:
    print("UNDOCUMENTED_FIELD", *x)
print(f"RESULT undocumented_service_fields={len(undoc_f)}")
print(f"RESULT readme_thermal_fields_delta={abs(fields_claim - fields_real)}")
print(f"RESULT thread_factor={time.process_time() / (time.thread_time() or 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")))
except Exception:
    print("RESULT swapins=na")
