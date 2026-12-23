#!/usr/bin/env python3
"""Comment and docstring statements of five cell files, each held to the code it sits on by running that code.

Metric: statements the production symbol contradicts, per file (`false_<file>`).
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/claims.py [--perturb]
Expected at baseline 3b7bae2f984d, exact: claims.out. Machine: 4-core Linux x86_64.
Key: what the symbol returns or does (never the comment alone); the statement is read from the file, so a reworded
comment also clears its row. Hooks replan:cli_caps/main, ci_predict:JOB/is_red/mutant_preds, gate_lock:_read_priority,
topology.py source lines, dhw_planner.py text. Perturbation (--perturb, in memory): the owner's caps read six
and eight and the cadence five, REQUIRED gains the instrument job, is_red calls no mutation line red, _read_priority
returns 0 out of range, topology.py lines are looked up where the quoted code is; every row they touch clears.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import ast, collections, re, sys, tempfile, time
from pathlib import Path
from unittest import mock
sys.path[:0] = ["tests", "tools/pr", "tools/ci", "tools/plan"]
import ci_predict, gate, gate_lock, replan, size_durations
t0, h0 = time.process_time(), time.thread_time()
PERTURB = "--perturb" in sys.argv
flat = lambda p: re.sub(r"\s+", " ", re.sub(r"\n\s*#:? ?", " ", Path(p).read_text()))
rows = []


def row(file, says, phrase, contradicted, saw):
    present = phrase in flat(file)
    rows.append((file, present and contradicted)); print(f"  {'FALSE' if present and contradicted else 'ok   '} {file}: {says} -- {saw}")


patches = []
if PERTURB:
    patches = [mock.patch.dict(replan.DEFAULT_CAPS, slots=6, seats=8, stamp_every=5),
               mock.patch.dict(gate.REQUIRED, pr=[*gate.REQUIRED["pr"], ci_predict.JOB["instrument"]]),
               mock.patch.object(ci_predict, "is_red", lambda job, line: job != "mutation"),
               mock.patch.object(gate_lock, "_read_priority", lambda raw: int(raw) if raw in ("0", "1", "2") else 0)]
for p in patches: p.start()

f = "tools/plan/replan.py"
caps = replan.cli_caps(replan.parse_args([]))
row(f, "module docstring: six pull-request slots", "with six pull-request slots", caps["slots"] != 6, f"cli_caps slots={caps['slots']}")
row(f, "module docstring: up to six started groups start at the instant", "up to six start at the replan instant", caps["slots"] != 6, f"slots={caps['slots']}")
row(f, "check_plan: six in flight, eight working", "2. six in flight at any instant (open pull requests), and eight working",
    (caps["slots"], caps["seats"]) != (6, 8), f"slots={caps['slots']} seats={caps['seats']}")
row(f, "LANES: a patch stamp after roughly five production groups", "a patch stamp after roughly five production groups",
    caps["stamp_every"] != 5, f"stamp_every={caps['stamp_every']}")
hit = []
with tempfile.TemporaryDirectory() as d, mock.patch.object(size_durations, "run", lambda *a, **k: hit.append(a) or {"sizes_hours": {}}):
    replan.main(["--measure-sizes", "--out-durations", str(Path(d) / "x.json")])
net = '"gh"' in Path("tools/plan/size_durations.py").read_text()
row(f, "module docstring: --measure-ci is the one network path", "`--measure-ci` is the one network path", bool(hit) and net,
    f"--measure-sizes reached size_durations.run {len(hit)} time(s), which calls gh={net}")

f = "tools/pr/ci_predict.py"
off = [k for k, v in ci_predict.JOB.items() if k not in ("ledger", "carry") and v not in gate.REQUIRED["pr"]]
row(f, "JOB: gate.REQUIRED pins every value but `ledger`", "gate.REQUIRED pins every value but `ledger`", bool(off), f"unpinned={off}")
red = ci_predict.is_red("mutation", "NO NULL CONTROL x")
row(f, "module docstring: rc 1 when any red but `mutation`'s", "rc 1 when any red but `mutation`'s is predicted", red, f"is_red(mutation, NO NULL CONTROL)={red}")
doc = " ".join(ci_predict.__doc__.split()); seg = doc[doc.index("Two more run CI's own command"):doc.index("One is this predictor's own model")]
named = [n for n in ("REF PRIVACY", "WIRING", "AGREEMENT", "GRADER") if n + " (" in seg]
row(f, "module docstring: two more arms run CI's own command", "Two more run CI's own command", len(named) != 2, f"names {len(named)}: {named}")
ran = []
real = ci_predict.subprocess.run
def spy(cmd, *a, **k):
    ran.append(cmd); return mock.Mock(returncode=0, stdout="", stderr="")
drv = sorted(set(re.findall(r"tools/audit/seat/r10_\w+_mutants\.py", Path(".github/workflows/governance.yml").read_text())))
with mock.patch.object(ci_predict.subprocess, "run", spy): ci_predict.mutant_preds(Path.cwd(), set(drv))
dflt = ci_predict.arm_runs("mutants", None, False)
row(f, "module docstring: nothing here runs a test, but for AGREEMENT and four opt-in arms", "Nothing here runs a test, a recording or a mutant",
    dflt and bool(ran), f"default arm `mutants` started {len(ran)} --self-test run(s)")

f = "tests/gate_lock.py"
got = gate_lock._read_priority("9")
row(f, "_read_priority: 0 for anything outside 0..PRIORITY_MAX", "0 for anything else", got != 0, f"_read_priority('9')={got}")

f = "tests/guard_pins.py"
top = Path("custom_components/heatpump_optimizer/topology.py").read_text().splitlines(); src = Path(f).read_text()
for m in re.finditer(r"#\s(\w+): (.+?) \((\d{3,4})\)$", src, re.M):
    code = re.search(r"`(.+?)`", m[2]); n = int(m[3])
    if src[:m.start()].rfind("topology.py sites no closure driver") < 0: continue
    want = (code[1] + (":" if code[1] == "if valve" else "")) if code else f"def {m[1]}("  # no snippet: the named function's own span
    at = next((i + 1 for i, l in enumerate(top) if want in l), 0)
    if not code:
        node = next(x for x in ast.walk(ast.parse("\n".join(top))) if isinstance(x, ast.FunctionDef) and x.name == m[1])
        inside = node.lineno <= (at if PERTURB else n) <= node.end_lineno
        row(f, f"{m[1]}'s manual-setpoint arm is topology.py line {m[3]}", f"({m[3]})", not inside, f"{m[1]} spans {node.lineno}-{node.end_lineno}")
        continue
    if PERTURB: n = at or n
    row(f, f"{m[1]} {want} is topology.py line {m[3]}", f"({m[3]})", want not in top[n - 1], f"line {n}: {top[n - 1].strip()[:50]!r}; the code is at {at}")
plan = Path("custom_components/heatpump_optimizer/dhw_planner.py").read_text()
row(f, "_mpo_dhw_floor_level: dhw_planner.py calls the floor an infeasibility", "which dhw_planner.py calls an infeasibility, not a plan",
    "infeasib" not in plan.lower(), f"'infeasib' occurs {plan.lower().count('infeasib')} time(s) there")
for p in patches: p.stop()
c = collections.Counter(); n = collections.Counter()
for f, bad in rows: c[f] += bad; n[f] += 1
for f in n: print(f"RESULT false_{Path(f).name}={c[f]} statements of {n[f]}")
p, h = time.process_time() - t0, time.thread_time() - h0
print(f"RESULT thread_factor={p / h:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next((x.split()[1] for x in open("/proc/vmstat") if x.startswith("pswpin ")), "0"))
