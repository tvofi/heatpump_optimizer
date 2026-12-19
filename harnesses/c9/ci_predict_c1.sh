#!/usr/bin/env bash
# D5 c9: comment claims in tools/pr/ci_predict.py contradicted by the executed code.
# Key: (a) the JOB comment names the one arm key whose value gate.REQUIRED does not pin;
#      the executed set is {k : JOB[k] not in any gate.REQUIRED value}. Contradiction when
#      the backticked key the comment names is not exactly that set.
#      (b) the privacy_preds docstring states how many tracked files cite the root-cause role
#      contract; the executed count is `git ls-files`-tracked files containing
#      "roles/root-cause.md". Contradiction when the stated number differs.
# usage: bash ci_predict_c1.sh <tree root>   -> RESULT ci_predict_c1_contradicted=<n>
set -euo pipefail
R=${1:?tree root}
cd "$R"
PYTHONPATH=tests/hastub python3 - <<'PY'
import re, subprocess, sys
sys.path[:0] = ["tools/ci", "tools/pr"]
import gate, ci_predict
src = open("tools/pr/ci_predict.py", encoding="utf-8").read().splitlines()
bad = 0
# (a)
req = {v for t in gate.REQUIRED.values() for v in t}
unpinned = sorted(k for k, v in ci_predict.JOB.items() if v not in req)
line = next(l for l in src if "gate.REQUIRED pins every value but" in l)
named = re.findall(r"but `([^`]+)`", line)
ok = sorted(named) == unpinned
print(f"(a) comment names {named}; executed unpinned JOB keys {unpinned}: {'ok' if ok else 'CONTRADICTED'}")
bad += not ok
# (b)
doc = " ".join(src[src.index(next(l for l in src if "def privacy_preds" in l)):][:12])
m = re.search(r"which (\d+) tracked files cite", doc)
files = subprocess.run(["git", "ls-files", "-z"], capture_output=True, text=True).stdout.split("\0")
if not any(files):
    files = [str(p) for p in __import__("pathlib").Path(".").rglob("*") if p.is_file()]
n = 0
for f in files:
    try:
        if "roles/root-cause.md" in open(f, encoding="utf-8", errors="ignore").read():
            n += 1
    except (IsADirectoryError, FileNotFoundError):
        pass
stated = int(m.group(1)) if m else None
ok = stated == n
print(f"(b) docstring states {stated} citing files; executed count {n}: {'ok' if ok else 'CONTRADICTED'}")
bad += not ok
print(f"RESULT ci_predict_c1_contradicted={bad}")
PY
