"""Replay of the one comparison over 27 merges, from what origin holds.
usage: replay.py <repo> <facts.json> <briefs.json> <reviews.json> <refs.txt>
A commit's writer (committer hpo-fixer only): the latest non-review claim made before it whose job text names, in a line on pushing, a branch that contains it.
A verdict's reviewer: the review claims whose job text names the judged commit (or the one it is carried from), claimed before the verdict."""
import json, re, subprocess, sys, functools
repo, facts, briefs, reviews, refs = sys.argv[1:]
F, B, R = (json.load(open(x)) for x in (facts, briefs, reviews))
def sh(*a):
    p = subprocess.run(a, cwd=repo, capture_output=True, text=True); return p.stdout if p.returncode == 0 else None
tips = {}
for l in open(refs):
    h, r = l.split(); tips[re.sub(r"^refs/(heads|tags/archive)/", "", r).replace("^{}", "")] = h
BR = re.compile(r"\b((?:handoff|handoff-wip|fix|ci|feat|docs|policy|deps|records|build)/[A-Za-z0-9._-]+[A-Za-z0-9])")
isrev = lambda j: bool(re.match(r"(\d+-)?review-", j))
own = {c["h"] for p in F for c in p["own"]}
need = set()
for r in B:
    r["branches"] = [] if isrev(r["job"]) else sorted({b for b in BR.findall("\n".join(l for l in r["text"].splitlines() if re.search(r"push|return|publish", l, re.I))) if b in tips and not b.endswith("-comms")})
    need |= {tips[b] for b in r["branches"]}
need = sorted(need)
for i in range(0, len(need), 200): sh("git", "fetch", "-q", "--no-tags", "--no-write-fetch-head", "--filter=blob:none", "origin", *need[i:i+200])
@functools.lru_cache(None)
def holds(tip):
    o = sh("git", "rev-list", tip, "--not", "refs/remotes/origin/main~400")
    return own & set(o.split()) if o else set()
utc = lambda s: subprocess.run(["date", "-u", "-d", s, "+%FT%TZ"], capture_output=True, text=True).stdout.strip()
import datetime
utc = lambda s: datetime.datetime.fromisoformat(s).astimezone(datetime.timezone.utc).strftime("%FT%TZ")
def writer(c):
    t = utc(c["ci"]); best = None
    if c["cn"] != "hpo-fixer": return None  # a cloud seat pins that name; any other was made on a local machine
    for r in B:
        if not isrev(r["job"]) and r["utc"] <= t and any(c["h"] in holds(tips[b]) for b in r["branches"]):
            if best is None or r["utc"] > best["utc"]: best = r
    return best
tot = dict(bots=0, same=0, clear=0, partly=0, dark=0)
for p in F:
    human = [c for c in p["own"] if not c["an"].endswith("[bot]")]
    vs = [c for c in R[str(p["n"])]["comments"] if c["b"].startswith("Fix review: merge ")]
    w = {c["h"]: writer(c) for c in human}
    ws = {r["seat"]: r["job"] for r in w.values() if r}
    unk = sum(1 for r in w.values() if not r); loc = sum(c["cn"] == "tvofi" for c in human)
    rs = {}
    for v in vs:
        shas = set(re.findall(r"\b[0-9a-f]{10,40}\b", v["b"][:900]))
        for r in B:
            if isrev(r["job"]) and r["utc"] < v["at"] and (r["job"] in v["b"] or any(s[:10] in r["text"] for s in shas if any(c["h"].startswith(s) for c in p["own"]))): rs[r["seat"]] = r["job"]
    both = set(ws) & set(rs)
    if not human: k = "bots"
    elif both: k = "same"
    elif rs and ws and not unk: k = "clear"
    elif rs and ws: k = "partly"
    else: k = "dark"
    if not p["seven"]: tot[k] += 1
    print(p["n"], k, f"own {len(human)}+{len(p['own']) - len(human)} bot, writer unknown {unk} (local {loc})", "writers", ws if len(ws) < 6 else len(ws), "reviewers", rs, "BOTH " + str(both) if both else "", sep=" | ")
print("last 20:", tot)
