#!/usr/bin/env python3
"""A13 harness: stop-selfcheck.sh says that without the end-to-end cases, an `exit 0`
mutant "leaves N of N passing". Is N the number of non-end-to-end cases its self-test runs?

Run from the repo root:  python3 <this> --root .
Executes `bash .claude/hooks/stop-selfcheck.sh --self-test` (it builds its own scratch repo
under mktemp; nothing in the checkout is written), counts the result lines that are not
END TO END / WIRED cases (the helper-only cases the comment means), and reads N from the
comment. Key: the executed self-test's own case lines.
RESULT count_gap = |helper cases run - N|  (0 = the comment is true)
"""
import argparse, os, re, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root)
hook = os.path.join(root, ".claude/hooks/stop-selfcheck.sh")
src = open(hook).read()
m = re.search(r"leaves (\d+) of (\d+) passing", src)
n = int(m.group(1))
out = subprocess.run(["bash", hook, "--self-test"], cwd=root, capture_output=True, text=True).stdout
cases = [l for l in out.splitlines() if re.match(r"^  (ok|FAIL) ", l)]
helper = [l for l in cases if "END TO END" not in l and "WIRED" not in l]
print(f"self-test cases {len(cases)}, helper-only {len(helper)}, comment says {n} of {m.group(2)}")
print(f"RESULT count_gap={abs(len(helper) - n)}")
print(f"RESULT helper_cases={len(helper)}")
