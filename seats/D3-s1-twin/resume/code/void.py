"""Sets aside every forked row of a batch whose parent crashed (nothing is deleted)."""
import collections, glob, json, os

W = "@ROOT@/work/"
rows = [json.loads(l) for l in open(W + "rows.jsonl")]


def crashed(r):
    return r["method"] == "fork" and (r["status"] == "skip_error" or (
        r["status"] == "error" and not r["check"].startswith("child ended")))


bad = {(r["site"], r["script"]) for r in rows if crashed(r)}
batches = []
for f in glob.glob(W + "jobs/*.json"):
    ids = json.load(open(f))
    if isinstance(ids, list):
        batches.append(set(ids))
# a batch is one job's ids under one script
hit = set()
for ids in batches:
    for i, s in bad:
        if i in ids:
            hit |= {(j, s) for j in ids}
hit |= bad
keep, void = [], []
for r in rows:
    (void if r["method"] == "fork" and (r["site"], r["script"]) in hit else keep).append(r)
open(W + "rows.void.jsonl", "a").writelines(json.dumps(r) + "\n" for r in void)
open(W + "rows.tmp", "w").writelines(json.dumps(r) + "\n" for r in keep)
os.replace(W + "rows.tmp", W + "rows.jsonl")
print("crashed pairs", len(bad), "rows set aside", len(void), "kept", len(keep),
      dict(collections.Counter(r["script"][6:-3] for r in void)))
print("kept by method/status", dict(collections.Counter((r["method"], r["status"]) for r in keep)))
killed = {r["site"] for r in keep if r["status"] == "killed"} | {e["site"] for e in json.load(open(W + "early.json"))}
S = json.load(open(W + "sites.json"))
top = set(json.load(open(W + "prio.json")))
openp = [s for s in S if s["id"] in top and s["id"] not in killed]
surv = {r["site"] for r in keep if r["status"] == "survived"}
print("sites", len(S), "killed or adopted", len(killed), "open", len(S) - len(killed), "| first group open", len(openp),
      "of which with a survived row", sum(s["id"] in surv for s in openp), "| first group with no ledger entry",
      sum(not s["kb"] for s in openp))
b = {r["script"]: r for r in map(json.loads, open(W + "base.jsonl"))}
print("clean runs:", {s[6:-3]: (round(r["secs"]), r["failed"]) for s, r in b.items()})
print("open first group by recorded killer:", collections.Counter((s["kb"] or "none")[6:] for s in openp).most_common(16))
