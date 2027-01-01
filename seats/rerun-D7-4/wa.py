"""Run s4/arch_delta.py ARM, print one counter's value before (side 0) or after (side 1) as RESULT <metric>=v.
usage: wa.py TAG ARM METRIC SIDE   (full output also kept in $HOME/work/TAG.out)"""
import os, re, subprocess, sys
tag, arm, metric, side = sys.argv[1:]
env = dict(os.environ, PYTHONPATH="tests/hastub", D7S4_OUT=os.path.expanduser(f"~/work/d7s4-{tag}"))
os.makedirs(env["D7S4_OUT"], exist_ok=True)
p = subprocess.run(["python3", "dev/audit/rounds/round13/D7/s4/arch_delta.py", arm], capture_output=True, text=True, env=env)
open(os.path.expanduser(f"~/work/{tag}.out"), "w").write(p.stdout + p.stderr)
sys.stdout.write(p.stdout); sys.stderr.write(p.stderr)
m = re.search(rf"RESULT {arm}_{metric}=(\S+?)->(\S+)", p.stdout)
if m:
    print(f"RESULT {metric}={m.group(1 + int(side))}")
sys.exit(p.returncode)
