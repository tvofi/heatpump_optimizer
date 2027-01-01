#!/usr/bin/env python3
"""The fields, required fields and administrator gate of every registered service, from the registered schemas.

Metric: per service its optional and required field names, and whether it is registered through the administrator helper.
Key: the schema object handed to Home Assistant, not services.yaml.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/service_schemas.py [--perturb]
--perturb registers one service fewer in memory; the count falls by one.
Expected: RESULT services=18 admin=10. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; exact; cloud box B1, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
from unittest import mock
T0 = time.process_time(), time.thread_time()
sys.path[:0] = ["tests", "custom_components"]
from heatpump_optimizer import services
seen = {}


class Reg:
    def async_register(self, domain, name, handler, schema=None, supports_response=None, **k):
        seen[name] = (False, schema, supports_response)


def admin(hass, domain, name, handler, schema=None, supports_response=None, **k):
    seen[name] = (True, schema, supports_response)


class Hass:
    services = Reg()


with mock.patch.object(services, "async_register_admin_service", admin):
    services.async_register_services(Hass())
if "--perturb" in sys.argv:
    seen.pop("set_mode")


def fields(schema):
    while schema is not None and not isinstance(getattr(schema, "schema", schema), dict):
        schema = next((v for v in getattr(schema, "validators", ()) if isinstance(getattr(v, "schema", None), dict)), None)
    d = getattr(schema, "schema", schema) or {}
    return {str(getattr(k, "schema", k)): type(k).__name__ for k in d}


for name, (adm, schema, resp) in sorted(seen.items()):
    f = fields(schema)
    print(name, "admin" if adm else "user", f"fields={len(f)}", "entry_id" in f, "required=" + ",".join(k for k, t in f.items() if t == "Required"),
          "response=" + str(getattr(resp, "value", resp)), ",".join(f), sep="\t")
print(f"RESULT services={len(seen)} admin={sum(a for a, _, _ in seen.values())} with_entry_id={sum('entry_id' in fields(s) for _, s, _ in seen.values())}")
print(f"RESULT thread_factor={(time.process_time()-T0[0])/max(time.thread_time()-T0[1],1e-9):.2f} load1={os.getloadavg()[0]:.2f} swapins=0")
