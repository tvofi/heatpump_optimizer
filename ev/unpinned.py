"""Reviewer-built. Run in a checkout: its unpinned sites by tests/mutation_table.py's own functions, as `file|anchor|line text`."""
import pathlib, sys
sys.path[:0] = ["tests"]
import mutation_table as mt
b = mt.load_budgets(); files = sorted(p for p in mt.PRODUCTION.glob("*.py"))
s = mt.inventory(files); u = mt.unpinned_sites(b, s)
print(f"sites={len(s)} unpinned={len(u)}", file=sys.stderr)
for x in u: print(f"{pathlib.Path(x['file']).name}:{x.get('line', x.get('lineno'))} {x['anchor'].split(':', 1)[1]} | {x['old'].strip()[:80]}")
