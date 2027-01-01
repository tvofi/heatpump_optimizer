# Earlier rows with a killing script and a failing check -> early.json, sample.json (seed 13).
import collections, glob, json, random

W = "@ROOT@/work"
S = json.load(open(W + "/sites.json"))
by = collections.defaultdict(list)
for s in S:
    by[s["anchor"]].append(s)
rows = {}


def take(part, files, pick):
    for f in sorted(files):
        for line in open(f):
            r = json.loads(line)
            g = pick(r)
            if not g:
                continue
            script, check = g
            m = by.get(r["anchor"], [])
            if len(m) == 1 and check and m[0]["seat"] == part:
                rows.setdefault(m[0]["id"], dict(site=m[0]["id"], script=script, check=check, part=str(part)))


E = "@ROOT@/early/"


def st(r):
    return (r["script"], r.get("detail")) if r.get("status") == "killed" else None


take(1, glob.glob(E + "s1/*/s1-twin/m2_results/*.jsonl") + glob.glob(E + "s1/*/s1-neon/m2_fork/*.jsonl"), st)
take(2, glob.glob(E + "s2/*/s2-twin/m2_*.jsonl"),
     lambda r: (r["driver"], r.get("kill_check")) if r.get("killed") else None)
take(3, glob.glob(E + "s3/s3-neon/s3-twin/*.jsonl"), st)
e = list(rows.values())
json.dump(e, open(W + "/early.json", "w"))
sample = {}
for p in "123":
    ids = sorted(x["site"] for x in e if x["part"] == p)
    sample[p] = random.Random(13).sample(ids, 40)
    print(p, len(ids), collections.Counter(rows[i]["script"] for i in sample[p]).most_common())
json.dump(sample, open(W + "/sample.json", "w"))
