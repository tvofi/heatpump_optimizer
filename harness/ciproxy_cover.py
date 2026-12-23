#!/usr/bin/env python3
"""Verifier D11-late, s2-01: of the merges with no green `gate`, how many had a stand-in CI verdict at the merged head?
The stand-in is a git ref refs/heads/ciproxy/<PR>-<sha8>[suffix] whose RESULT.md carries `VERDICT: PASS`; committer date must
precede the merge. Git only, no API. Null input: the same lookup over merges WITH a green gate (stand-ins should be rare there).
Rows: own_merges.py's rows.json. Run: python3 ciproxy_cover.py --repo <checkout> --rows rows.json"""
import argparse, collections, json, re, subprocess
p = argparse.ArgumentParser(); p.add_argument("--repo", required=True); p.add_argument("--rows", required=True); a = p.parse_args()
g = lambda *x: subprocess.run(["git", "-C", a.repo, *x], capture_output=True, text=True).stdout
refs = [l.split("\t") for l in g("ls-remote", "origin", "refs/heads/ciproxy/*", "refs/heads/*/ciproxy/*", "refs/heads/handoff/ciproxy*").splitlines()]
print(f"RESULT ciproxy_refs={len(refs)} refs", [r[1][11:] for r in refs[:4]])
want = collections.defaultdict(list)
for s, r in refs:
    m = re.search(r"ciproxy[/-](\d+)-([0-9a-f]{7,40})", r)
    if m: want[int(m.group(1))].append((m.group(2), s, r))
R = json.load(open(a.rows)); need = {s for q in R for h, s, r in want.get(q["n"], [])}
need = list(need)
for i in range(0, len(need), 60): g("fetch", "-q", "--depth=1", "origin", *need[i:i + 60])
def cover(q):
    best = "none"
    for h, s, r in want.get(q["n"], []):
        if not q["h"].startswith(h): best = "other-head" if best == "none" else best; continue
        t = g("show", "-s", "--format=%ct", s).strip(); body = g("show", f"{s}:RESULT.md")
        m = re.search(r"VERDICT:\W*(\w+)", body); v = m.group(1) if m else "unreadable"
        import datetime as d
        late = t and int(t) > d.datetime.fromisoformat(q["t"].replace("Z", "+00:00")).timestamp()
        x = v + ("-after-merge" if late else "")
        if x == "PASS": return x
        best = x
    return best
for name, S in (("no_green_gate", [q for q in R if not q["green"]]), ("green_gate_null", [q for q in R if q["green"]])):
    c = collections.Counter(); who = collections.defaultdict(list)
    for q in S: v = cover(q); c[v] += 1; who[v].append(q["n"])
    print(f"RESULT {name}={len(S)} pulls; stand-in at merged head: {dict(c)}")
    if name == "no_green_gate":
        for v in who: print("INFO", v, who[v])
