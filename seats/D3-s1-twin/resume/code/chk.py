import collections, json

W = "@ROOT@/work/"
rows = {(r["site"], r["script"]): r for r in map(json.loads, open(W + "rows.jsonl")) if r["method"] == "fork"}
chk = [json.loads(l) for l in open(W + "check.jsonl")]
for c in chk:
    if c["status"] != "killed":
        f = rows.get((c["site"], c["script"]), {})
        print("DIFFERS", c["site"], c["script"], c["status"], "| forked:", f.get("status"), f.get("check", "")[:150],
              "| skipped", f.get("skipped"), "secs", f.get("secs"), c["secs"])
same = sum(1 for c in chk if c["status"] == "killed" and rows.get((c["site"], c["script"]), {}).get("check", "")[:40] == c["check"][:40])
print("checked", len(chk), "killed", sum(c["status"] == "killed" for c in chk), "same check name", same)
print(dict(collections.Counter(c["script"][6:-3] for c in chk)))
S = json.load(open(W + "sites.json"))
k = {r["site"] for r in map(json.loads, open(W + "rows.jsonl")) if r["status"] == "killed"} | {e["site"] for e in json.load(open(W + "early.json"))}
top = set(json.load(open(W + "prio.json")))
op = [s for s in S if s["id"] not in k]
print("open", len(op), "first group", sum(s["id"] in top for s in op), "no ledger", sum(not s["kb"] for s in op))
