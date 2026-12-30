#!/usr/bin/env python3
"""How much later would each merge have been had only a green `gate` let it through?
   python3 wait.py <spike dir>     (reads <spike dir>/runs.json.gz; prints the table)"""
import datetime as dt, gzip, json, math, statistics as st, sys
from pathlib import Path

# pulls/<n>.merged_at, fetched once with gh
MERGED = {
    "4947": "2026-12-27T17:45:11Z", "4952": "2026-12-29T19:31:34Z", "4954": "2026-12-27T17:17:54Z",
    "4957": "2026-12-27T17:04:06Z", "4958": "2026-12-29T20:46:19Z", "4959": "2026-12-27T21:06:42Z",
    "4962": "2026-12-29T20:26:42Z", "4965": "2026-12-28T03:35:17Z", "4967": "2026-12-29T19:58:39Z",
    "4968": "2026-12-28T00:28:53Z", "4969": "2026-12-27T19:43:32Z", "4971": "2026-12-28T05:44:45Z",
    "4972": "2026-12-28T16:09:11Z", "4973": "2026-12-28T00:19:08Z", "4974": "2026-12-28T00:14:45Z",
    "4975": "2026-12-28T16:03:56Z", "4976": "2026-12-28T08:32:44Z", "4977": "2026-12-28T07:13:58Z",
    "4981": "2026-12-28T17:51:12Z", "4984": "2026-12-29T00:56:43Z", "4989": "2026-12-29T01:33:12Z",
    "4994": "2026-12-29T04:20:31Z", "5010": "2026-12-29T12:58:41Z", "5013": "2026-12-29T13:05:41Z",
    "5015": "2026-12-29T17:08:40Z", "5016": "2026-12-29T23:57:18Z", "5017": "2026-12-29T20:55:53Z",
    "5019": "2026-12-29T21:11:28Z", "5021": "2026-12-30T00:17:28Z", "5022": "2026-12-30T00:59:53Z",
    "5023": "2026-12-30T05:50:02Z", "5024": "2026-12-30T02:53:20Z", "5026": "2026-12-30T06:28:50Z",
    "5027": "2026-12-30T07:26:13Z", "5030": "2026-12-30T17:53:21Z",
}
FIRST = "5013 5022 5024 5026 4994 4967 4962 4958 5017 5019 5016 5021 5023 5027".split()
# the eight `tests` names of prelude.UNITS["tests"], as attack2.py takes them; fast runs in shards
EIGHT = ("fast", "arch-instrument", "browser", "briefs", "typing", "mutation", "closures", "closure-scope")
RED = ("failure", "timed_out")

T = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
mins = lambda a, b: (a - b).total_seconds() / 60
F = lambda t: t.strftime("%d %H:%M") if t else "none"
M = lambda x: "-" if x is None else f"{x:.0f}"
def p90(v): return sorted(v)[math.ceil(.9 * len(v)) - 1]          # nearest rank
def stats(v): return f"median {st.median(v):.0f}, p90 {p90(v):.0f}, max {max(v):.0f} (n={len(v)})" if v else "n=0"

def required(jobs):
    """The required tests job names listed at a head; fast is one name per shard."""
    shards = sorted({j["name"] for j in jobs if j["name"].startswith("tests / fast (3.14, ")})
    return (shards or ["tests / fast (3.14)"]) + [f"tests / {n}" for n in EIGHT[1:]]

def state(jobs, name, at):
    """The best state any run or attempt had reached for `name` by `at`."""
    seen = set()
    for j in jobs:
        if j["name"] != name: continue
        end = j["end"] and T(j["end"])
        ran = j["runner"] and j["start"] and T(j["start"]) <= at
        if end and end <= at and j["conclusion"]:
            c = j["conclusion"]
            seen.add("ok" if c == "success" else "red" if c in RED else ("cut" if j["runner"] else "norun") if c == "cancelled" else "skip")
        else:
            seen.add("running" if ran else "norun")
    return next((s for s in ("ok", "red", "running", "cut", "norun", "skip") if s in seen), "unlisted")

