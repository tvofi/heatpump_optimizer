#!/usr/bin/env python3
"""assemble.py RAW ARMSDIR SCORER: stages 2 and 3 from the per-tree measurements (arms.py batch).

RAW/table_arms.jsonl  one row per defect row: `arms` {function: {arm: value}} for each function the fix touched
                      (or the sweep site), `size` {function: [lines, statements, branches]}, `modules` {module:
                      {arm: value}}, all read in the tree BEFORE the fix. A function absent there is in `missing`.
RAW/merges.jsonl      one row per merge of rounds 10 to 12 that changed production code: vector before and
                      after, today's dS and rises, class of change, review rounds, reds, conflicts.
RAW/panel-<r>.jsonl   every function of the tree at a round's opening and at the PIN, with every arm: the
                      population a defect rate is taken over.
SCORER is tools/audit/archscore of the PIN; its own `delta` prints today's dS.
"""
import collections, json, os, re, subprocess, sys
from functools import lru_cache
RAW, ARMS, SCORER = sys.argv[1:4]
sys.path.insert(0, SCORER)
import score  # noqa: E402
PKG = "custom_components/heatpump_optimizer"
PIN = "d38f3c78617cb8970231010a68a910e42bffddb5"
git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True).stdout.strip()
load = lambda n: [json.loads(l) for l in open(f"{RAW}/{n}")] if os.path.exists(f"{RAW}/{n}") else []

@lru_cache(None)
def tree(commit):
    return git("rev-parse", f"{commit}:{PKG}")

@lru_cache(24)
def arms(t):
    p = f"{ARMS}/{t}.json"
    return json.load(open(p)) if os.path.exists(p) else None

def at(d, field, key):
    return {a: v[key] for a, v in d[field].items() if v.get(key)}

