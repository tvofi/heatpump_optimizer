"""Jobs and runner minutes of one full code run today and of a record run, from the note's own capture.   cost.py <spike folder>"""
import gzip, json, sys, collections, statistics as st, datetime as dt
D = json.loads(gzip.open(sys.argv[1] + "/runs.json.gz").read()); T = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
m = collections.defaultdict(list); jobs = [j for h in D.values() for r in h["runs"] for j in r["jobs"]]
for j in jobs:
    if j["runner"] and j["conclusion"] == "success" and j["start"] and j["end"]:
        n = j["name"]; n = "tests / fast shard" if n.startswith("tests / fast (3.14, ") else n; m[n].append((T(j["end"]) - T(j["start"])) / 60)
for n, v in sorted(m.items(), key=lambda x: -st.median(x[1])): print(f"{st.median(v):6.1f} min median, {len(v):3d} seen  {n}")
t = {n: st.median(v) for n, v in m.items()}; tests = {n: v for n, v in t.items() if n.startswith("tests /")}; rest = {n: v for n, v in t.items() if not n.startswith("tests /")}
print("tests jobs", len(tests) - ("tests / fast shard" in tests), "+ 4 shards, minutes", round(sum(tests.values()) + 3 * tests.get("tests / fast shard", 0)), "| the others", len(rest), "jobs, minutes", round(sum(rest.values())))
wait = [ (T(j["start"]) - T(r["created"])) / 60 for h in D.values() for r in h["runs"] if r["title"].split()[1] == "code" for j in r["jobs"] if j["runner"] and j["start"] and j["attempt"] == 1]
print("code runs, first attempt: minutes from the run's creation to a job's start, median", round(st.median(wait)), "90th", round(sorted(wait)[int(.9 * len(wait))]))
c = collections.Counter(j["conclusion"] for j in jobs if j["runner"]); print("jobs with a runner", dict(c), "runner minutes per head, median", round(st.median(sum((T(j["end"]) - T(j["start"])) / 60 for r in h["runs"] for j in r["jobs"] if j["runner"] and j["start"] and j["end"]) for h in D.values())))
