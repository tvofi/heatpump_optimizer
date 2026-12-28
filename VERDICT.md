Fix review: blocked 894dc159440a3e3e5dc0619c6f956c64f0486b31
bus-nonce: e3cc47d8

PR: #4962 r6
Branch: handoff/r12-pr4962-r6-on-4951r6
Base: handoff/r12-pr4951-r6
Commit: 894dc159440a3e3e5dc0619c6f956c64f0486b31

Summary:
- `guard_pins.py`: PASS (rc=0) — ALL 676 GUARD PIN CHECKS PASSED
- `structure.py`: PASS (rc=0) — STRUCTURE RATCHET PASSED
- `closure.py no-copies`: PASS (rc=0) — closure: no test file defines a symbol production also defines
- `mutation_table.py --scope changed --base origin/handoff/r12-pr4951-r6 --max 0`: FAIL (rc=1) — 805 unpinned site(s) against max_unpinned_sites=779 (excess 26)

Blocking finding:
- `mutation_table.py` refused the ratchet: 805 unpinned site(s) exceed `max_unpinned_sites=779`. Pin or triage the 26 excess sites before merge.
