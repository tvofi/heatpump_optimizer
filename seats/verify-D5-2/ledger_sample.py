"""Draw 30 'true' rows (seed 13) from each D5-s2 ledger and print each with its unit's full text.
Run from the tree's root: PYTHONPATH=tests/hastub python3 <this file>"""
import csv, random, sys
from pathlib import Path
sys.path.insert(0, "tools/audit")
import text_ledger
S = "dev/audit/rounds/round13/D5/s2/"
for led, dim in (("ledger_m3.tsv", "D6"), ("ledger_m4.tsv", "D5")):
    lines = Path(S + led).read_text(encoding="utf-8").split("\n")
    rows = [l.split("\t") for l in lines[1:] if l]
    true = [r for r in rows if len(r) > 5 and r[5] == "true"]
    print("LEDGER", led, "rows", len(rows), "true", len(true))
    for i, r in enumerate(random.Random(13).sample(true, 30), 1):
        f = r[0].split("#")[0]
        t = next((" ".join(t.split()) for u, n, k, t in text_ledger.enumerate_units(Path("."), [f], dim) if u == r[0]), "UNIT NOT FOUND")
        print(f"[{led[7:9]}-{i}] {r[0]}:{r[1]}\n   TEXT {t}\n   SAID {r[3]} | {r[4]}")
