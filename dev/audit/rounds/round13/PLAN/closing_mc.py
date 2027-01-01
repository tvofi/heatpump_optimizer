#!/usr/bin/env python3
"""Closing date of round 13: a seeded simulation over the plan's own edges.

    closing_mc.py --plan PLAN.json [--durations tools/plan/durations.json] [--runs 2000] [--allowance-before-reset 0.05]

Model, every input named so a reader can change it:
 - a group starts when its `after` groups are merged, one of 20 slots is free, and the week's allowance still has room for it;
 - its hours are lognormal: the 75th percentile is durations.json sizes_hours plus 0.28 h a carry; the median is 0.65 of that (assumed);
 - a group with a design note owed takes 4 h more (median): the designer works while the predecessor is open, not all notes are ready in time;
 - at most three groups that edit coordinator.py run at once (the owner's cap of November; replan.py's default is two);
 - among ready groups the longest remaining chain goes first, with 40 h of priority per release cut for what an earlier cut needs;
 - the groups under `first` in the plan, faults of high effect, go before all others;
 - the week's allowance is counted in weights S 1, M 1.6, L 2.5, XL 4 (assumed). Round 12 finished 98 groups of known size from
   22 to 30 December; its weight a week is what one allowance buys, +- 25 %;
   A design note with its review costs 0.5 more. The week before 6 January holds 5 % of an allowance;
 - late lanes and hotfixes add 15 to 60 groups of size S or M from 5 to 12 January, each before the text groups
   (round 10's inflow would be 67, round 12's late groups were fewer);
 - each merge train costs its group 1 to 4 h; main stands still for 0 to 30 h in all.
"""
import argparse
import datetime as dt
import heapq
import json
import math
import random
import statistics

ap = argparse.ArgumentParser()
ap.add_argument("--plan", required=True)
ap.add_argument("--durations", default="tools/plan/durations.json")
ap.add_argument("--runs", type=int, default=2000)
ap.add_argument("--week-weight", type=float, default=0, help="0: measured from round 12")
ap.add_argument("--r12", nargs=4, type=float, default=[21, 52, 24, 1], help="groups finished 22-30 December: S M L XL")
ap.add_argument("--allowance-before-reset", type=float, default=0.05)
ap.add_argument("--coordinator-cap", type=int, default=3)
ap.add_argument("--cut-lead", type=float, default=40, help="hours of priority a group gets per release cut it is early for")
ap.add_argument("--late", nargs=2, type=int, default=[15, 60])
ap.add_argument("--unlimited", action="store_true")
a = ap.parse_args()
plan = json.load(open(a.plan))
P75 = json.load(open(a.durations))["sizes_hours"]
W = {"S": 1.0, "M": 1.6, "L": 2.5, "XL": 4.0}
T0 = dt.datetime(2027, 1, 3, 6, tzinfo=dt.timezone.utc)
RESET = (dt.datetime(2027, 1, 6, tzinfo=dt.timezone.utc) - T0).total_seconds() / 3600
week = a.week_weight or sum(n * W[s] for n, s in zip(a.r12, ("S", "M", "L", "XL"))) * 7 / 9
G = {g["group"]: g for g in plan["groups"]}
HUB = {x for x, g in G.items() if any(f.endswith("/coordinator.py") for f in g["files"])}
NOTE = {x for x, g in G.items() if "owed" in g["design"]}
TEXT = [x for x, g in G.items() if g["wave"] == 4]
def needs(x, seen):
    for y in [x, *G[x]["after"]]:
        if y not in seen:
            seen.add(y)
            needs(y, seen)
    return seen


LEAD = {}
for k, c in enumerate(plan["release_cuts"][:3]):
    for x in c["needs"]:
        for y in needs(x, set()):
            LEAD[y] = max(LEAD.get(y, 0), (3 - k) * a.cut_lead)
for x in plan.get("first", []):
    LEAD[x] = 1000  # a fault of high effect goes before everything else
SIGMA = math.log(1 / 0.65) / 0.6745


def run(rng):
    size = {x: g["size"] for x, g in G.items()}
    after = {x: set(g["after"]) for x, g in G.items()}
    free = {x: 0.0 for x in G}
    for i in range(rng.randint(*a.late)):
        x = f"late-{i}"
        size[x], after[x], free[x] = rng.choice("SSM"), set(), rng.uniform(48, 216)
        for t in TEXT:
            after[t].add(x)
    hours = {}
    for x in size:
        carries = G[x]["live_carries"] if x in G else 0
        hours[x] = P75[size[x]] * 0.65 * math.exp(rng.gauss(0, SIGMA)) + 0.28 * min(carries, 44) + rng.uniform(1, 4)
        if x in NOTE:
            hours[x] += 4 * math.exp(rng.gauss(0, 0.5))
    hours["R13-STAMP-ROUND-MAJOR"] = rng.uniform(2, 10)
    rest = {}

    def tail(x):
        if x not in rest:
            rest[x] = hours[x] + max((tail(y) for y in size if x in after[y]), default=0)
        return rest[x]

    for x in size:
        tail(x)
    start, still = rng.uniform(0, 24), rng.uniform(0, 30)
    cap = week * math.exp(rng.gauss(0, 0.25))
    left, reset, now, run_, done, waiting = cap * a.allowance_before_reset, RESET, start, [], {}, set(size)
    while waiting or run_:
        while now >= reset:
            left, reset = cap, reset + 168
        ready = sorted((x for x in waiting if free[x] <= now and after[x] <= done.keys()), key=lambda x: -rest[x] - LEAD.get(x, 0))
        for x in ready:
            price = W[size[x]] + 0.5 * (x in NOTE)
            if len(run_) >= 20 or (left < price and not a.unlimited):
                break
            if x in HUB and sum(y in HUB for _, y in run_) >= a.coordinator_cap:
                continue
            left -= price
            waiting.discard(x)
            heapq.heappush(run_, (now + hours[x], x))
        nxt = [f for x, f in free.items() if x in waiting and f > now] + ([reset] if waiting else [])
        if run_ and run_[0][0] <= min(nxt, default=1e9):
            now, x = heapq.heappop(run_)
            done[x] = now
        else:
            now = min(nxt)
    for c in plan['release_cuts']:
        CUT.setdefault(c['version'], []).append(max(done[x] for x in c['needs']) + still / 2)
    return now + still


CUT = {}
rng = random.Random(13)
r = sorted(run(rng) for _ in range(a.runs))
q = lambda p: (T0 + dt.timedelta(hours=r[int(p * len(r))])).strftime("%Y-%m-%dT%H:%MZ")  # noqa: E731
print(json.dumps({"runs": a.runs, "groups": len(G), "weight": round(sum(W[g["size"]] for g in G.values()), 1), "week_weight": round(week, 1),
                  "p10": q(0.1), "p50": q(0.5), "p80": q(0.8), "p90": q(0.9), "sd_h": round(statistics.pstdev(r), 1),
                  "cuts_p50": {v: (T0 + dt.timedelta(hours=statistics.median(h))).strftime("%m-%dT%H") for v, h in CUT.items()}}))
