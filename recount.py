"""Reviewer's recount: tallies from the rows, and a key-by-key diff of two EVALUATION.json."""
import json, sys, fnmatch, re, collections
old, new, obj = (json.load(open(p)) for p in sys.argv[1:4])
globs = obj["objects"]
def cls(f):
    hit = [c for c, gs in globs.items() if any(fnmatch.fnmatchcase(f, g) for g in gs)]
    assert len(hit) == 1, (f, hit); return hit[0]
def tally(d):
    by = collections.OrderedDict((c, collections.Counter()) for c in globs); tot = collections.Counter()
    for f, r in d["objects"].items():
        for t in (by[cls(f)], tot):
            t["objects"] += 1; t[r["verdict"]] += 1
            if r["verdict"] == "keep" and r["evidence"].lstrip().upper().startswith("NO-READ"): t["NO-READ"] += 1
    return {c: dict(v) for c, v in by.items()}, dict(tot)
for name, d in (("parent", old), ("commit", new)):
    by, tot = tally(d); rec = d["tally"]
    ok = by == rec["by_class"] and tot == rec["total"]
    share = f'{tot["NO-READ"]}/{tot["objects"]} ({tot["NO-READ"]/tot["objects"]:.2f})'
    print(name, "recount == recorded:", ok, "| total", tot, "| gate", by["gate"], "| share", share, "| recorded share starts with it:", rec["unscored_share"].startswith(share),
          "| cards", len(d["cards"]) == rec["cards"], "| card-bearing rows", sum("card" in r for r in d["objects"].values()),
          "| non-keep", sum(r["verdict"] != "keep" for r in d["objects"].values()))
    print("  NO-READ with verdict != keep:", [f for f, r in d["objects"].items() if r["verdict"] != "keep" and r["evidence"].lstrip().upper().startswith("NO-READ")])
print("exact share:", 208/233, 210/235, 212/232)
def flat(x, p=()):
    if isinstance(x, dict):
        for k, v in x.items(): yield from flat(v, p + (k,))
    elif isinstance(x, list):
        yield p + ("<len>",), len(x)
        for i, v in enumerate(x): yield from flat(v, p + (i,))
    else: yield p, x
fo, fn = dict(flat(old)), dict(flat(new))
print("leaves", len(fo), len(fn))
for k in sorted(set(fo) | set(fn), key=str):
    if fo.get(k, "<absent>") != fn.get(k, "<absent>"):
        a, b = fo.get(k, "<absent>"), fn.get(k, "<absent>")
        print("MOVED", "/".join(map(str, k)), "|", (a if len(str(a)) < 90 else str(a)[:60] + "..."), "->", (b if len(str(b)) < 90 else str(b)[:60] + "..."))
for top in old:
    if top not in ("objects", "tally", "not_followed"): assert old[top] == new[top], top
print("top-level keys identical but objects/tally/not_followed:", list(old) == list(new))
print("key order of objects preserved/sorted:", list(new["objects"]) == sorted(new["objects"]), [k for k in new["objects"] if k not in old["objects"]])
# every count sentence left as written
for k, v in fn.items():
    if isinstance(v, str) and re.search(r"\b(233|208|220|26 gate|24 gate|all 26|26 objects)\b", v):
        for m in re.finditer(r"[^.;]*\b(233|208 of|220|26 gate objects|26 objects)\b[^.;]*", v):
            print("STALE?", "/".join(map(str, k)), "|", m.group(0).strip()[:160])
