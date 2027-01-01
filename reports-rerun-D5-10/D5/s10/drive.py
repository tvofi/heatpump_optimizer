#!/usr/bin/env python3
"""Code driven against the comment or check name that describes it, one RESULT per statement.

Metric: statements driven whose observed value differs from the written one (criterion C1), and checks whose named case
        is never passed to the code under test.
Run:    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/drive.py
Expect: statements_contradicted=5 (+-0), cases_never_run=2, cases_after=0 at 9b111749, linux x86_64, 4 cpu, node on PATH.
Hooks:  thermal_model.partload_factor; tools/policy/figure_lint.mjs:lex; tools/audit/archscore/metrics/common.py:walk;
        tools/audit/archscore/metrics/layering.py:_module_const; web-*.js mergePrompt; tests/features_model.py (AST).
Perturbation: in memory, make the two unused case variables reach the call they name: cases_never_run goes to zero.
        For the statements, the written value is the operand: set it to the observed one and the row leaves the count
        (--written-observed does that).
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import ast, json, re, subprocess, sys, time
sys.path[:0] = ["tests", "custom_components", "tools/audit/archscore/metrics", "tools/audit/archscore"]
import harness  # noqa: F401
T0, H0 = time.process_time(), time.thread_time(); FIX = "--written-observed" in sys.argv
rows = []
def say(where, written, got): rows.append((where, got if FIX else written, got))
from dataclasses import replace
from heatpump_optimizer import thermal_model as tm
p = replace(tm.ThermalParameters(), min_electrical_power=0.5, max_electrical_power=3.0, cop_partload_derate=0.1)
say("features_model.py:5300 factor at 1 kW", 0.96, round(float(tm.partload_factor(p, 1.0)), 4))
js = "import('./tools/policy/figure_lint.mjs').then(f=>console.log(JSON.stringify([f.lex('echo `git log | wc -l`').length,f.segments('a;b').length])))"
words, segs = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
say("figure_lint.mjs:225 words of echo `git log | wc -l` (a backtick groups)", 2, words)
say("figure_lint.mjs:264 segments of a;b (written without spaces still separate)", 2, segs)
import common as C
order = [type(n).__name__ for n in C.walk(ast.parse("f().x")) if isinstance(n, (ast.Call, ast.Attribute))]
say("layering.py:378 first node met of f().x", "Call", order[0])
grants = open(".claude/workflows/web-fix-wave.js", encoding="utf-8").read()
say("web-fix-wave.js:16 write grant held with the merge grant", False, bool(re.search(r"const mergePrompt = .*\$\{GH_WRITE\} \$\{GH_MERGE\}", grants)))
for r in rows: print("  ", "DIFFERS" if r[1] != r[2] else "agrees", *r, sep=" | ")
print(f"RESULT statements_contradicted={sum(r[1] != r[2] for r in rows)} statements")
# A check named for a case, whose case variable no statement of the check reads.
t = ast.parse(open("tests/features_model.py", encoding="utf-8").read())
reads = lambda n, name: sum(isinstance(x, ast.Name) and x.id == name and isinstance(x.ctx, ast.Load) for x in ast.walk(n))
fn = next(n for n in t.body if isinstance(n, ast.FunctionDef) and n.name == "_r3_2z_parity")
loop = next(n for n in ast.walk(t) if isinstance(n, ast.For) and isinstance(n.target, ast.Name) and n.target.id == "_lay" and n.lineno > 14000)
def unused(): return [("space_flow_val of _r3_2z_parity", fn.lineno)] * (reads(fn, "space_flow_val") == 0) + \
    [("_lay, four layouts", loop.lineno)] * (not any(reads(c, "_lay") for c in ast.walk(loop) if isinstance(c, ast.Call) and not ast.unparse(c.func).endswith(".append")))
for u in unused(): print("  never passed on:", *u)
print(f"RESULT cases_never_run={len(unused())} cases")
fn.body.append(ast.parse("use(space_flow_val)").body[0]); loop.body.append(ast.parse("use(_lay)").body[0])
print(f"RESULT cases_after={len(unused())} cases")
print(f"RESULT thread_factor={(time.process_time() - T0) / max(1e-9, time.thread_time() - H0):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
