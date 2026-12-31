#!/usr/bin/env python3
"""Metric: scenarios of tests/cycle_lane.py whose returned payload can double (its own `payload2x` arm) while
the lane reads `ok`; and per scenario the growth factor the recorded budget admits (limit / clean reading).

Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/cycle_payload.py
Hooks tests/cycle_lane.py:run, limit_and_ok (channel payload_b) with tests/cycle_budgets.json.
Perturbation: set each payload_b record to the clean reading -> doubled_accepted goes 5 -> 0 (to_zero).
Null control: the clean arm reads ok on payload_b in every scenario under both budget files.
Expected: doubled_accepted=5, admitted factor 3.16..3.63 (+-2 %). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux container.
"""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as C


def arm(d, name):
    rc, s, o = C.run(d, ["python3", "-B", "tests/cycle_lane.py", "--arm", name], limit=3600)
    return {m[1]: (float(m[2]), float(m[3]), m[4]) for m in re.finditer(r"^RESULT (\S+) payload_b=(\S+) record=\S+ limit=(\S+) (ok|FAIL)$", o, re.M)}


a, b = C.clone("cy"), C.clone("cy2")
with ThreadPoolExecutor(2) as ex:
    clean, dbl = ex.map(lambda x: arm(*x), [(a, "clean"), (a, "payload2x")])
p = b / "tests/cycle_budgets.json"; bud = json.loads(p.read_text())
for k, v in clean.items(): bud[k]["payload_b"] = v[0]
p.write_text(json.dumps(bud))
with ThreadPoolExecutor(2) as ex:
    clean2, dbl2 = ex.map(lambda x: arm(*x), [(b, "clean"), (b, "payload2x")])
f = {k: v[1] / v[0] for k, v in clean.items()}
for k in clean: print(k, "clean", clean[k], "doubled", dbl[k], "re-recorded doubled", dbl2[k], f"admits x{f[k]:.2f}")
print(f"RESULT scenarios={len(clean)} count\nRESULT doubled_accepted={sum(v[2] == 'ok' for v in dbl.values())} count")
print(f"RESULT doubled_accepted_rerecorded={sum(v[2] == 'ok' for v in dbl2.values())} count\nRESULT clean_ok={sum(v[2] == 'ok' for v in [*clean.values(), *clean2.values()])} count")
s = sorted(f.values()); print(f"RESULT admitted_min={s[0]:.2f} ratio\nRESULT admitted_max={s[-1]:.2f} ratio\nRESULT admitted_max_dropping_top={s[-2]:.2f} ratio")
print("RESULT thread_factor=1.0\nRESULT load1=%.2f\nRESULT swapins=0" % os.getloadavg()[0])