def waits(h):
    """(job start - run created, attempt) per job that got a runner; a job a re-run only carried over is counted once."""
    seen = {}
    for r in h["runs"]:
        for j in sorted(r["jobs"], key=lambda j: j["attempt"]):
            if j["runner"] and j["start"]:
                seen.setdefault((r["id"], j["name"], j["start"], j["end"]), (mins(T(j["start"]), T(r["created"])), j["attempt"]))
    return list(seen.values())

def head(n, h):
    jobs = [j for r in h["runs"] for j in r["jobs"]]
    first, merged = min(T(r["created"]) for r in h["runs"]), T(MERGED[n])
    greens = [T(j["end"]) for j in jobs if j["name"] == "gate" and j["conclusion"] == "success" and j["end"]]
    green = min(greens, default=None)
    req = required(jobs)
    at = [state(jobs, x, merged) for x in req]
    full = any(r["title"].split()[1] == "code" and {"tests / closures"} <= {j["name"] for j in r["jobs"] if j["runner"]}
               and any(j["name"].startswith("tests / fast (3.14, ") and j["runner"] for j in r["jobs"]) for r in h["runs"])
    other = sorted({j["name"].split(" / ")[-1] for j in jobs
                    if not j["name"].startswith("tests / ") and j["name"] not in ("gate", "prelude", "cancel-superseded")
                    and state(jobs, j["name"], merged) == "red"})
    return {"n": n, "first": first, "merged": merged, "waited": mins(merged, first), "green": green, "full": full,
            "ttg": green and mins(green, first), "before": bool(green and green <= merged), "req": len(req),
            "c": {k: at.count(k) for k in ("ok", "red", "running", "cut", "norun", "skip", "unlisted")},
            "other": other, "last": max((T(j["end"]) for j in jobs if j["runner"] and j["end"]), default=None),
            "reds": [x.split(" / ", 1)[1] for x, k in zip(req, at) if k == "red"], "waits": waits(h)}

