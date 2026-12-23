#!/usr/bin/env python3
"""Verifier harness, D13-s1-02/03/04: own population and own readers, no production code.
Population: first-parent merge commits of v10.0.0..baseline whose subject git records as a PR merge (from git alone),
beside the finder's API population. Usage: python3 v_s1cov.py <repo> <window.json>"""
import sys, json, re, subprocess, collections
repo, win = sys.argv[1:3]; W = json.load(open(win)); P = W["prs"]
log = subprocess.run(["git","-C",repo,"log","--first-parent","--format=%H%x09%P%x09%s",f"v10.0.0..{W['baseline']}"],capture_output=True,text=True).stdout.splitlines()
g = {}
for l in log:
    s, par, sub = l.split("\t", 2)
    m = re.match(r"Merge pull request #(\d+) from \S+?/(\S+)", sub) or re.search(r"\(#(\d+)\)$", sub)
    if m: g[m[1]] = s
print("commits", len(log), "git_prs", len(g), "api_prs", len(P), "git_only", sorted(set(g)-set(P)), "api_only", len(set(P)-set(g)), sorted(set(P)-set(g))[:10])
first = re.compile(r"^Fix review:\s*(merge|blocked)\b")
def lane(p):
    b, a = p["branch"], p["author"]
    return "record" if re.match(r"records?/", b) else "absorb" if b == "handoff/selftest-absorb" else "dependabot" if a.startswith("dependabot") else "other"
unc = {n: p for n, p in P.items() if not any(l["line"] and first.match(l["line"]) for l in p["lines"])}
print("uncovered", len(unc), collections.Counter(lane(p) for p in unc.values()), "of", collections.Counter(lane(p) for p in P.values()))
rows = collections.Counter(); emb = []
for n, p in unc.items():
    q = [(l["origin"], l["by"], w, h, l["at"]) for l in p["lines"] for w, h in l["inner"] if h]
    if q:
        last = q[-1]; ok = any(x[2] == "merge" and x[3] == p["head"] for x in q)
        emb.append((int(n), lane(p), ok, p["merged_at"][:10], sorted({(x[0], x[1]) for x in q}))); rows[(lane(p), "merge verdict at merged head" if ok else "not at merged head")] += 1
print("embedded", len(emb), dict(rows))
print("by poster", collections.Counter(str(e[4]) for e in emb)); print("dates", sorted(collections.Counter(e[3] for e in emb).items())); print([e[0] for e in emb])
typ = re.compile(r"^([a-z]+)(\([^)]*\))?!?:", re.I)
t = collections.Counter((typ.match(p["title"]) or [None, "(untyped)"])[1].lower() for p in P.values())
print("types", t.most_common(12)); 
print("untyped by lane", collections.Counter(lane(p) for p in P.values() if not typ.match(p["title"])), "untyped uncovered other", sum(1 for p in unc.values() if lane(p)=="other" and not typ.match(p["title"])))
print("untyped title heads", collections.Counter(re.split(r"[-: ]", p["title"])[0] for p in P.values() if not typ.match(p["title"])).most_common(8))
print("uncovered other, none quoted", [(n, p["title"][:60], p["merged_at"][:10]) for n, p in unc.items() if lane(p)=="other" and int(n) not in [e[0] for e in emb]])
st = collections.Counter()
for n, p in unc.items():
    if lane(p) != "other": st[(lane(p), "|".join(sorted({f"{s}:{u}" for s, u, _ in p["review_states"]})) or "no review")] += 1
print("substitute approvals", dict(st))
