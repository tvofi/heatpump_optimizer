"""Print each false/stale ledger group with its da.json / docs sentences (run from a tree root)."""
import collections, hashlib, json, sys
sys.path.insert(0, "tools/audit")
import text_ledger as T
L = "dev/audit/rounds/round12/D6/s9/LEDGER.tsv"
g = collections.OrderedDict()
for l in open(L, encoding="utf-8").read().splitlines()[1:]:
    f = l.split("\t")
    if f[5] in ("false", "stale"):
        g.setdefault((f[0].split("#")[0], f[6], f[4].split(" ")[0]), []).append(f[0].split("#")[1])
text = {}
da = "custom_components/heatpump_optimizer/translations/da.json"
def walk(d, p=()):
    if isinstance(d, dict):
        for k, v in d.items(): walk(v, p + (k,))
    else:
        for s in T.sentences(d):
            s = " ".join(s.split())
            k = (da, hashlib.sha1(s.encode()).hexdigest()[:10]); text[k] = (s, (text[k][1] + " " if k in text else "") + "/".join(p))
walk(json.load(open(da, encoding="utf-8")))
for uid, line, _, s in T.units_of("docs/index.html", open("docs/index.html", encoding="utf-8").read(), "D6"):
    text[("docs/index.html", uid.split("#")[1])] = (" ".join(s.split()), f"line {line}")
out = []
for (f, truth, at), hs in g.items():
    hs2 = [h.split(".")[0] for h in hs]
    sents = list(collections.OrderedDict((text.get((f, h), ("?", "?")), 0) for h in hs2))
    out.append(dict(file=f, at=at, truth=truth, units=len(hs), sentences=sents))
if __name__ == "__main__":
    for i, o in enumerate(out, 1):
        print(i, o["file"][-10:], o["units"], o["sentences"][0][1])
        for s, _ in o["sentences"]:
            print("   ", s)
