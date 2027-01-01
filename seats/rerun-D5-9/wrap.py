# wrap.py FILE [ledger_m4.py args]: runs ledger_m4.py and re-prints its false[FILE] line under a plain RESULT name.
# ledger_m4.py omits the line for a file with no false unit, so a completed run without it prints 0. Nothing else.
import os, re, subprocess, sys
fn = sys.argv[1]
p = subprocess.run(["python3", "dev/audit/rounds/round13/D5/s9/ledger_m4.py"] + sys.argv[2:], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH="tests/hastub"))
sys.stderr.write(p.stderr)
m = re.search(r"^RESULT false\[%s\]=(\d+) units$" % re.escape(fn), p.stdout, re.M)
if p.returncode == 0 and re.search(r"^RESULT false=\d+ units$", p.stdout, re.M):
    print("RESULT false_file=%s units" % (m.group(1) if m else 0))
for l in p.stdout.splitlines():
    if l.startswith(("RESULT thread_factor=", "RESULT load1=", "RESULT swapins=", "RESULT false=", "RESULT false_new=")): print(l)
sys.exit(p.returncode)
