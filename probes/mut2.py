"""The delta's own lines, one at a time, against the group's section of tests/features_model.py (mksec.py). env S: a folder holding head/ and r2/sec_head.py"""
import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
S = os.environ["S"]; H = S + "/head"; P = "custom_components/heatpump_optimizer/"
M = [("noop", "plan_echo.py", "ECHO_ROWS = 24", "ECHO_ROWS = 24 "),
 ("D1 both duties feed one watch", "accuracy.py", "self.watch(row.hot).feed(", "self.echo.feed("),
 ("D2 the heating watch holds for both", "thermal_learning.py", "self.measured_cop.watch(hot).holds(install)", "self.measured_cop.echo.holds(install)"),
 ("D3 a held row loses its duty", "thermal_learning.py", "row.cop_scale, hot=row.hot)", "row.cop_scale)"),
 ("D4 a live row loses its duty at the fold", "thermal_learning.py", "observed_cop=cop, hot=row.hot)", "observed_cop=cop)"),
 ("D5 a live row has no split", "thermal_learning.py", "dt_util.now(), self._ports.commanded_split())", "dt_util.now())"),
 ("D6 the hot watch is not told of a fold", "thermal_learning.py", "self.measured_cop.echo.last = self.measured_cop.echo_hot.last =", "self.measured_cop.echo.last ="),
 ("D7 the hot watch is not stored", "accuracy.py", ", **self.echo_hot.as_dict(\"echo_hot\")}", "}"),
 ("D8 the hot watch is not loaded", "accuracy.py", "PlanEcho.from_dict(raw, \"echo_hot\")", "PlanEcho()"),
 ("D9 the hot watch's restore is not owed", "accuracy.py", "if self.echo.restore_due or self.echo_hot.restore_due:", "if self.echo.restore_due:")]
def one(k):
    n, f, a, b = M[k]; d = f"{S}/mut{k}"
    shutil.rmtree(d, ignore_errors=True)
    for x in ("custom_components", "tests"): shutil.copytree(f"{H}/{x}", f"{d}/{x}", ignore=shutil.ignore_patterns("__pycache__", *(("golden", "mutation_ledger*", "replay") if x == "tests" else ())))
    p = f"{d}/{P}{f}"; t = open(p).read(); assert t.count(a) == 1, (n, t.count(a)); open(p, "w").write(t.replace(a, b))
    r = subprocess.run([sys.executable, S + "/r2/sec_head.py"], cwd=d, env={**os.environ, "PYTHONPATH": f"{d}/custom_components:{d}/tests:{d}/tests/hastub"}, capture_output=True, text=True)
    bad = [l.strip()[:170] for l in r.stdout.split("\n") if "FAIL" in l][:2]; shutil.rmtree(d)
    print(n, "rc", r.returncode, bad or r.stderr.strip()[-160:], flush=True)
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex: list(ex.map(one, range(len(M))))
