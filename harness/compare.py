"""A fresh Linux recording against the committed closure entry. usage: compare.py <recording.json> <script>, from the tree's root"""
import collections, json, sys
sys.path.insert(0, "tests"); import closure
rec = json.load(open(sys.argv[1])); s = sys.argv[2]; d = json.load(open("tests/closures.json"))
print("fields", {k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in rec.items()})
got = set(rec.get("closure") or rec.get("files") or rec.get("reads") or ()); C, I = set(d["closures"][s]), set(d["inert_reads"].get(s, ()))
print("recorded", len(got), "committed", len(C), "both", len(got & C))
miss, extra = sorted(got - C), sorted(C - got)
def groups(l, depth=3): return collections.Counter("/".join(f.split("/")[:depth]) for f in l).most_common()
print("READ, NOT IN THE ENTRY", len(miss)); [print("  ", n, g) for g, n in groups(miss)]
print("  of them on INERT:", sum(closure.is_inert(f) for f in miss), "in inert_reads:", len(set(miss) & I))
print("IN THE ENTRY, NOT READ HERE", len(extra)); [print("  ", n, g) for g, n in groups(extra)]
ri = set(rec.get("inert_reads", ())); print("inert reads recorded", len(ri), "committed", len(I), "new", len(ri - I)); [print("  ", n, g) for g, n in groups(ri - I, 2)]
open(sys.argv[1] + ".missing", "w").write("\n".join(miss)); open(sys.argv[1] + ".extra", "w").write("\n".join(extra))
