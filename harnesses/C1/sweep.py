#!/usr/bin/env python3
"""sweep.py FILE [MAX]: neuter up to MAX refusal lines of FILE (outside its self-test) one at a time,
run FILE's --self-test in the private tree, print which mutants SURVIVE (self-test still rc0)."""
import re, subprocess, sys, os, tempfile
T = "/tmp/claude-0/-home-user-heatpump-optimizer/82fad478-1fe8-55ca-a001-7563f177656e/scratchpad/out/C1/tree"
f = sys.argv[1]; MAX = int(sys.argv[2]) if len(sys.argv) > 2 else 6
p = os.path.join(T, f); orig = open(p).read(); L = orig.split("\n")
py = f.endswith(".py")
excl, inside = set(), False
for i, l in enumerate(L):
    if re.match(r"(def |\w+\s*\(\)\s*\{|function )", l): inside = bool(re.search(r"self_?test|selftest|_st_|^_?t_|plant|fixture", l, re.I))
    if inside: excl.add(i)
stop = len(excl)
cands = []
for i, l in enumerate(L):
    if i in excl: continue
    s = l.strip()
    if py:
        if re.match(r"raise (SystemExit|Refus\w*|\w*Refus\w*)\(", s): cands.append((i, l.replace("raise ", "if 0: raise ", 1)))
        elif re.match(r"return [12]\s*(#.*)?$", s) and i > 0: cands.append((i, re.sub(r"return [12]", "return 0", l, 1)))
    else:
        if re.match(r"(exit|return) [12]\b", s) or re.search(r"\|\|\s*(exit|return) [12]\b|;\s*(exit|return) [12]\b|&&\s*(exit|return) [12]\b", s):
            cands.append((i, re.sub(r"\b(exit|return) ([12])\b", r"\1 0", l)))
if len(cands) > MAX:
    step = len(cands) / MAX; cands = [cands[int(k * step)] for k in range(MAX)]
cmd = (["python3", f, "--self-test"] if py else ["bash", f, "--self-test"])
if len(sys.argv) > 3: cmd = sys.argv[3].split()
print(f"== {f}: {len(cands)} mutants ({stop} self-test lines excluded)")
for i, new in cands:
    M = list(L); M[i] = new; open(p, "w").write("\n".join(M))
    env = dict(os.environ, PYTHONPATH="tests/hastub", HPO_PLANDATA=T + "/../pd", PYTHONDONTWRITEBYTECODE="1",
               PYTHONPYCACHEPREFIX=tempfile.mkdtemp(prefix="pyc-", dir=T + "/.."))
    try:
        r = subprocess.run(cmd, cwd=T, capture_output=True, text=True, timeout=int(os.environ.get("TO", "300")), env=env)
        last = ((r.stdout + r.stderr).strip().splitlines() or [""])[-1][:110]
        tag = "SURVIVED" if r.returncode == 0 else "killed"
        print(f"{tag} {f}:{i+1} rc={r.returncode} :: {L[i].strip()[:90]} || {last}")
    except subprocess.TimeoutExpired:
        print(f"TIMEOUT {f}:{i+1} :: {L[i].strip()[:90]}")
    finally:
        open(p, "w").write(orig)
