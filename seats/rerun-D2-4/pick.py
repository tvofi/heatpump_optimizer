"""Run a harness command and reprint one chosen RESULT value under one name (keeps the raw output beside it)."""
import os, re, subprocess, sys
tag, pattern, field, out, cmd = sys.argv[1:6]
p = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True)
sys.stderr.write(p.stderr[-2000:])
open(os.path.expanduser(f"~/work/raw/{tag}.log"), "w").write(p.stdout)
vals, unit = [], ""
for line in p.stdout.splitlines():
    m = re.match(r"RESULT (.+?)=(.*)$", line)
    if not m:
        continue
    if m.group(1) in ("load1", "thread_factor", "swapins"):
        print(line)
    elif re.fullmatch(pattern, m.group(1)):
        v = m.group(2).split()[0]
        vals.append(v if field == "-" else v.split("/")[int(field)])
if vals:
    best = vals[0] if len(vals) == 1 else max(vals, key=float)
    print(f"RESULT {out}={best}")
sys.exit(p.returncode)
