# Leave-one-out for D5-s9-30: long units per file, using ledger_m4.py's own longest() and units_of (the module is loaded without its final sys.exit line, so main() does not run). Writes nothing.
import collections, sys
from pathlib import Path
p = Path("dev/audit/rounds/round13/D5/s9/ledger_m4.py").resolve()
g = {"__file__": str(p), "__name__": "loo"}
sys.dont_write_bytecode = True
exec(compile(p.read_text().replace("sys.exit(main())", ""), str(p), "exec"), g)
c = collections.Counter()
for f in (g["HERE"] / "files.txt").read_text().split():
    for u, ln, kind, text in g["T"].units_of(f, Path(f).read_text(encoding="utf-8"), "D5"):
        if g["longest"](text) > 40: c[f] += 1
top, n = c.most_common(1)[0]
print("total", sum(c.values()), "files", len(c), "top", top, n, "without_top", sum(c.values()) - n)
