Fix done: 8d7ef269265ebc88de77dc1f2b4eafc6a78b18d5

Group R13-PLAN-one-date, branch handoff-wip/r13-plan-one-date-2. Main merged at 4a56951fdb79; main has since moved to 496db1b2b4, merge-tree clean, not merged again.

No fix verdict exists for this group (only design reviews): a full fix review is owed. Change since 86a3118ce3 besides the merge: one self-test fixture in tools/plan/replan.py (lines 4528-4554), because the closing-notes-owed mutant survived.

Ran: replan self-test with its mutants (0 failed), plan_page self-test (180), the 11 page mutants this change adds (0 survived), sweep_gantt and the self-tests of the other replan importers under tools/audit/seat, doc_claims, entities (3533), closure no-copies, structure, prepr scoped, body lint, carry audit.
Not run: the rest of r10_plan_page_mutants.py, mutant_run --probe LINE_REVERT, the scoped gate (tests/run.sh), closure derivation, stress. plan_phases.py has no --self-test.
Not in the branch, from the closing list: the page overlay's two forecast tiles in the tree and their score at the v12.0.0 tag.
