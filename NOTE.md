# #3907 fixer r10 handoff note

Code head: 7aa51abe5910c81e35a29d555ce7fed42c28de62 on handoff/r11-outside-start-approach-r10. It is faa2eff813 plus one commit adding approach.py to tests/features_actuation.py's closure, a hand edit made because the derive --single was stuck behind the heavy gate slot. faa2eff813 It merges origin/main 9efc23202f into the PR head 9d313a33. It merges clean into origin/main 2bccf085c1 (merge-tree rc=0).

Changed: the merge resolves two conflicts.
- coordinator.py: main's duty_switch.solve_fields/solved_fields supply compressor_running, so the branch's compressor_running= keyword is dropped. approach= is kept.
- tests/features_surface.py: main moved part B to tests/features_actuation.py. Main's file is taken, and the branch's three edits to that span are ported to features_actuation.py.
The freeze manifest needed no change: lines 106540 came from 20f00216, the reviewer's repair, already in 9d313a33. The recorder would also drop main's stale span id "R11-OWNER-FROST-HOLD"; that drop is not taken here, and main owns it.

Commands and results:
- git merge-tree --write-tree origin/main 9d313a33: CONFLICT coordinator.py, features_surface.py
- python3 tests/env_drift.py --install-merge-driver: MERGE-CLAIM: already-installed
- features_freeze.py --check: FEATURES FREEZE: HOLDS (0 refusal(s)); wc -l tests/features.py = 106540 = cap
- laundering control (scratch fix-3907-r10/laundering_ctl.py, the entities.py plant through budget_raise_gate.file_raises):
  head: file_lines=106540 cap=106540 plant_lines=106542 lines-raise-seen=True
  null (cap 106609): lines-raise-seen=False
- PYTHONPATH=tests/hastub tests/features_actuation.py: ALL 103 FEATURE CHECKS (ACTUATION SEAM) PASSED rc=0
- tests/features_surface.py: ALL 504 FEATURE CHECKS (surface) PASSED rc=0
- tests/structure.py: STRUCTURE RATCHET PASSED
- closure.py select: MODE: SCOPED -- 33 script(s) run, 5 scoped out. Only the three above were run locally; the rest are left to CI.
- tests/entities.py at faa2eff813: 1 of 2855 FAILED rc=1, laundering control ok. The one failure is 'a measured script's late-writing descendant is waited for' (coverage_tree.sh stub). It reproduces alone at the head and at origin/main 2bccf085c1 (scratch crv_probe.sh: late-in-nodata True on both), so it is the host's or main's, not this diff's.
- ci_predict.py --base origin/main at 7aa51abe59: no closures, fast, governance or instrument red predicted, rc 0. Earlier it reported UNDER-SCOPED features_actuation.py/approach.py, now repaired.
- prepr.sh --body-check: rc 0. All 44 ADDED UNPINNED sites are answered in the body.

No instrument overlay was used.

Draft Red checks line: see body.md's first `## Red checks` bullet (tests / fast (3.14, 1/4)). The cheaper detector is features_freeze.py --record, or tests/entities.py, run on the merged tree whenever a merge conflicts in tests/features_frozen_budgets.json; --check cannot see the problem because the cap is a maximum.
