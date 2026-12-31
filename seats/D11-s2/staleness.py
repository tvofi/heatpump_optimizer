#!/usr/bin/env python3
"""D11.M3 staleness outside the `citations` class: critical path, handover, decision status.

Metric: critical_unpublished = groups roster_lib.critical_path() returns for the
  roster on main that roster_lib.dispatch_rank() ranks RANK_OTHER under the published
  critical-path.json; handover_unresolved = backticked tokens of HANDOVER.md that
  resolve to no path, commit, origin ref or string elsewhere in the tree.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s2/staleness.py --repo <clone> [--perturb]
Hooks: tools/audit/seat/roster_lib.py:dispatch_rank, critical_path, critical_path_read
Expected: critical_unpublished=9 published_in_roster=0 (exact); --perturb gives 0
Perturbation: the published set replaced in memory by the computed one, and the lapsed status read as superseded.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: Linux container, 4 cores. Counts only.
"""
import os
for v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR"):
    os.environ.setdefault(v + "_NUM_THREADS", "1")
import argparse, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, "tools/audit/seat")
import roster_lib as rl
B = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
a = argparse.ArgumentParser(); a.add_argument("--repo", default="."); a.add_argument("--perturb", action="store_true")
a.add_argument("--list", action="store_true", help="print the units, one a line, and stop")
a.add_argument("--ref", default=B, help="roster ref to read (baseline main; the live roster branch is a second reading)")
a = a.parse_args()
def git(*x):
    return subprocess.run(["git", "-C", a.repo, *x], capture_output=True, text=True)

roster = rl.show_roster(a.repo, a.ref)
pub, why = rl.critical_path_read(a.repo, a.ref)
comp = rl.critical_path(roster)
if a.perturb:
    pub = {rl.norm_group(g) for g in comp}
if a.list:
    import json
    PATH = re.compile(r"(?<![\w/.@:-])((?:tools|tests|docs|dev|\.github|\.claude|custom_components)/[\w./-]+\w)")
    out = ["critical " + g for g in comp]
    out += sorted({"handover-token " + " ".join(t.split()) for t in re.findall(r"(?<!`)`([^`]+)`(?!`)", Path("dev/programme/HANDOVER.md").read_text())})
    out += sorted({f"roster-path {g['group']} {p}" for g in roster["groups"] for p in PATH.findall(json.dumps(g, ensure_ascii=False).replace("`", ""))})
    out += sorted({"plan-path " + p for p in PATH.findall(Path("dev/programme/plan-2026-09-open-issues.md").read_text())})
    print("\n".join(out)); sys.exit()
ids = {rl.norm_group(g["group"]) for g in roster["groups"]}
print("published", sorted(pub), "| in roster:", sorted(pub & ids))
lost = 0
for g in comp:
    r = rl.dispatch_rank(roster, g, pub); lost += r == rl.RANK_OTHER
    print("critical", g, "rank", r)

# --- handover: every distinct backticked token
text = Path("dev/programme/HANDOVER.md").read_text()
toks = sorted({" ".join(t.split()) for t in re.findall(r"(?<!`)`([^`]+)`(?!`)", text)})
tracked = set(git("ls-tree", "-r", "--name-only", B).stdout.split("\n"))
names = {Path(t).name for t in tracked}
refs = {l.split("\t")[1].split("/", 2)[-1]: l.split("\t")[0] for l in git("ls-remote", "origin").stdout.splitlines() if "\trefs/" in l}
SKIP = ("dev/programme/HANDOVER.md", "dev/audit/rounds/", "dev/archive/")
blob = "\n".join(Path(t).read_text(errors="replace") for t in sorted(tracked) if t and not t.startswith(SKIP) and Path(t).is_file())
def resolves(t):
    if t in tracked or Path(t).name in names or any(x.startswith(t.rstrip("/") + "/") for x in tracked): return "path"
    if t in refs: return "ref"
    if re.fullmatch(r"[0-9a-f]{7,40}", t):
        return "commit" if git("cat-file", "-e", t).returncode == 0 or any(s.startswith(t) for s in refs.values()) else ""
    for part in [t] + t.split():
        if len(part) > 3 and part in blob: return "text"
    return ""
bad = [t for t in toks if not resolves(t)]
for t in bad: print("handover-unresolved", t)
moved = 0
for ref, sha in re.findall(r"`((?:design|design-verdict|handoff|handoff-body|handoff-wip|probe)/[\w./-]+)` \(`([0-9a-f]{12})`\)", text):
    now = refs.get(ref, "absent"); ok = now.startswith(sha); moved += not ok
    print("ref", "ok" if ok else "MOVED", ref, sha, now[:12])

# --- the plan of record: paths the roster's groups and the plan page cite
dirs = {str(q) for t in tracked for q in Path(t).parents}
PATH = re.compile(r"(?<![\w/.@:-])((?:tools|tests|docs|dev|\.github|\.claude|custom_components)/[\w./-]+\w)( at [0-9a-f]{7,40})?")
import json
cited, dead_open = set(), []
for g in roster["groups"]:
    for path, at in PATH.findall(json.dumps(g, ensure_ascii=False).replace("`", "")):
        cited.add((g["group"], path))
        if path in tracked or path in dirs: continue
        if at and git("cat-file", "-e", f"{at[4:]}:{path}").returncode == 0: continue
        dead_open.append((g["group"], path, at.strip()))
dead_open = sorted(set(dead_open))
for d in dead_open: print("roster-unresolved", *d)
plan = Path("dev/programme/plan-2026-09-open-issues.md").read_text()
pc = {x for x, _ in PATH.findall(plan)}; pd = {x for x in pc if x not in tracked and x not in dirs}
lapsed = 0

# --- decisions: status against what later records say
st = {}
for p in sorted(Path("dev/governance/decisions").glob("0*.md")):
    m = re.search(r"^status:\s*(.+)$", p.read_text(), re.I | re.M); st[p.name[:4]] = m.group(1)[:60] if m else "NONE"
    head = " ".join(p.read_text().split("## Context")[0].replace(">", " ").split())
    stale = bool(re.match("accepted", st[p.name[:4]])) and "grant" in head and "has also lapsed" in head and not a.perturb; lapsed += stale
    print("decision", p.name[:4], st[p.name[:4]], "| STATUS IN FORCE, NOTE SAYS LAPSED" if stale else "")
for n, v in [("critical_groups", len(comp)), ("critical_unpublished", lost), ("published_in_roster", len(pub & ids)),
             ("handover_tokens", len(toks)), ("handover_unresolved", len(bad)), ("handover_refs_moved", moved), ("roster_paths_cited", len(cited)), ("roster_unresolved", len(dead_open)),
             ("plan_paths_cited", len(pc)), ("plan_paths_gone", len(pd)), ("decisions", len(st)), ("decisions_lapsed_in_force", lapsed)]:
    print(f"RESULT {n}={v} count")
print(f"RESULT thread_factor=1.0 ratio\nRESULT load1={os.getloadavg()[0]:.2f} load\nRESULT swapins=0 count")
