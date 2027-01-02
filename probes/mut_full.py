#!/usr/bin/env python3
"""Some mutants of mut.py against whole scripts of the suite, for what the group's own checks do not see.

  python3 mut_full.py TREE "NAME-PART;NAME-PART" SCRIPT [SCRIPT ...]      TREE is a spare checkout of the head
"""
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mut  # noqa: E402

TREE, WHICH, SCRIPTS = os.path.abspath(sys.argv[1]), sys.argv[2].split(";"), sys.argv[3:]


def failed(script):
    env = dict(os.environ, PYTHONPATH=os.pathsep.join((os.path.join(TREE, "tests"), os.path.join(TREE, "tests/hastub"))))
    began = time.time()
    try:
        out = subprocess.run([sys.executable, *script.split()], cwd=TREE, env=env, capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        return {"ran over 900 s"}, 900.0
    fails = {re.sub(r"\s+\[.*", "", x.strip()[5:])[:170] for x in out.stdout.splitlines() if re.match(r"\s*FAIL\b", x)}
    return fails | ({f"rc {out.returncode}: " + (out.stderr.strip().splitlines() or ["?"])[-1][:120]} if out.returncode and not fails else set()), time.time() - began


NULL = {}
for script in SCRIPTS:
    NULL[script], took = failed(script)
    print(f"null: {script}: {len(NULL[script])} fail as the head stands, {took:.0f} s {sorted(NULL[script])[:2]}", flush=True)
for what, path, old, new, _s in mut.MUTANTS:
    if not any(part in what for part in WHICH):
        continue
    full = os.path.join(TREE, path)
    text = open(full).read()
    assert text.count(old) == 1, what
    open(full, "w").write(text.replace(old, new))
    try:
        for script in SCRIPTS:
            got = failed(script)[0] - NULL[script]
            print(f"{'killed  ' if got else 'SURVIVED'} {what} by {script}" + (f" <- {len(got)}: {sorted(got)[0]}" if got else ""), flush=True)
            if got:
                break
    finally:
        open(full, "w").write(text)
