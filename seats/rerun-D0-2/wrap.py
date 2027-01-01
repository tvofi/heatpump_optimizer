"""Runs a harness command, echoes its output, then prints one derived RESULT line. Usage: wrap.py RULE command..."""
import re, subprocess, sys
rule, cmd = sys.argv[1], sys.argv[2]
p = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, text=True)
out = []
for line in p.stdout:
    sys.stdout.write(line); sys.stdout.flush(); out.append(line)
rc = p.wait()
text = "".join(out)
if rule == "dhw":
    v = [float(x) for x in re.findall(r"^RESULT dhw_gap\[[^\]]*\]=(\S+)", text, re.M)]
    if v:
        print(f"RESULT gap_sek={max(v):.4f} SEK")
        print(f"RESULT dhw_cells={len(v)} count")
        print(f"RESULT dhw_cells_gt_0_0001={sum(x > 1e-4 for x in v)} count")
    print(f"RESULT dhw_notes={len(re.findall(r'^NOTE ', text, re.M))} count")
else:
    dst, src = rule.split("=")
    m = re.findall(rf"^RESULT {src}=(\S+)", text, re.M)
    if m:
        print(f"RESULT {dst}={m[-1]} sek_eq")
sys.exit(rc)