def main(spike):
    D = json.loads(gzip.open(Path(spike) / "runs.json.gz").read())
    H = {n: head(n, h) for n, h in D.items()}
    order = [n for n in FIRST] + sorted((n for n in H if n not in FIRST), key=lambda n: H[n]["first"])
    nruns = sum(len(h["runs"]) for h in D.values()); njobs = sum(len(r["jobs"]) for h in D.values() for r in h["runs"])
    print(f"capture: {len(H)} PR heads, {nruns} runs, {njobs} jobs. Times are UTC, December 2026 (day hh:mm); durations in minutes.")
    print("\n== 1. Per head (highlighted PRs first, then the rest by first run)")
    print("waited = merged - first run created. to-green = first successful `gate` end - first run created.")
    print("later = minutes the merge would have been later by the REAL first green gate (0 if green before merge; never = no green gate captured).")
    print(f"{'PR':>5} {'first run':>9} {'merged':>9} {'waited':>6}  {'green gate':>10} {'to-green':>8}  {'green<=merge':>12} {'later':>6}")
    for n in order:
        if n not in H:
            print(f"{n:>5} {'not in capture':>9}; merged {F(T(MERGED[n]))}"); continue
        r = H[n]
        later = "0" if r["before"] else M(mins(r["green"], r["merged"])) if r["green"] else "never"
        print(f"{n:>5} {F(r['first']):>9} {F(r['merged']):>9} {M(r['waited']):>6}  {F(r['green']):>10} {M(r['ttg']):>8}  {'yes' if r['before'] else 'NO':>12} {later:>6}")

    bad = [H[n] for n in order if n in H and not H[n]["before"]]
    print(f"\n== 2. Heads with no green gate before the merge (n={len(bad)}): required tests jobs as they stood AT the merge")
    print("jobs = required names (8 units; fast counted per shard). ok=success, red=failure, cut=cancelled while running,")
    print("norun=cancelled or queued with no runner, running=still running, other=skipped or not listed.")
    print("tests red = a required tests job had ended red with no success: waiting alone would not have merged it (repair + new head).")
    print(f"{'PR':>5} {'jobs':>4} {'ok':>3} {'red':>3} {'cut':>3} {'norun':>5} {'running':>7} {'other':>5}  {'tests red':>9} {'last job end':>12}  non-tests checks red at merge")
    for r in bad:
        c = r["c"]
        print(f"{r['n']:>5} {r['req']:>4} {c['ok']:>3} {c['red']:>3} {c['cut']:>3} {c['norun']:>5} {c['running']:>7} {c['skip'] + c['unlisted']:>5}  "
              f"{'YES' if c['red'] else 'no':>9} {F(r['last']):>12}  {', '.join(r['other']) or '-'}" + (f"   [tests red: {', '.join(r['reds'])}]" if r["reds"] else ""))

    G = [r for r in H.values() if r["green"]]
    days = sorted({r["first"].date() for r in H.values()})
    print(f"\n== 3. Time to green, all heads with a successful gate at any time (n={len(G)}, of which after the merge: {sum(not r['before'] for r in G)})")
    print(f"all days: {stats([r['ttg'] for r in G])}")
    for d in days:
        print(f"  {d}: {stats([r['ttg'] for r in G if r['first'].date() == d])}")
    print("\nJob queue wait = job start - run created, jobs with a runner, ALL heads of that day (green or not).")
    print("attempt-1 only is the cleaner figure: a re-run's jobs are measured from the run's original creation. Both include `needs` waits; carried-over jobs count once.")
    print(f"{'day':>10} {'heads':>5} {'green':>5} | {'all attempts: median':>20} {'p90':>5} {'jobs':>5} | {'attempt 1: median':>17} {'p90':>5} {'jobs':>5}")
    for d in days:
        rs = [r for r in H.values() if r["first"].date() == d]
        a = [w for r in rs for w, _ in r["waits"]]; b = [w for r in rs for w, k in r["waits"] if k == 1]
        print(f"{d} {len(rs):>5} {sum(bool(r['green']) for r in rs):>5} | {st.median(a):>20.0f} {p90(a):>5.0f} {len(a):>5} | {st.median(b):>17.0f} {p90(b):>5.0f} {len(b):>5}")

    base = [r["ttg"] for r in G if r["full"]]
    med, hi = st.median(base), p90(base)
    print(f"\n== 4. ESTIMATE of extra wait for each head with no green gate before the merge")
    print(f"ESTIMATE = max(0, first run + T - merged). T from the {len(base)} green heads with a full code run (fast shards and closures got runners):")
    print(f"T median = {med:.0f} min, T p90 = {hi:.0f} min. A head marked red needs a repair and a new head, so its figure is a floor at best.")
    print(f"{'PR':>5} {'day':>6} {'waited':>6} {'est median':>10} {'est p90':>7}  note")
    E = []
    for r in bad:
        e = [max(0, x - r["waited"]) for x in (med, hi)]
        E.append((r, *e))
        note = "; ".join(x for x in ("tests red" if r["c"]["red"] else "", "other check red" if r["other"] else "",
                                     f"REAL green was {mins(r['green'], r['merged']):.0f} min after merge" if r["green"] else "") if x)
        print(f"{r['n']:>5} {r['first'].day:>6} {r['waited']:>6.0f} {e[0]:>10.0f} {e[1]:>7.0f}  {note or '-'}")
    print("\nTotals (ESTIMATE, minutes; day = UTC date of the head's first run). parallel = largest single wait; serial = sum.")
    for label, ds in (("29 Dec", (29,)), ("30 Dec", (30,)), ("29+30 Dec", (29, 30))):
        for sub, keep in (("all ungreen heads", lambda r: True), ("without any red check", lambda r: not r["c"]["red"] and not r["other"])):
            v = [(a, b) for r, a, b in E if r["first"].day in ds and keep(r)]
            if not v: print(f"  {label:<9} {sub:<22} n=0"); continue
            a, b = zip(*v)
            print(f"  {label:<9} {sub:<22} n={len(v)}  median-T: parallel {max(a):.0f}, serial {sum(a):.0f} | p90-T: parallel {max(b):.0f}, serial {sum(b):.0f}")
    miss = [n for n in FIRST if n not in H]
    print(f"\nNot in capture (no estimate, not in any total): {' '.join(miss)}")

main(sys.argv[1])
