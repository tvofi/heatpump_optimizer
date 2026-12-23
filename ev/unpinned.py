"""The ratchet step of tests/mutation_table.py (source-only, nothing driven) on the tree in cwd, against <base>."""
import subprocess, sys
sys.path.insert(0, "tests")
import mutation_table as m
base = subprocess.run(["git", "rev-parse", sys.argv[1]], capture_output=True, text=True, check=True).stdout.strip()
b = m.load_budgets(); s = m.inventory()
u = m.unpinned_sites(b, s); bs = m.base_unpinned_sites(base, s)
a = m.added_unpinned(u, bs or [], m.diff_sides(base))
print(f"{sys.argv[2]}: sites={len(s)} unpinned={len(u)} at_base={len(bs)} added={len(a)} form_problems={len(m.ledger_form_problems(b))} completeness_problems={len(m.completeness_problems(b, s))} refused={m.ratchet_refusal(len(bs), u) == 1 or bool(a)}")
for k, x in m.added_keys(a): print("  ADDED", k)
for p in m.completeness_problems(b, s)[:5]: print("  PROBLEM", p)
