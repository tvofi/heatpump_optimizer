Question: may this pull request append an `exemptions` entry to dev/governance/config/machinery_budgets.json (measure ci_time, before 3331, after 1522 seconds; local same-tree runs of tools/coverage/coverage_tree.sh fast, old vs new instrument), once the relay has opened it and its number exists?

Refusing condition: `python3 tools/audit/machinery_ratchet.py --measure` at 2d8a4d09:
{"churn_per_kilo_product_lines": 17608, "exempted": [], "head": "2d8a4d093dd1c80de57d256f61254b739e57fd56", "machinery": 372, "merges_past_anchor": 291, "nonproduct_lines": 898982, "nonproduction_merges": 422, "product_lines": 51055, "production": 158, "record": 50, "target": 406, "window": 580}
nonproduction_merges 422 > target 406: a non-production candidate is refused unless its own entry exempts it. tools/audit/machinery_ratchet.py's entry_grants requires `pr` to equal the PR number, so the entry cannot be written before the PR exists, and the brief says a budget move stops and asks.

Code and body are handed off regardless: handoff/r11-ci-coverage-runtime-1217 at 97ee8f2163cd2a0c2aff1f73569a747cb3d3c786, scoped prepr clean (rc=0).
