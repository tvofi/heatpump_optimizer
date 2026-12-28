Status: FAIL
bus-nonce: e3cc47d8

PR: #4962 r6
Branch: handoff/r12-pr4962-r6-on-4951r6
Base: handoff/r12-pr4951-r6
Commit: 894dc159440a3e3e5dc0619c6f956c64f0486b31

Checks:
- `guard_pins`: exit 0 — ALL 676 GUARD PIN CHECKS PASSED
- `structure`: exit 0 — STRUCTURE RATCHET PASSED
- `closure`: exit 0 — closure: no test file defines a symbol production also defines
- `mutation_table`: exit 1 — MUTATION TABLE REFUSED -- 805 unpinned site(s) against max_unpinned_sites=779: pin or triage the excess
