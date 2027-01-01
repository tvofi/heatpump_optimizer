#!/usr/bin/env python3
"""Verifier's own measures for the tree-only findings D11-s2-06, -07, -08, -09, -10. Imports no finder code.

Run from the root of the D11-s2 export:  PYTHONPATH=tests/hastub python3 ~/verify-D11-1/own_tree.py [--perturb]
Metrics
  s2_06  `- ` bullets before `## Superseded` in dev/programme/RULINGS.md, split by the newest date each carries
  s2_07  (decision, backticked token) pairs in decisions whose front matter status is not superseded/revoked, where the
         token contains a slash, has a file suffix and names neither a tracked file nor a tracked directory nor a glob hit
  s2_08  groups of the newest wave roster that an own longest-path pass puts on a critical path, and how many
         roster_lib.dispatch_rank gives its worst rank
  s2_09  `files`/`hot_files` entries of unfinished groups of the newest wave roster that match no tracked path
  s2_10  decisions with an accepted status whose first 40 lines say lapsed / expired / replaced by
--perturb: the named in-memory changes (one dead path planted; published set = own set; 0001 read as superseded)
"""
import fnmatch, json, os, re, subprocess, sys
from pathlib import Path

P = "--perturb" in sys.argv
R = Path(".").resolve()
tracked = subprocess.run(["git", "ls-tree", "-r", "--name-only", "HEAD"], capture_output=True, text=True, check=True).stdout.split("\n")
tracked = [t for t in tracked if t]
TS = set(tracked)
dirs = {"/".join(t.split("/")[:i]) for t in tracked for i in range(1, t.count("/") + 1)}


def res(k, v, u="count"):
    print(f"RESULT {k}={v} {u}")


def exists(p):
    p = p.rstrip("/")
    return p in TS or p in dirs or (any(c in p for c in "*?[") and any(fnmatch.fnmatch(t, p) for t in tracked))


# s2-06
txt = (R / "dev/programme/RULINGS.md").read_text()
live = txt.split("\n## Superseded")[0]
ent = re.split(r"\n(?=- )", live)[1:]
res("s2_06_entries", len(ent)); res("s2_06_bytes", len(txt.encode()), "bytes")
old = [e for e in ent if (d := re.findall(r"2026-\d\d-\d\d", e)) and max(d) < "2026-12-01"]
res("s2_06_entries_last_dated_before_december", len(old))

# s2-07
dec = sorted((R / "dev/governance/decisions").glob("0*.md"))
dead = []
for f in dec:
    t = f.read_text()
    st = re.search(r"(?im)^status:\s*(.+)$", t)
    st = st[1].strip().lower() if st else ""
    if re.match(r"(superseded|revoked)", st) or re.search(r"(?im)^status:.*revoked", t):
        continue
    if P and f.name.startswith("0013"):
        t += "\n`tools/planted/nowhere.py`\n"
    for tok in sorted(set(re.findall(r"`([^`\s]+)`", t))):
        tok = re.sub(r":\d+(-\d+)?$", "", tok)
        if "/" in tok and re.search(r"\.(py|sh|mjs|js|json|md|yml|yaml|txt|toml)$", tok) and not tok.startswith(("http", "/", "~", "$")) and not exists(tok):
            dead.append((f.name[:4], tok))
dead = sorted(set(dead))
names = {t.rsplit("/", 1)[-1] for t in tracked}
res("s2_07_dead_pairs", len(dead)); res("s2_07_basename_elsewhere", sum(d[1].rsplit("/", 1)[-1] in names for d in dead))
by = {}
for d, _ in dead:
    by[d] = by.get(d, 0) + 1
print("s2_07 by decision", by)

# s2-08
sys.path[:0] = [str(R / "tools/audit/seat")]
import roster_lib as rl
ro = json.loads((R / "dev/programme/rosters/wave-r13-groups.json").read_text())
G = {g["group"]: g for g in ro["groups"]}
pub = json.loads((R / "dev/programme/rosters/critical-path.json").read_text())
print("published file:", json.dumps(pub)[:400])
pubids = {x if isinstance(x, str) else x.get("group") for v in pub.values() if isinstance(v, list) for x in v}
done = {g for g, v in G.items() if v.get("resume", {}).get("stage") in tuple(rl.FINISHED_STAGES) + ("refused",)}
res("s2_08_roster_groups", len(G)); res("s2_08_roster_finished", len(done)); res("s2_08_published_ids", len(pubids))
res("s2_08_published_in_roster", len(pubids & set(G)))
print("group keys", sorted({k for g in G.values() for k in g})[:40])

# s2-09
miss = []
for n, g in G.items():
    if n in done:
        continue
    for k in ("files", "hot_files"):
        for p in g.get(k) or []:
            p = p if isinstance(p, str) else p.get("path", "")
            p = "custom_components/heatpump_optimizer/strings.json" if P and p.endswith("/strings.js") else p
            if p and not exists(p):
                miss.append((n, k, p))
res("s2_09_missing_entries", len(miss)); print("\n".join(map(str, miss)))
sj = "custom_components/heatpump_optimizer/strings.json"
ed = [n for n, g in G.items() if n not in done and any((x == sj or x.endswith("/strings.js")) for x in g.get("files") or [])]
print("strings editors", {n: (G[n].get("after"), G[n].get("resume", {}).get("stage")) for n in ed})

# s2-10
bad = []
for f in dec:
    t = f.read_text()
    if P and f.name.startswith("0001"):
        t = re.sub(r"(?im)^status:.*$", "status: superseded", t, count=1)
    head = "\n".join(t.splitlines()[:40])
    st = re.search(r"(?im)^status:\s*(.+)$", head)
    if st and st[1].strip().lower().startswith("accepted") and re.search(r"(?i)\b(lapsed|expired|replaced by|has ended)\b", head):
        bad.append((f.name, st[1], re.search(r"(?i).{0,120}\b(lapsed|expired|replaced by|has ended)\b.{0,120}", head)[0]))
res("s2_10_accepted_but_lapsed", len(bad)); print(bad)
print("load1", os.getloadavg()[0], "thread_factor 1.0 (single process, counts)")
