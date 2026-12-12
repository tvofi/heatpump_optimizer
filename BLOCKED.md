Question: how should the round-10 objective term `tokens_per_change` name its builder? Its group R11-PRE-TOKEN-LEDGER is done (pull request 3906 built tools/audit/seat/token_ledger.py; round_metrics.py's `tokens` line, 3644, reads its ledger), no group the roster on main can hand a build owns it, no card of round 11's EVALUATION.json names the term, and check_scopes.py reads a builder only as a receivable group or `card:<id>` (no done form).

Refusing command, at handoff head fe56be59040afc1ade0def679425643614ed3571 (graded main cd983524fb):
  python3 tools/audit/check_scopes.py --repo . --round 11
  FAIL start evaluation round=11: 2 gap(s), 12 card(s) beside the finders
     dev/audit/yardstick/round10/OBJECTIVE.json term tokens_per_change builder R11-PRE-TOKEN-LEDGER is no group the roster at the ref can still hand a build, and no card
     dev/audit/yardstick/round11/EVALUATION.json at review sha 83dc9488180379b859042b5f24b87d94a5a02c95 is missing or graded other objects than this record

The second gap is the evaluation reviewer's: it clears when the reviewer approves at a commit holding revision 7's rows (brief item 3 cannot clear it by moving the sha to main, whose objects lack the 17 rows). Base had 31 gaps; the card E11-N-P744-SCOPE line is cleared by recording merged 5854e4f69e (pull request 3658), per review note Q1.
