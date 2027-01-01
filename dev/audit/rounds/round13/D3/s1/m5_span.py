#!/usr/bin/env python3
"""D3-s1 round 13, step M5: one case span of tests/entities.py holds most of the script.

METRIC  largest_span_lines = source lines of the largest span tests/case_select.py:split cuts from
        tests/entities.py; forced_share = its recorded seconds (tests/case_closures.json) over the
        script's, which the case plan pays for a diff of any file in that span's `files`.
RUN     python3 dev/audit/rounds/round13/D3/s1/m5_span.py
EXPECT  largest_span_lines=15503, forced files of this seat's 12 as printed (exact: counts)
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
HOOKS   tests/case_select.py:split.
PERTURB a `R.section(...)` line added in memory at the first top-level statement past the schedule
        sensors' checks: RESULT largest_span_lines_perturbed falls. Null: a comment added there moves nothing.
"""
import ast, json, os, sys
sys.path.insert(0, "tests")
import case_select as cs
src = open("tests/entities.py").read()
big = lambda s: max(cs.split(s)[2], key=lambda x: x.last - x.first)
b = big(src); n = b.last - b.first + 1
print(f"RESULT largest_span_lines={n} of {len(src.splitlines())} ({b.title!r}, {b.first}-{b.last})")
D = json.load(open("tests/case_closures.json")); names = D["files"]; t = D["scripts"]["tests/entities.py"]["spans"]
tot = sum(v["seconds"] for v in t.values()); me = t[b.id]
print(f"RESULT forced_share={me['seconds'] / tot:.3f} ({me['seconds']:.0f} of {tot:.0f} recorded s, {sum(v['seconds'] > 60 for v in t.values())} spans over 60 s)")
print(f"RESULT next_largest_s={sorted(v['seconds'] for v in t.values())[-2]:.0f} recorded s")
mine = "coordinator optimizer thermal_model sysid defrost flow_lift process_worker batchmath price_model tariff grid_fee dhw_planner".split()
read = {names[x] if isinstance(x, int) else x for x in me["files"]}
hit = [m for m in mine if any(f"heatpump_optimizer/{m}.py" in r for r in read)]
print(f"RESULT forced_by_my_files={len(hit)} of {len(mine)} files {hit}; span reads {len(me['files'])} repository files")
ls = src.splitlines(keepends=True)
cut = next(k.lineno for k in b.stmts if k.lineno > b.first + 150)
for nm, add in (("perturbed", 'R.section("perturbation")\n'), ("null", "# null\n")):
    p = big("".join(ls[:cut - 1] + [add] + ls[cut - 1:])); print(f"RESULT largest_span_lines_{nm}={p.last - p.first + 1}")
print(f"RESULT checks_in_span={sum(isinstance(x, ast.Call) and ast.unparse(x.func) == 'R.check' for s in b.stmts for x in ast.walk(s))} R.check call sites")
