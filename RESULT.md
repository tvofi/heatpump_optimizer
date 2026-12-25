VERDICT: INCOMPLETE
ciproxy-tb15-checks  head=d731a13c80846eefca38470371d63e41a70608d5  main=381da76e7e8f303993c2fafa6b79775b8ae1e422  tree=ddf829b35e9a858365e590d44a31c9b767fc2cd2
planned: plan_view golden card card_drift archscore structure class_ratchet doc_claims harness_headers cycle_lane finite_boundary env_drift layout typing_ruler mutation_table policy_lint policy_lint_hooks agreement budget_raise_gate_selftest
expected scripts: 19; ran: 1
notes: policy_lint 'self-test' read as --hooks mode; archscore run as score.py --diff main head; budget_raise_gate at tools/policy/budget_raise_gate.py (brief path tools/audit/seat/ absent)
notes: the stop-hook lint reported 6 citation errors in tools/audit/README.md (lines 292-299) on the checkout; this run edits nothing

== per script ==
plan_view	0	10
golden ABSENT-OR-NOT-RUN
card ABSENT-OR-NOT-RUN
card_drift ABSENT-OR-NOT-RUN
archscore ABSENT-OR-NOT-RUN
structure ABSENT-OR-NOT-RUN
class_ratchet ABSENT-OR-NOT-RUN
doc_claims ABSENT-OR-NOT-RUN
harness_headers ABSENT-OR-NOT-RUN
cycle_lane ABSENT-OR-NOT-RUN
finite_boundary ABSENT-OR-NOT-RUN
env_drift ABSENT-OR-NOT-RUN
layout ABSENT-OR-NOT-RUN
typing_ruler ABSENT-OR-NOT-RUN
mutation_table ABSENT-OR-NOT-RUN
policy_lint ABSENT-OR-NOT-RUN
policy_lint_hooks ABSENT-OR-NOT-RUN
agreement ABSENT-OR-NOT-RUN
budget_raise_gate_selftest ABSENT-OR-NOT-RUN

== FAIL lines (3 after) and tail of every non-zero log ==
