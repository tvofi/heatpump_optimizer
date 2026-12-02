# BLOCKED: R11-OUTSIDE-HYBRID-SOURCE part 1 (#4001, Markus8510)

Question: part 1's failing-test block (8 checks, now the last section of tests/features.py) must leave the frozen tests/features.py: tests/entities.py refuses `lines` 107428 against the manifest's 107127. Its home by dev/audit/harnesses/features_freeze.py is the `model` seam, tests/features_model.py, which R11-OUTSIDE-COP-SOURCE creates at handoff-wip 5a66c5a092 together with the +2/+2 MAX-key raise in tests/ci_budgets.json that a new seam script costs. Should this group (a) wait for R11-OUTSIDE-COP-SOURCE to merge, then merge origin/main and move the block into its tests/features_model.py with no raise here, or (b) create tests/features_model.py itself now, a second raise of the same keys that conflicts with COP's file and budget lines?

State at the head below this file (code complete for part 1, not handed off):
- Kernel law, valve_store.py, trajectory track: built; golden drift NO UNCLAIMED DRIFT (56), structure ratchet passed (class_excess_loc 17074 -> 17055, module_excess_loc 21809 -> 21631, recorded down), archscore dS +0.0000 NULL.
- Mutation proof: 26 of 27 named mutants killed, the survivor triaged equivalent; every predicted unpinned site killed or triaged.
- Scoped scripts green except: tests/entities.py (the freeze above); tests/stress.py's two CPU-timing checks, measured while other suites shared the machine (its production-call check passes at 1.023x), owed a solo re-run.
- Draft body kept outside the tree; the block moves verbatim once the question is answered.
