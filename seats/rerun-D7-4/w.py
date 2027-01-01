"""Run a harness command, pass its output through, print one RESULT under another name.
usage: w.py TAG NEW OLD CMD...   (full output also kept in $HOME/work/TAG.out)"""
import os, re, subprocess, sys
tag, new, old, cmd = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
p = subprocess.run(["bash", "-c", " ".join(cmd)], capture_output=True, text=True)
open(os.path.expanduser(f"~/work/{tag}.out"), "w").write(p.stdout + p.stderr)
sys.stdout.write(p.stdout)
sys.stderr.write(p.stderr)
for m in re.finditer(rf"RESULT\s+{old}=(\S+)", p.stdout):
    print(f"RESULT {new}={m.group(1)}")
sys.exit(p.returncode)
