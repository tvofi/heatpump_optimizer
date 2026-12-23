# usage: h_py.py <tree>  -- replan / ci_predict / gate_lock / guard_pins comment statements, executed.
import os, sys, re, ast, json, subprocess, tempfile, datetime as dt, time
from unittest import mock
root = os.path.abspath(sys.argv[1]); os.chdir(root)
sys.path[:0] = ["tests", "tools/pr", "tools/ci", "tools/plan", "tests/hastub"]
import replan, size_durations, ci_predict, gate, gate_lock
a = replan.parse_args([]); caps = replan.cli_caps(a); print("caps", {k: caps[k] for k in ("slots", "seats", "coordinator_cap", "stamp_every")})
grp = {f"G{i}": None for i in range(25)}
ros = {"groups": [{"group": f"G{i}", "size": "S", "lane": "Core model", "kind": "defect", "after": [], "resume": {"stage": "in-progress"}} for i in range(25)]}
src = open("tools/plan/replan.py").read()
M = json.load(open("tools/plan/durations.json"))
start = dt.datetime(2026, 1, 5)
p = replan.build_plan(ros, M, caps, start, "v1.0.0", round_n=2)
print("started groups given 25 in-progress: at instant =", sum(g["start"] == replan.iso(start, 0) for g in p["groups"].values()), "of 25")
# network: which entry points spawn gh
seen = []
real_run = subprocess.run
def fake(cmd, *x, **k):
    if cmd[0] == "gh":
        seen.append("gh"); raise SystemExit("gh reached")
    return real_run(cmd, *x, **k)
d = tempfile.mkdtemp()
t = d + "/repo"
import shutil
shutil.copytree(root, t, ignore=shutil.ignore_patterns("rounds", "__pycache__", "node_modules"))
g = ["git", "-c", "user.name=x", "-c", "user.email=x@x", "-c", "gc.auto=0", "-C", t]
real_run(["git", "init", "-q", "-b", "main", t], check=True); real_run(g + ["add", "-A", "-f"], check=True); real_run(g + ["commit", "-qm", "x"], check=True); real_run(g + ["update-ref", "refs/remotes/origin/main", "HEAD"], check=True)
with mock.patch.object(subprocess, "run", fake):
    for args in (["--measure-ci", "--out-durations", d + "/y.json"], ["--measure-sizes", "--out-durations", d + "/x.json", "--sizes-via", "rest"]):
        seen.clear()
        try: replan.main(args + ["--repo", t])
        except BaseException as e: print("  stopped:", type(e).__name__, str(e)[:80])
        print("replan", args[0], "reached gh:", bool(seen))
shutil.rmtree(d, ignore_errors=True)
print("size_durations has gh argv:", len(re.findall(r'\["gh", "api"', open("tools/plan/size_durations.py").read())))
# ci_predict
union = {n for v in gate.REQUIRED.values() for n in v}
print("JOB values in no REQUIRED class:", {k: v for k, v in ci_predict.JOB.items() if v not in union}, "| 'ledger' in JOB:", "ledger" in ci_predict.JOB)
print("is_red mutation NO NULL:", ci_predict.is_red("mutation", "NO NULL CONTROL in x"), "added-unpinned:", ci_predict.is_red("mutation", "ADDED UNPINNED x"))
print("main rc uses is_red:", "is_red(" in ast.get_source_segment(open("tools/pr/ci_predict.py").read(), next(n for n in ast.parse(open("tools/pr/ci_predict.py").read()).body if isinstance(n, ast.FunctionDef) and n.name == "predict")))
doc = " ".join(ci_predict.__doc__.split()); seg = doc[doc.index("Two more run CI's own command"):doc.index("One is this predictor's own model")]
print("arms named after 'Two more':", [n for n in ("REF PRIVACY", "WIRING", "AGREEMENT", "GRADER") if n in seg])
print("default arms:", [n for n in ci_predict.ARMS if ci_predict.arm_runs(n, None, False)])
drivers = sorted(set(re.findall(r"tools/audit/seat/(r10_\w+_mutants\.py) --self-test", open(".github/workflows/governance.yml").read())))
print("mutant drivers", drivers)
# gate_lock
print("_read_priority", {v: gate_lock._read_priority(v) for v in (None, "", "x", "-1", "0", "1", "2", "3", "9", "2.5")}, "declared env 9:", end=" ")
os.environ["HPO_GATE_PRIORITY"] = "9"; print(gate_lock._declared_priority(None))
# guard_pins citations
top = open("custom_components/heatpump_optimizer/topology.py").read().splitlines()
gp = open("tests/guard_pins.py").read()
body = gp[gp.index("def _topology_pins"):]; body = body[:body.index("\ndef ", 10)]
for m in re.finditer(r"# (\w+): (.+?) \((\d+)\)", body):
    fnn = next(n for n in ast.walk(ast.parse("\n".join(top))) if isinstance(n, ast.FunctionDef) and n.name == m[1])
    q = re.search(r"`(.+?)`", m[2]); n = int(m[3]); code = q[1] if q else "manual"
    at = [i + 1 for i in range(fnn.lineno - 1, fnn.end_lineno) if code.split(" or ")[0] in top[i]]
    print("cite", n, m[1], repr(code), "| line holds:", repr(top[n - 1].strip()[:40]), "| in fn span", fnn.lineno, fnn.end_lineno, "->", fnn.lineno <= n <= fnn.end_lineno, "| now at", at[:2])
pl = open("custom_components/heatpump_optimizer/dhw_planner.py").read()
print("dhw_planner: 'infeasib'", len(re.findall("infeasib", pl, re.I)), "| '0.1 kW'", pl.count("0.1 kW"), "| 'not a plan'", len(re.findall(r"not\s+(#\s*)?a\s+plan|not a[\s#]+plan", pl)))
