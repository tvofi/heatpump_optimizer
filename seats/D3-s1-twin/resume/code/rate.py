import collections, json

W = "@ROOT@/work/"
r = [json.loads(l) for l in open(W + "rows.jsonl")]
p = [x for x in r if x["method"] == "plain"]
print("plain rows", len(p), dict(collections.Counter(x["status"] for x in p)))
print("sites killed by a plain row", len({x["site"] for x in p if x["status"] == "killed"}))
for s, n in collections.Counter(x["script"] for x in p).most_common(10):
    t = sorted(x["secs"] for x in p if x["script"] == s)
    print(s[6:-3], n, "median s", t[len(t) // 2], "survived", sum(x["status"] == "survived" for x in p if x["script"] == s))
for n in ("check.jsonl", "reprove.jsonl"):
    try:
        print(n, dict(collections.Counter(json.loads(l)["status"] for l in open(W + n))))
    except OSError:
        print(n, "none")