def named(site, size):
    """The functions a sweep site's text names in its file: by qualified name, else by a last name that is unique there."""
    file, _, text = site.partition("::")
    here = [f.partition("::")[2] for f in size if f.startswith(file + "::") and "<" not in f]
    last = collections.defaultdict(set)
    for q in here:
        last[q.split(".")[-1]].add(q)
    out = set()
    for part in text.split("|"):
        words = re.findall(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*", part)
        for w in [y for x in words for y in (x, x.rstrip("_"))]:
            hit = {w} & set(here) or (last[w.split(".")[-1]] if len(last[w.split(".")[-1]]) == 1 else set())
            if hit:
                out |= hit
                break
    return sorted(f"{file}::{q}" for q in out)

gaps = collections.Counter()
rows = load("table.jsonl")
order = sorted(range(len(rows)), key=lambda i: tree(rows[i]["before"]))
out = [None] * len(rows)
for i in order:
    x = rows[i]
    d = arms(tree(x["before"]))
    r = {k: x[k] for k in ("round", "id", "kind", "fixed", "prs_all", "before")}
    if d is None:
        gaps["tree not measured"] += 1
        out[i] = r | {"error": "tree not measured"}
        continue
    fs = list(x["functions"])
    if x["kind"] == "sweep-site" and fs:
        got = named(fs[0], d["size"])
        r["site_level"] = "function" if got else "file"
        fs = got
        if not got:
            r["site_file"] = x["site"].split("::")[0]
    known = [f for f in fs if f in d["size"]]
    mods = sorted({f.split("::")[0] for f in fs} | ({r["site_file"]} if "site_file" in r else set()))
    out[i] = r | {"tree": tree(x["before"]), "arms": {f: at(d, "local", f) for f in known}, "size": {f: d["size"][f] for f in known},
                  "modules": {m: at(d, "module", m) for m in mods}, "missing": sorted(set(fs) - set(known))}
    gaps["functions"] += len(fs)
    gaps["functions missing"] += len(out[i]["missing"])
with open(f"{RAW}/table_arms.jsonl", "w") as f:
    for r in out:
        f.write(json.dumps(r, sort_keys=True) + "\n")

prs = {p["number"]: p for p in json.load(open(f"{RAW}/m9.json"))}
touch = {t["pr"]: t for t in load("touch.jsonl")}
line = {}
for r, span in ((10, "v7.0.0..v10.0.0"), (11, "v10.0.0..v11.0.0"), (12, f"v11.0.0..{PIN}")):
    for c in git("log", "--first-parent", "--format=%H", span).split():
        line[c] = r
review = {r["pr"]: r for r in load("review_ci.jsonl")}
conf = {r["pr"]: r for r in load("conflicts.jsonl")}
groups = {}
for r in (9, 10, 11, 12):
    for g in json.load(open(f"{RAW}/r12g.json" if r == 12 else f"dev/programme/rosters/wave-r{r}-groups.json"))["groups"]:
        groups[(r, g["group"])] = g
norm = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
ids = sorted(groups, key=lambda k: -len(k[1]))
fixes, caused = collections.defaultdict(list), collections.defaultdict(list)
for x in rows:
    for n in x["prs"]:
        fixes[n].append(x["id"])
    for n in x.get("cause_prs", []):
        caused[n].append(x["id"])

KIND = {"defect": "defect", "bug": "defect", "hotfix": "defect", "fix": "defect", "refactor": "structure", "arch": "structure",
        "feature": "feature", "product": "feature", "owner": "owner-request"}

def change(p, g):
    """The class of change: a revert or a move by its title, then the roster's own kind, then a linked defect; the
    rest is `unlabelled`, never guessed (the roster's `production`, `study`, `instrument` and `chore` name no class)."""
    s = p["title"].lower()
    if re.search(r"\brevert", s): return "revert"
    if re.search(r"\b(extract|decompos|refactor|dedup|dead code|move m?\d)", s): return "structure"
    k = KIND.get((g or {}).get("kind"))
    if k: return k
    return "defect" if fixes.get(p["number"]) else "unlabelled"
n_ok = 0
with open(f"{RAW}/merges.jsonl", "w") as f:
    for n in sorted(touch, key=lambda n: prs[n]["merged_at"]):
        t, p = touch[n], prs[n]
        if t["merge"] not in line or not (t.get("touched") or t.get("new")):
            continue
        s = "-" + norm(p["title"].split(":")[0]) + "-" + norm(p["ref"]) + "-"
        k = next((k for k in ids if f"-{norm(k[1])}-" in s), None)
        g = groups.get(k)
        a, b = arms(tree(t["base"])), arms(tree(t["merge"]))
        row = {"pr": n, "round": line[t["merge"]], "merged_at": p["merged_at"], "merge": t["merge"], "base": t["base"], "group": k and k[1],
               "roster_kind": g and g.get("kind"), "change": change(p, g), "size_class": g and g.get("size"),
               "functions": {f"{m}::{q}": sum(v) for m, fs in t["touched"].items() for q, v in fs.items()},
               "new_functions": sorted(f"{m}::{q}" for m, fs in t["new"].items() for q in fs),
               "lines": [sum(v[i] for v in t["prod"].values()) for i in (0, 1)], "defects_fixed": fixes.get(n, []), "caused_escapes": caused.get(n, [])}
        if a and b:
            va, vb = a["vector"], b["vector"]
            row |= {"vector_before": va, "vector_after": vb}
            try:
                d = score.delta(va, vb)
                row["today"] = {q: d[q] for q in d if isinstance(d[q], (int, float, str, list, bool))}
            except Exception as e:  # a metric None in one tree
                row["today"] = {"error": str(e)[:80]}
            n_ok += 1
        else:
            gaps["merge without vectors"] += 1
        for src, name in ((review, "review_ci"), (conf, "conflicts")):
            row[name] = {q: v for q, v in src[n].items() if q != "pr"} if n in src else None
        f.write(json.dumps(row, sort_keys=True) + "\n")
for r, c in ((9, "fdcc9a08f8d0143693576de8bd2a27924c49f358"), (10, "v7.0.0"), (11, "v10.0.0"), (12, "v11.0.0"), ("pin", PIN)):
    d = arms(tree(c))
    if d is None:
        gaps[f"panel {r}"] += 1
        continue
    with open(f"{RAW}/panel-{r}.jsonl", "w") as f:
        for q in sorted(d["size"]):
            f.write(json.dumps({"function": q, "size": d["size"][q], "arms": at(d, "local" if "::" in q else "module", q)}, sort_keys=True) + "\n")
print("merges with vectors", n_ok, dict(gaps))
