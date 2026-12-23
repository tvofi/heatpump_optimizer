# argv: baseline root, main root -> which of the 149 contradicted units' text still exists verbatim at main
import sys, json, re
from pathlib import Path
base, main, units = Path(sys.argv[1]), Path(sys.argv[2]), json.load(open(sys.argv[3]))
sys.path.insert(0, str(base / "tools/audit")); import text_ledger as T
norm = lambda t: " ".join(re.sub(r"(?m)^\s*#\s?", "", t).split())
at = {f: {norm(t) for _, _, _, t in T.units_of(f, (main / f).read_text(), "D5")} for f in {u["file"] for u in units}}
out = {i: (norm(u["text"]) in at[u["file"]]) for i, u in enumerate(units)}
print("present verbatim at main:", sum(out.values()), "of", len(out), "; changed/gone:", [i for i, v in out.items() if not v])
json.dump(out, open(sys.argv[4], "w"))
