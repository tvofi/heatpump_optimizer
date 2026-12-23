#!/usr/bin/env python3
"""Verifier harness, D13-s2-01. Own reader of s2/window.json + s2/checks.json (all attempts).
Population: `blocked` verdicts on merged PRs of the window whose class word means a red check.
A check at the head FAILS at time t when its latest run completed by t failed (the capture stores failures only, so a
later green attempt is not visible there: checked live by v_live.py). Aggregates and body checks are not causes.
INHERITED, strict: every failing leaf's failed steps are known and all were failing in main's latest completed run at t.
Printed beside it: only-main-at-merge-base arm (main's latest run on a commit at or before the head's merge base).
Also the refuting contrast: rounds and time to the next verdict for inherited vs own-red blocks.
Usage: v_s201.py <repo> <s2 dir>"""
import json, re, sys, subprocess, collections, statistics as st
repo, d = sys.argv[1:3]
W = json.load(open(d+"/window.json")); C = json.load(open(d+"/checks.json"))
RED = {"ci-red","introduced-red","tests-red","test-red","red-check","red-head","ci-red-inherited","code-red","required-red","inherited-red","self-test-red","ci-unread"}
AGG = re.compile(r"^(gate|review-gate|pr-contract|budget-raise-gate)|^.*nightly-status$")
BODY = re.compile(r"^(pr-contract|budget-raise-gate|review-gate)")
V = re.compile(r"^Fix review:\s*(merge|blocked)\s+([0-9a-f]{40})(?:\s+([a-z][a-z0-9-]*)\s*:)?")
hist = collections.defaultdict(list)
order = {s:i for i,s in enumerate(C["main_order"])}
for s, rows in C["main"].items():
    for n, c, t, steps in rows: hist[n].append((t, c in ("failure","timed_out"), steps, s))
for v in hist.values(): v.sort(key=lambda r: r[0])
def main_at(n, t, only=None):
    r = [x for x in hist.get(n, []) if x[0] <= t and (only is None or x[3] in only)]
    return r[-1] if r else None
def lenbefore(n,t): return [x for x in hist.get(n,[]) if x[0]<=t]
res = collections.Counter(); rows = []; allother = collections.Counter()
for p in W["prs"]:
    vs = sorted([(v["at"], *V.match(v["first"]).groups()) for v in p["verdicts"] if V.match(v["first"])])
    for i, (t, w, h, cls) in enumerate(vs):
        if w != "blocked": continue
        last = {}
        for n, c, at, steps in C["heads"].get(h, []):
            if at <= t and not AGG.match(n) and (n not in last or at > last[n][0]): last[n] = (at, steps)
        kinds = []; strict = True; leaves=[]
        for n, (at, steps) in last.items():
            m = main_at(n, t)
            red = bool(m and m[1])
            step = red and bool(steps) and bool(m[2]) and set(steps) <= set(m[2])
            kinds.append("same" if step else "nameonly" if red else "own"); leaves.append(n)
        k = "none" if not kinds else "inherited" if set(kinds)=={"same"} else "own" if set(kinds)=={"own"} else "mixed"
        if cls in RED:
            res[k] += 1
            nx = vs[i+1] if i+1 < len(vs) else None
            body = sorted({n for n, c, at, _ in C["heads"].get(h, []) if at <= t and BODY.match(n)})
            if k == "inherited": print("  body-check red beside it", p["pr"], body)
            rows.append((k, p["pr"], t, h, cls, leaves, nx))
        else: allother[k] += 1
n = len(rows); print("red_blocks", n, dict(res)); print("other_blocks", sum(allother.values()), dict(allother))
import math
def wil(k, n, z=1.96):
    q=k/n; c=q+z*z/2/n; s=z*math.sqrt(q*(1-q)/n+z*z/4/n/n); return round((c-s)/(1+z*z/n),3), round((c+s)/(1+z*z/n),3)
print("share", round(res["inherited"]/n,3), wil(res["inherited"],n))
from datetime import datetime
T=lambda s: datetime.fromisoformat(s.replace("Z","+00:00")).timestamp()/3600
for k in ("inherited","own","mixed","none"):
    g=[r for r in rows if r[0]==k]; gap=[T(r[6][0])-T(r[2]) for r in g if r[6]]
    print(k, len(g), "next=merge", sum(bool(r[6]) and r[6][1]=="merge" for r in g), "next same head", sum(bool(r[6]) and r[6][2]==r[3] for r in g), "median h to next", round(st.median(gap),2) if gap else None)
inh=[r for r in rows if r[0]=="inherited"]
print("days", sorted(collections.Counter(r[2][:10] for r in inh).items())); print("leaves", collections.Counter(tuple(r[5]) for r in inh).most_common()); print("classes", collections.Counter(r[4] for r in inh))
for r in inh: print(" ", r[1], r[2], r[3], r[4], r[5])
json.dump([[r[1],r[2],r[3],r[5]] for r in inh], open(sys.argv[3],"w")) if len(sys.argv)>3 else None
# class words
cl = collections.Counter((V.match(v["first"])[3] or "-") for p in W["prs"] for v in p["verdicts"] if V.match(v["first"]) and V.match(v["first"])[1]=="blocked")
print("blocked", sum(cl.values()), cl.most_common())
