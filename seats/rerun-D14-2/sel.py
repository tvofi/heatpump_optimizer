"""Run a harness command; re-print one of its RESULT lines under the metric name. Nothing else."""
import os, re, subprocess, sys
raw, metric, source, command = sys.argv[1:5]
p = subprocess.run(["bash", "-c", command], capture_output=True, text=True)
with open(os.path.join(os.environ["HOME"], "work", raw), "w") as f:
    f.write(p.stdout + p.stderr)
def values(name):
    return re.findall(r"^RESULT %s=(\S+)" % re.escape(name), p.stdout, re.M)
if values(source):
    print(f"RESULT {metric}={values(source)[-1]}")
for n in ("load1", "thread_factor"):
    v = values(n)
    if v:
        print(f"RESULT {n}={max(v, key=float)}")
sys.exit(p.returncode if not values(source) else 0)
