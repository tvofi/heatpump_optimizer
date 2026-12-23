#!/usr/bin/env python3
"""Fee rules typed one per line, as grid_fee_rules' help says ("En regel per rad"), that the options page refuses.

Metric: ordered pairs of rules, each accepted alone by grid_fee.spec_problem, that it refuses when joined by a newline.
Null control: the same pairs joined by a newline plus a space, which the parser does not read as a decimal comma.
Run from the export root: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12/D6/s8/fee_rules.py [--perturb]
Hooks heatpump_optimizer.grid_fee.spec_problem -> parse_rules. Key: the verdict spec_problem returns, never the typed text.
Perturbation (--perturb): parse_rules splits on the newline before it reads commas; the count goes to zero.
Expected at 3b7bae2f984dbdc4b29666e326816db30af4c2ce: 10 of 30 refused, null 0, exact; linux x86_64, 4 cores.
"""
import itertools, os, sys
from unittest import mock
import heatpump_optimizer.grid_fee as G

RULES = ["06:00-22:00 = 0.25", "22:00-06:00 = 0.1", "Nov-Mar Mån-Fre 06:00-22:00 = 0.25", "Nov-Mar = 0.3", "Mån-Fre 07:00-20:00 = 0,4", "= 0.1"]

def refused(joint):
    return [(a, b) for a, b in itertools.permutations(RULES, 2) if G.spec_problem(a + joint + b) is not None]

if __name__ == "__main__":
    assert all(G.spec_problem(r) is None for r in RULES), "a rule is refused alone"
    whole = G.parse_rules
    fixed = lambda spec: [r for line in str(spec or "").split("\n") for r in whole(line)]
    with mock.patch.object(G, "parse_rules", fixed if "--perturb" in sys.argv else whole):
        bad, null = refused("\n"), refused("\n ")
    for a, b in bad: print(f"refused: {a!r} then {b!r}")
    n = len(RULES) * (len(RULES) - 1)
    print(f"RESULT refused_pairs={len(bad)} of {n} pairs")
    print(f"RESULT refused_pairs_null={len(null)} of {n} pairs")
    print("RESULT thread_factor=1.0")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
