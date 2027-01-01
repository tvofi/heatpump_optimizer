# wrap.py M3|M4 FILE [--fix]: runs c1_false.py and re-prints its c1_false[STEP:FILE] line under a plain RESULT name. Nothing else.
import re, subprocess, sys
step, fn = sys.argv[1], sys.argv[2]
cmd = ["python3", "dev/audit/rounds/round13/D5/s3/c1_false.py", "--file", "/" + fn] + (["--fix", fn] if "--fix" in sys.argv else [])
import os
p = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, PYTHONPATH="tests/hastub"))
sys.stderr.write(p.stderr)
m = re.search(r"^RESULT c1_false\[%s:%s\]=(\d+) units$" % (step, re.escape(fn)), p.stdout, re.M)
if m: print("RESULT c1_false_file=%s units" % m.group(1))
for l in p.stdout.splitlines():
    if l.startswith(("RESULT thread_factor=", "RESULT load1=", "RESULT swapins=", "RESULT c1_false_total=", "ERROR")): print(l)
sys.exit(p.returncode)
