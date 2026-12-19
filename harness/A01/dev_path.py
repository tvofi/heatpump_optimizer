#!/usr/bin/env python3
"""D5 S1 harness (A01): the developer reader path ("run the tests") over the 10 reader documents.

For each document: does it carry a test command (``tests/run.sh`` or
``python tests/<x>.py``) or a link that resolves to tests/README.md or
dev/README.md (the two files that carry one)? A document that addresses
contributors (CONTRIBUTING.md) and offers neither is a dead end for the
developer. Each linked target is checked to exist and to carry a command whose
script exists (git ls-files). Key: link resolution + file existence.
Run from the repo root:  python3 dev_path.py --root .
"""
import argparse, os, re, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
os.chdir(a.root)
tracked = set(subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.split())
DOCS = ["README.md"] + ["docs/%s.md" % n for n in ("CONTRIBUTING", "architecture", "automations", "configuration",
        "dashboard-card", "ecl110", "heat-curve", "how-it-works", "setup")]
CMD = re.compile(r"(\./)?tests/run\.sh|python3? tests/\w+\.py")
TARGETS = ("tests/README.md", "dev/README.md")
reach = {}
for f in DOCS:
    t = open(f).read()
    cmd = bool(CMD.search(t))
    links = []
    for m in re.finditer(r"\]\(([^)#\s]+)", t):
        p = os.path.normpath(os.path.join(os.path.dirname(f), m.group(1)))
        if p in TARGETS and p in tracked:
            links.append(p)
    reach[f] = (cmd, sorted(set(links)))
    print("%-26s command=%s links=%s" % (f, cmd, reach[f][1]))
for tgt in TARGETS:
    t = open(tgt).read()
    cmds = [m.group(0) for m in CMD.finditer(t)][:1]
    for c in cmds:
        script = c.split()[-1].lstrip("./")
        print("TARGET %s first command %r script tracked=%s" % (tgt, c, script in tracked))
dead = [f for f in ("docs/CONTRIBUTING.md",) if not reach[f][0] and not reach[f][1]]
print("RESULT docs_with_test_route=%d" % sum(1 for v in reach.values() if v[0] or v[1]))
print("RESULT contributing_dead_end=%d" % len(dead))
