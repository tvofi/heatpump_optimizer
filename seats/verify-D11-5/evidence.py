#!/usr/bin/env python3
"""Evidence table for own_gate.py / own_verdict.py: every evidence ref (any name) whose commit is dated 2026-12-15 or later,
with its commit message and its root-level *.md text. Run: python3 evidence.py <workdir> (after fetch_inputs.sh) -> <workdir>/evidence.json"""
import json, subprocess, sys, os, re
W = sys.argv[1]; G = W + "/ev.git"
def git(*a, inp=None): return subprocess.run(["git", "-C", G, *a], input=inp, capture_output=True, text=True, errors="replace")
rows = [l.split("\t") for l in git("for-each-ref", "--format=%(refname)\t%(objectname)\t%(*objectname)\t%(committerdate:unix)%(*committerdate:unix)").stdout.splitlines()]
new = {}
for r, o, d, t in rows:
    if t and int(t) >= 1797292800: new.setdefault(d or o, [int(t), []])[1].append(r)   # 2026-12-15T00:00Z
shas = list(new)
print("RESULT refs_dated=%d of %d" % (len(shas), len(rows)), flush=True)
# trees: fetch root trees for the dated commits only, then the root *.md blobs, both in bulk
def bulk(objs, tag):
    objs = sorted(set(objs))
    for i in range(0, len(objs), 800):
        p = git("-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "--no-tags", "--no-write-fetch-head", "--filter=tree:0", "--stdin", "origin", inp="\n".join(objs[i:i+800]) + "\n")
        if p.returncode: print("BULK-FAIL", tag, i, p.stderr[:200])
info = git("log", "--no-walk=unsorted", "--stdin", "--format=%H %T", inp="\n".join(shas)).stdout.split("\n")
tree = dict(l.split() for l in info if l)
bulk(tree.values(), "tree")
blobs = {}
for s in shas:
    for l in git("ls-tree", tree[s]).stdout.splitlines():
        m = re.match(r"\d+ blob (\w+)\t(.*)", l)
        if m and re.search(r"(verdict|result|receipt|review|report).*\.(md|txt|json)$", m[2], re.I): blobs.setdefault(s, []).append((m[2], m[1]))
bulk([b for v in blobs.values() for _, b in v], "blob")
out = []
for s in shas:
    out.append({"sha": s, "t": new[s][0], "refs": new[s][1], "msg": git("log", "-1", "--format=%B", s).stdout,
                "files": {n: git("cat-file", "-p", b).stdout[:200000] for n, b in blobs.get(s, [])}})
json.dump(out, open(W + "/evidence.json", "w"))
print("RESULT evidence=%d with_files=%d" % (len(out), len(blobs)))
