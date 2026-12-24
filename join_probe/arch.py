"""The archscore rows of tests/ci_ratchet.py on the current tree against tests/ci_budgets.json, by that script's own reader and comparison."""
import json, sys
sys.path.insert(0, "tests")
import ci_ratchet as c
budgets = json.load(open("tests/ci_budgets.json"))
lines, grew = c.compare(budgets, c.archscore_metrics())
rows = [x for x in lines if "archscore" in x]
print(len(rows), "archscore rows,", sum("FAIL" in x or "GREW" in x.upper() for x in rows), "grew:", "; ".join(x.strip() for x in rows if "FAIL" in x or "GREW" in x.upper()) or "none")
