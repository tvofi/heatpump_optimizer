#!/usr/bin/env python3
"""Verifier D11-late, s2-05: friction ids per merged pull, recounted from the raw bodies/comments, and where each unrecorded key is named.
A pull counts once per key when an entry `- <id>: <event>: text` of its body's `## Friction` section starts with the key.
Record = any file under dev/audit/rca, dev/governance/decisions, dev/audit/config/bugclasses.json, or RULINGS/HANDOVER, naming it at <ref>.
Null keys: two keys the finder calls recorded must be found by the same search. Offline. Run: friction_recount.py --cache DIR --repo R --ref SHA"""
import argparse, collections, json, pathlib, re, subprocess
p = argparse.ArgumentParser(); [p.add_argument(x, required=True) for x in ("--cache", "--repo", "--ref")]; a = p.parse_args()
C = pathlib.Path(a.cache); K = "prepr-closures seat-identity absorb-verify frugal-routing carry-audit fixer-step-2 features-freeze".split()
pr = collections.defaultdict(set); bl = collections.defaultdict(set); every = collections.defaultdict(set)
for f in C.glob("*.pull.json"):
    n = int(f.name.split(".")[0]); q = json.loads(f.read_text())
    T = [q["body"] or ""] + [c["body"] or "" for k in ("comments", "reviews") for c in json.loads((C / f"{n}.{k}.json").read_text())]
    s = re.search(r"^## Friction[^\n]*\n(.*?)(?=^## |\Z)", (q["body"] or "").replace("\r", ""), re.S | re.M)
    for w in re.findall(r"^[-*]?\s*`?([A-Za-z.][\w.#/-]*)`?\s*:\s*`?(?:unclear|contradiction|unenforced|stale|cost)`?\s*:", s.group(1) if s else "", re.M):
        every[w].add(n)
        for k in K:
            if w == k: pr[k].add(n)
    for t in T:
        for l in t.split("\n"):
            m = re.match(r"\W*Fix review: blocked [0-9a-f]+ ([\w-]+)", l)
            if m: bl[m.group(1)].add(n)
g = lambda *x: subprocess.run(["git", "-C", a.repo, *x], capture_output=True, text=True).stdout
for k in K:
    r = g("grep", "-lwF", "-e", k, a.ref, "--", "dev/audit/rca", "dev/governance/decisions", "dev/audit/config/bugclasses.json", "dev/programme/RULINGS.md", "dev/programme/HANDOVER.md").split()
    print(f"RESULT {k} friction_pulls={len(pr[k])} blocked_class_pulls={len(bl[k])} union={len(pr[k] | bl[k])} named_in={[x.split(':', 1)[1] for x in r]}")
print("INFO top friction ids", sorted(((len(v), k) for k, v in every.items()), reverse=True)[:14]); print("INFO top blocked classes", sorted(((len(v), k) for k, v in bl.items()), reverse=True)[:14])
