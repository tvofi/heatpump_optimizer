"""Every claim with its job text -> briefs.json: [{job, utc, seat, text}] (job texts from the claim commits' trees)."""
import json, re, subprocess, sys
repo, out = sys.argv[1:]
def sh(*a, inp=None):
    return subprocess.run(a, cwd=repo, capture_output=True, text=True, input=inp).stdout
rows, want = [], {}
for l in sh("git", "for-each-ref", "--format=%(objectname)%09%(creatordate:unix)%09%(contents:subject)", "refs/x").splitlines():
    c, t, s = l.split("\t", 2)
    m = re.match(r"claim (\S+) (\S+) \d+ \d+(?: seat=(\w+))?", s)
    if m and m[2] >= "2026-12-28":
        rows.append(dict(c=c, job=m[1], utc=m[2], seat=m[3]))
for r in rows:
    r["blob"] = None
    for l in sh("git", "ls-tree", r["c"]).splitlines():
        meta, name = l.split("\t", 1)
        n = re.sub(r"^\d{3}-", "", name[:-3])
        if n == r["job"] or name[:-3] == r["job"]:
            r["blob"] = meta.split()[2]
blobs = sorted({r["blob"] for r in rows if r["blob"]})
for i in range(0, len(blobs), 300):  # fetch the missing ones together
    subprocess.run(["git", "fetch", "-q", "--no-tags", "--no-write-fetch-head", "--filter=blob:none", "origin", *blobs[i:i+300]], cwd=repo, capture_output=True)
for r in rows:
    r["text"] = sh("git", "cat-file", "blob", r["blob"]) if r["blob"] else ""
json.dump(rows, open(out, "w"))
print(len(rows), "claims since 28 Dec;", sum(1 for r in rows if r["seat"]), "with seat;", sum(1 for r in rows if not r["text"]), "without text;", len({r["seat"] for r in rows}), "seats")
import collections
print(collections.Counter(re.split(r"-", re.sub(r"^\d+-", "", r["job"]))[0] for r in rows).most_common(20))
