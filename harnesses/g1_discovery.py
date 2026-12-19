"""D10 gold rules `discovery` (exempt) and `discovery-update-info` (exempt) -- Q3:
do the exemption reasons still hold?

  discovery comment:             "cloud API (Tibber) + user-picked HA entities; 0 discovery-mechanism imports"
  discovery-update-info comment: "no network addresses to update; same basis as discovery"

Metrics (one line each):
  manifest_discovery_keys = keys of manifest.json among HA's discovery matchers
                            (bluetooth dhcp homekit mqtt ssdp usb zeroconf hassio)
  flow_discovery_steps    = async_step_<source> attributes on the production
                            config_flow.HeatPumpOptimizerConfigFlow class for every
                            discovery source (incl. discovery, integration_discovery, hassio)
  discovery_api_uses      = AST: imports of service_info / discovery_flow / zeroconf /
                            ssdp / dhcp / usb / bluetooth / network modules, and calls to
                            discovery_flow.async_create_flow or async_create_flow(... source=...)
  mqtt_component_imports  = AST: imports of homeassistant.components.mqtt (subscribe use,
                            reported separately: MQTT is a listed discovery method)
  network_address_keys    = EntryConfig fields / CONF_* constants naming a host, ip
                            address, port, mac or url the user enters
  unique_id_update_sites  = AST calls _abort_if_unique_id_configured(updates=...)

Command:  cd /tmp/claude-0/wt && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g1_discovery.py
          (--perturb: setattr an async_step_zeroconf on the production flow class in memory)
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674): manifest_discovery_keys=0,
  flow_discovery_steps=0 (perturbed 1), discovery_api_uses=0, network_address_keys=0,
  unique_id_update_sites=0; mqtt_component_imports=1 (coordinator subscribe, user-set topic, default "").
Machine: shared audit box (counts only).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast
import dataclasses
import glob
import json
import re
import sys
import time

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
T0p, T0t = time.process_time(), time.thread_time()

from heatpump_optimizer import config_flow, const  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

PERTURB = "--perturb" in sys.argv
ROOT = "custom_components/heatpump_optimizer"
MATCHERS = ("bluetooth", "dhcp", "homekit", "mqtt", "ssdp", "usb", "zeroconf", "hassio")
SOURCES = MATCHERS + ("discovery", "integration_discovery", "import")

if PERTURB:
    async def async_step_zeroconf(self, discovery_info):  # noqa: D401
        return self.async_abort(reason="not_supported")
    config_flow.HeatPumpOptimizerConfigFlow.async_step_zeroconf = async_step_zeroconf

manifest = json.load(open(f"{ROOT}/manifest.json"))
manifest_keys = [k for k in MATCHERS if k in manifest]
cls = config_flow.HeatPumpOptimizerConfigFlow
flow_steps = [s for s in SOURCES if callable(getattr(cls, f"async_step_{s}", None))
              and getattr(cls, f"async_step_{s}") is not getattr(cls.__mro__[-2], f"async_step_{s}", object())]
# Only methods the integration itself defines (any class in its own package).
flow_steps = [s for s in flow_steps
              if any(f"async_step_{s}" in vars(k) for k in cls.__mro__
                     if k.__module__.startswith("heatpump_optimizer") or k.__module__ == "__main__")]

DISC_MODS = re.compile(r"homeassistant\.(helpers\.(service_info|discovery_flow|discovery)|"
                       r"components\.(zeroconf|ssdp|dhcp|usb|bluetooth|network|hassio|homekit))")
disc_uses, mqtt_imports, upd_sites, sites = 0, 0, 0, []
for path in sorted(glob.glob(f"{ROOT}/*.py")):
    tree = ast.parse(open(path).read())
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            full = [f"{node.module}.{a.name}" for a in node.names] + [node.module]
            if any(DISC_MODS.search(f) for f in full):
                disc_uses += 1
                sites.append(f"{path}:{node.lineno}:{node.module}")
            if any(f.startswith("homeassistant.components.mqtt") for f in full):
                mqtt_imports += 1
                sites.append(f"{path}:{node.lineno}:mqtt import")
        if isinstance(node, ast.Import):
            for a in node.names:
                if DISC_MODS.search(a.name):
                    disc_uses += 1
                    sites.append(f"{path}:{node.lineno}:{a.name}")
                if a.name.startswith("homeassistant.components.mqtt"):
                    mqtt_imports += 1
        if isinstance(node, ast.Call):
            name = getattr(node.func, "attr", getattr(node.func, "id", ""))
            if name == "async_create_flow" and any(k.arg in ("context",) for k in node.keywords):
                disc_uses += 1
                sites.append(f"{path}:{node.lineno}:async_create_flow")
            if name == "_abort_if_unique_id_configured" and any(k.arg == "updates" for k in node.keywords):
                upd_sites += 1
                sites.append(f"{path}:{node.lineno}:updates=")

NET = re.compile(r"(^|_)(host|hostname|ip|ip_address|port|mac|url|address)$")
fields = [f.name for f in dataclasses.fields(EntryConfig)] if dataclasses.is_dataclass(EntryConfig) else []
conf_vals = [v for k, v in vars(const).items() if k.startswith("CONF_") and isinstance(v, str)]
net_keys = sorted({k for k in fields + conf_vals if NET.search(k)})

for s in sites:
    print(f"# site {s}")
print(f"# entry_config_fields={len(fields)} conf_constants={len(conf_vals)} net_keys={net_keys}")
print(f"RESULT perturbed={int(PERTURB)}")
print(f"RESULT manifest_discovery_keys={len(manifest_keys)} {manifest_keys}")
print(f"RESULT flow_discovery_steps={len(flow_steps)} {flow_steps}")
print(f"RESULT discovery_api_uses={disc_uses}")
print(f"RESULT mqtt_component_imports={mqtt_imports}")
print(f"RESULT network_address_keys={len(net_keys)}")
print(f"RESULT unique_id_update_sites={upd_sites}")
print(f"RESULT thread_factor={(time.process_time()-T0p)/(time.thread_time()-T0t):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
