#!/usr/bin/env python3
"""push_state.py: everything a successor needs to resume the pass on any machine, on the s1-twin ref.

resume/code/*            the runners and tools, machine paths and host names replaced by @WORDS@ (see STATE.md)
resume/order.json, left.tsv, sites.json.gz, data.tar.gz (base, seatmap, early, line traces, comparison rows)
"""
import gzip, io, os, re, subprocess, sys, tarfile
from pathlib import Path
H = "@OWNER@"
sys.path.insert(0, H)
import push_rows as P

S = Path("@SCRATCH@")
BOX = S / "final"
WORDS = [("@SCRATCH@", "@SCRATCH@"),
         ("@CLONE@", "@CLONE@"),
         ("@OWNER@", "@OWNER@"),
         ("@TREES@", "@TREES@"), ("@ROOT@", "@ROOT@"), ("@BOX@", "@BOX@"),
         ("@SECOND@", "@SECOND@"), ("@SECONDVENV@", "@SECONDVENV@"),
         ("@FIRSTHOST@", "@FIRSTHOST@"), ("@SECONDHOST@", "@SECONDHOST@"),
         ("@MAIL@", "@MAIL@")]
BAD = re.compile(r"/Users/|/private/tmp|/srv/|/dev/shm/|@FIRSTHOST@|@SECONDHOST@|/home/")


def clean(t):
    for a, b in WORDS:
        t = t.replace(a, b)
    return t


def gz(b):
    return gzip.compress(b, 9, mtime=0)


files = {}
code = {}
for d in (BOX / "bin", S, Path(H)):
    for f in sorted(d.glob("*")):
        if f.suffix in (".py", ".sh") and f.is_file():
            code[f.name] = f.read_text()
code.pop("d3_runner.skipping.py", None)
for n, t in code.items():
    t = clean(t)
    m = BAD.search(t) if n != "push_state.py" and n != "push_rows.py" else None
    if m:
        print("path left in", n, t[max(0, m.start() - 20):m.end() + 40].replace("\n", " | "))
        t = BAD.sub("@PATH@/", t)
    files["resume/code/" + n] = t.encode()
W = BOX / "work"
files["resume/order.json"] = (W / "order.json").read_bytes()
files["resume/left.tsv"] = (W / "left.tsv").read_bytes()
files["resume/sites.json.gz"] = gz((W / "sites.json").read_bytes())
b = io.BytesIO()
with tarfile.open(fileobj=b, mode="w") as t:
    for f in sorted(W.rglob("*")):
        r = str(f.relative_to(W))
        if f.is_file() and r not in ("order.json", "left.tsv", "sites.json", "rows.jsonl"):
            data = clean(f.read_text()).encode()
            i = tarfile.TarInfo(r)
            i.size = len(data)
            t.addfile(i, io.BytesIO(data))
files["resume/data.tar.gz"] = gz(b.getvalue())

ref = "refs/heads/handoff-wip/finder-r13-D3-s1-twin"
tip = P.git("ls-remote", "origin", ref).split("\t")[0]
P.git("fetch", "-q", "--no-tags", "origin", ref)
env = {"GIT_INDEX_FILE": str(S / "state.index")}
P.git("read-tree", tip, env=env)
for p, data in files.items():
    blob = subprocess.run(["git", "-C", P.REPO, "hash-object", "-w", "--stdin"], input=data,
                          capture_output=True, check=True).stdout.decode().strip()
    P.git("update-index", "--add", "--cacheinfo", f"100644,{blob},seats/D3-s1-twin/{p}", env=env)
c = P.git("commit-tree", P.git("write-tree", env=env), "-p", tip, "-m",
          "round 13 D3-s1-twin: state for resuming the pass", env=P.ID)
P.git("push", "-q", "origin", f"{c}:{ref}")
print(c, {k: len(v) for k, v in files.items() if "code/" not in k}, len(code), "code files")
