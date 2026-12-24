#!/usr/bin/env python3
"""table.py RAW OUT.jsonl: the defect table: instances.jsonl (join.py) with what each fix touched and what it cost.

functions   {file::function: lines} the fixing pull requests changed, on the side before the fix, summed.
            A sweep row (`sw:`) has no fix; its function is the site the register names.
before      the commit whose tree is BEFORE the fix: the first parent of the first fixing merge; for a row
            with no fix, the round's opening commit when the site exists there, else the study's PIN.
cost        what the repository records: open_h (pull request opened to merged), work_h (first commit of the
            branch to merged), lines (production lines changed), fix_prs (production pull requests linked at
            the row's strongest link), shared (rows that share the first fixing pull request: divide by it
            before summing). Seat hours and tokens are recorded nowhere per group: null, never estimated.
refix       a later production pull request, linked to another instance, that a hand-read ledger names this
            row's fix as the cause of (cause_prs of the escapes ledgers).
escape      true: an install reported it on a released version in the window; false: the ledger rules it
            none; null: the ledger does not cover the row.
"""
import collections, json, subprocess, sys
from datetime import datetime
RAW, OUT = sys.argv[1:3]
PIN = "d38f3c78617cb8970231010a68a910e42bffddb5"
START = {9: "fdcc9a08f8d0143693576de8bd2a27924c49f358", 10: "v7.0.0", 11: "v10.0.0", 12: "v11.0.0"}
git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True).stdout.strip()
load = lambda n: [json.loads(l) for l in open(f"{RAW}/{n}")]
prs = {p["number"]: p for p in json.load(open(f"{RAW}/m9.json"))}
touch = {t["pr"]: t for t in load("touch.jsonl")}
opening = {r: git("rev-parse", f"{s}^{{commit}}") for r, s in START.items()}  # round 9: main on its first day, 2026-09-27
T = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
hours = lambda a, b: round((T(b) - T(a)).total_seconds() / 3600, 2)
first = {}

def first_commit(n):
    if n not in first:
        t = touch[n]
        d = git("log", "--no-merges", "--format=%aI", f"{t['base']}..{t['merge']}").split("\n") if t["parents"] == 2 else []
        first[n] = min((x for x in d if x), key=T, default=None)
    return first[n]

known = {}

def at(n, file):
    """Does the file exist before the fix? A pull request that creates it touched no code there."""
    k = (touch[n]["base"], file)
    if k not in known:
        known[k] = bool(git("rev-parse", "-q", "--verify", f"{k[0]}:custom_components/heatpump_optimizer/{file}"))
    return known[k]

rows = load("instances.jsonl")
lead = collections.Counter(min(x["prs"], key=lambda n: prs[n]["merged_at"]) for x in rows if x["prs"])
caused = collections.defaultdict(list)
for x in rows:
    for c in x.get("cause_prs", []):
        caused[c].append(x["id"])
out = []
for x in rows:
    f, lines = collections.Counter(), 0
    ps = sorted(x["prs"], key=lambda n: prs[n]["merged_at"])
    for n in ps:
        for side in ("touched", "new"):
            for file, fs in touch[n].get(side, {}).items():
                for q, (a, d) in fs.items():
                    lines += a + d
                    if side == "touched":
                        f[f"{file}::{q}"] += a + d
    x["new_files"] = sorted({k.split("::")[0] for k in f if ps and not at(ps[0], k.split("::")[0])})
    f = collections.Counter({k: v for k, v in f.items() if k.split("::")[0] not in x["new_files"]})
    x["new_functions"] = sum(len(v) for n in ps for v in touch[n].get("new", {}).values())
    x["site"] = None
    if x["id"].startswith("sw:"):
        path, _, q = x["id"][3:].partition("::")
        PKG = "custom_components/heatpump_optimizer/"
        x["site"] = f"{path.removeprefix(PKG)}::{q or '<module>'}"
        x["site_production"] = path.startswith(PKG)
        f = collections.Counter({x["site"]: 0} if x["site_production"] else {})
    x["functions"] = dict(sorted(f.items()))
    x["before"] = touch[ps[0]]["base"] if ps else opening[x["round"]]
    x["before_is"] = "fix" if ps else "round-open"
    x["fixed"] = bool(ps)
    x["merged_at"] = prs[ps[0]]["merged_at"] if ps else None
    x["cost"] = {"open_h": round(sum(hours(prs[n]["created_at"], prs[n]["merged_at"]) for n in ps), 2) if ps else None,
                 "work_h": round(sum(hours(first_commit(n), prs[n]["merged_at"]) for n in ps), 2) if ps and all(first_commit(n) for n in ps) else None,
                 "lines": lines if ps else None, "fix_prs": len(ps) or None, "shared": lead[ps[0]] if ps else None,
                 "seat_hours": None, "tokens": None}
    x["refix"] = sorted({i for n in ps for i in caused.get(n, []) if i != x["id"]})
    w = x.get("escape_window")
    x["escape"] = {"in": True, "day0": None, "unreleased": False, "out": False}.get(w) if w else None
    x["kind"] = "sweep-site" if x["site"] else "report" if x["id"].startswith("report:") else "finding"
    out.append(x)
with open(OUT, "w") as fh:
    for x in out:
        fh.write(json.dumps(x, sort_keys=True) + "\n")
for r in (9, 10, 11, 12):
    R = [x for x in out if x["round"] == r]
    print(f"R{r} rows {len(R)} fixed-in-production {sum(x['fixed'] for x in R)} sites {sum(bool(x['site']) for x in R)} escapes {sum(x['escape'] is True for x in R)} refix {sum(bool(x['refix']) for x in R)} opening {opening[r][:8]}")
n = sorted(len(x["functions"]) for x in out if x["fixed"])
print("functions per fixed row: median", n[len(n) // 2], "max", n[-1])
