"""EQUIVALENT.tsv: every site without a recorded killer, with its triage reason."""
import collections, glob, json

W = "@ROOT@/work/"
S = json.load(open(W + "sites.json"))
tri = {}
for f in glob.glob("@ROOT@/audit-r13-D3-s2-twin/tests/mutation_ledger/survivor_triage/**/*.json", recursive=True):
    t = json.load(open(f))
    tri[t["anchor"]] = t
rows = collections.defaultdict(set)
for r in map(json.loads, open(W + "rows.jsonl")):
    if r["status"] == "killed":
        rows[r["site"]].add(r["script"])
clean = lambda v: " ".join(str(v).split())
out = ["file\tline\tsymbol\toperator\tmutant\toriginal\tverdict\treason\tkilled_by_in_this_pass"]
missing = 0
for s in sorted((s for s in S if not s["kb"]), key=lambda s: (s["file"], s["line"])):
    t = tri.get(s["anchor"], {})
    missing += not t.get("reason")
    symbol = s["anchor"].split(":", 1)[1].split(" ")[0]
    out.append("\t".join(map(clean, (s["file"], s["line"], symbol, s["kind"], s["new"], s["old"], s["triage"],
                                     t.get("reason", ""), " ".join(sorted(rows[s["id"]]))))))
open("@TREES@/EQUIVALENT.tsv", "w").write("\n".join(out) + "\n")
print("rows", len(out) - 1, "without a reason", missing, "already killed in this pass", sum(1 for s in S if not s["kb"] and rows[s["id"]]))
