#!/usr/bin/env python3
"""A13 harness: session-start.sh's header names the distance lines "the fifth and sixth lines".

Run from the repo root:  python3 <this> --root .
Runs .claude/hooks/session-start.sh's report (HPO_SEAT_ROLE unset, HPO_PREFIX pointed at an
empty dir so the toolchain line is n/a, no git config written: GIT_CONFIG_GLOBAL and a throwaway
clone are not needed because only the printed order is read) and finds the 1-based line numbers
of `behind main:` and `origin/main at:`. Reads the ordinal words the header comment gives them.
Key: the order the executed hook prints. RESULT ordinal_mismatch = number of the two distance
lines whose printed position differs from the header's ordinal (0 = the comment is true).
"""
import argparse, os, re, subprocess, tempfile
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root)
hook = os.path.join(root, ".claude/hooks/session-start.sh")
src = open(hook).read()
words = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7}
m = re.search(r"#\s+being BEHIND main\s+The (\w+) and (\w+) lines", src)
claimed = (words[m.group(1)], words[m.group(2)])
# Extract and run only report() so no install side effect matters: define a git wrapper
# that refuses `config` writes, so the driver installer cannot touch any config.
with tempfile.TemporaryDirectory() as td:
    shim = os.path.join(td, "git")
    real = subprocess.check_output(["bash", "-c", "command -v git"], text=True).strip()
    open(shim, "w").write(f'#!/bin/sh\nfor a in "$@"; do case "$a" in --install*|--add|--unset*) exit 1;; esac; done\n'
                          f'if [ "$1" = config ] && [ "$2" != --get ]; then exit 1; fi\nexec {real} "$@"\n')
    os.chmod(shim, 0o755)
    body = src.split("\nreport\n")[0]            # everything before the main-path call
    body = body.replace('python3 tests/env_drift.py --install-merge-driver', 'true') \
               .replace('python3 tools/merge/ledger_merge.py --install', 'true')
    prog = body + "\nreport\n"
    env = dict(os.environ, PATH=td + ":" + os.environ["PATH"], HPO_PREFIX=os.path.join(td, "none"),
               CLAUDE_PROJECT_DIR=root)
    env.pop("HPO_SEAT_ROLE", None)
    out = subprocess.run(["bash", "-c", prog], cwd=root, capture_output=True, text=True, env=env).stdout
lines = out.splitlines()
pos = {}
for i, l in enumerate(lines, 1):
    if l.startswith("behind main:"): pos["behind"] = i
    if l.startswith("origin/main at:"): pos["tip"] = i
print(f"printed {len(lines)} lines; behind main at line {pos.get('behind')}, origin/main at line {pos.get('tip')}; header says {claimed}")
mis = int(pos.get("behind") != claimed[0]) + int(pos.get("tip") != claimed[1])
print(f"RESULT ordinal_mismatch={mis}")
print(f"RESULT report_lines={len(lines)}")
