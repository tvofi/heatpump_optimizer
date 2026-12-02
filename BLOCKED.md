# BLOCKED: R11-SEAM-learners-freeze-walk (fixer)

Question: the Forward-carry item has no destination `carry_audit.py` accepts. Where should it be routed?
The item records the house heat-loss learner's 3.0-3.5 %/day swing on the 03:00 row, and that a C bound inside that swing judges the hours, not the heat. The brief's valid targets are R11-SEAM-learners and R11-OWNER-BOOST-DURATION.
`Carry: R11-SEAM-learners` is not read as a marker, because `GROUP_TOK` (`\A[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+\Z`) refuses the lowercase `learners` (UNROUTED).
`Carry: R11-SEAM-LEARNERS` is refused as BAD-DEST: not a group of the roster at origin/handoff/audit-r11-roster dc7849173d.
`Carry: R11-OWNER-BOOST-DURATION` is refused as BAD-DEST: resume.stage done.

Question: prepr.sh at this head refuses `machinery ratchet`: "FAIL target nonproduction_merges 455 <= 430 + band 5 (294 merge(s) past anchor b3831ff64eca, 48 down per 290)". The metric counts merges on main past an anchor, and this diff adds none. Is this refusal waived for a handoff, or does the seat wait for it?

State. Outcome (3) is measured and recorded in dev/audit/harnesses/boost_press_tail_walk.py's header, with the new dev/audit/harnesses/boost_freeze_fold_walk.py, at code head 32d8c85486f6cbf02bf939fdabbd2246e5c64893 (base 6aee1e5b). That head passes the rest of prepr.sh: ci predict's only red is this carry; the body check passes figures (17 resolved), preflight and ref_privacy. Scoped gate: MODE: SCOPED, doc_claims 449 and entities 2851 PASSED; structure.py PASSED; run_always scripts PASSED. The draft PR body is BODY.draft.md beside this file. Once the carry has a destination, the handoff is: push 32d8c854 to handoff/r11-seam-learners-freeze-walk, then body_push.sh with that body.
