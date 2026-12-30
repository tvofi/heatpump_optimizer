# RESULT: ciproxy-late-bbd66bd9-stress

head=bbd66bd9675b9982eb05519ed6522e5ada93054a
target=bbd66bd9675b9982eb05519ed6522e5ada93054a
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=26556bb3f122c103b25a904825245144eb4ee7e7

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py: NOT RUN to its end yet: running for 6 min, last line: solve-time guard: reference solve 30.8 ms of CPU on this machine, budget 387x that per scenario (= 11.9 s of CPU), sweep budget 69x, absolute wall ceiling 60000
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/finite_boundary.py: NOT RUN

NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
