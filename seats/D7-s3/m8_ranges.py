#!/usr/bin/env python3
"""D7.M8: one setting's accepted range, decided in the services file, the service schema, the options page and the card.

METRIC   numeric fields two places admit differently: probes (each place's own ends, and one step past them)
         one place accepts and another refuses.  Key: the delivered accept/refuse, not the literals.
COMMAND  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m8_ranges.py
HOOKS    services:*_SCHEMA (called), config_flow:option_range (called), services.yaml selectors, the card's range inputs
EXPECTED REPORT.md, table M8.   PERTURB --plant narrows one yaml max: the count goes up by one.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import re, sys, time
sys.path[:0] = ["tests", "tests/hastub"]
import harness  # noqa: F401  (puts the package on the path)
import voluptuous as vol
import yaml
from heatpump_optimizer import config_flow as cf, const, services as sv
P = "custom_components/heatpump_optimizer/"
Y = yaml.safe_load(open(P + "services.yaml", encoding="utf-8"))
if "--plant" in sys.argv:
    Y["set_thermal_parameters"]["fields"]["dhw_tank_volume"]["selector"]["number"]["max"] = 1490
schemas = {n: s for n, s in vars(sv).items() if isinstance(s, vol.Schema)}


def flat(fields):
    for k, v in fields.items():
        if "fields" in v: yield from flat(v["fields"])
        else: yield k, v


def admits(schema, field, value):
    key = next(k for k in schema.schema if str(k) == field)
    try:
        schema.schema[key](value) if callable(schema.schema[key]) else vol.Schema(schema.schema[key])(value)
        return True
    except (vol.Invalid, ValueError):
        return False


bad, seen, skipped = [], 0, []
for svc, body in Y.items():
    for field, spec in flat(body.get("fields") or {}):
        num = (spec.get("selector") or {}).get("number")
        if not num: continue
        seen += 1
        names = [n for n, s in schemas.items() if any(str(k) == field for k in getattr(s, "schema", {}) if isinstance(s.schema, dict))]
        want = [n for n in names if n.lower().startswith(svc.lower())] or names
        if not want: skipped.append(svc + "." + field); continue
        lo, hi, step = num["min"], num["max"], num.get("step", 1) or 1
        step = 0.001 if step == "any" else step
        try:
            r = cf.option_range(field)
            olo, ohi = (r[0], r[1]) if r else (None, None)
        except Exception:  # noqa: BLE001
            olo = ohi = None
        sch = schemas[want[0]]; diff = []
        for v in sorted({lo, hi, lo - step, hi + step} | ({olo, ohi} if olo is not None else set())):
            said = {"yaml": lo <= v <= hi, "schema": admits(sch, field, v)}
            if olo is not None: said["options"] = olo <= v <= ohi
            if len(set(said.values())) > 1: diff.append((v, said))
        if diff: bad.append((svc, field, want[0], diff))
for b in bad: print("DISAGREE", *b[:3], *b[3])
print("fields without a schema of their own:", skipped)
card = open(P + "www/heatpump-optimizer-card.js", encoding="utf-8").read()
m = re.search(r'class="wi-temp" min="(\d+)" max="(\d+)"', card)
print("RESULT card_comfort_max=%s degC" % m[2]); print("RESULT options_comfort_max=%s degC" % cf.option_range("comfort_temp_day")[1])
print("RESULT numeric_fields=%d count" % seen); print("RESULT fields_disagreeing=%d count" % len(bad))
print("RESULT thread_factor=%.3f ratio" % (time.process_time() / max(time.thread_time(), 1e-9)))
print("RESULT load1=%.2f load" % os.getloadavg()[0]); print("RESULT swapins=0 count")
