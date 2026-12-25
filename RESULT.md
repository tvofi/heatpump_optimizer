VERDICT: FAIL
ciproxy-tb15-checks  head=d731a13c80846eefca38470371d63e41a70608d5  main=381da76e7e8f303993c2fafa6b79775b8ae1e422  tree=ddf829b35e9a858365e590d44a31c9b767fc2cd2
planned: plan_view golden card card_drift archscore structure class_ratchet doc_claims harness_headers cycle_lane finite_boundary env_drift layout typing_ruler mutation_table policy_lint policy_lint_hooks agreement budget_raise_gate_selftest
expected scripts: 19; ran: 19
notes: policy_lint 'self-test' read as --hooks mode; archscore run as score.py --diff main head; budget_raise_gate at tools/policy/budget_raise_gate.py (brief path tools/audit/seat/ absent)
notes: the stop-hook lint reported 6 citation errors in tools/audit/README.md (lines 292-299) on the checkout; this run edits nothing

== per script ==
plan_view	0	10
golden	0	730
card	0	401
card_drift	0	10
archscore	0	288
structure	0	82
class_ratchet	0	142
doc_claims	0	693
harness_headers	1	314
cycle_lane	0	337
finite_boundary	0	219
env_drift	0	212
layout	0	32
typing_ruler	0	36
mutation_table	0	11
policy_lint	0	88
policy_lint_hooks	0	29
agreement	1	57
budget_raise_gate_selftest	0	13

== FAIL lines (3 after) and tail of every non-zero log ==
--- harness_headers rc=1
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_attrib_rss_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_attrib_rss_fails matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT min_traced_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_traced_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_traced_fails matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_memory_probed matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_never_memory_probed matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_leader_label matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_fail_threshold_mb matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT traced_fail_threshold_mb matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT clean_attrib_rule_fires matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT inject2x_attrib_rule_fires matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exists
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py header names at least one EXPECTED RESULT
    |   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=16.9s of the 60s bound
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exits 0
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py costs at most 50% of its CPU bound
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT cost_terms_batch_calls_per_gradient matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT batch_rows_per_gradient matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT null_control_batched_calls_per_gradient_delta matches header
    |   ok   an idle child past the CPU limit is not killed by it
    |   ok   a spinning child is killed at the CPU limit
    |   ok   an idle child past the wall cap reports 124
    |   ok   a bounded child runs with every BLAS pool pinned to one thread
    |   ok   a recorded run does not grade the CPU headroom (closure.py's flag)
    |   ok   an unrecorded run past half its bound still fails the headroom (null control)
    |   ok   and an unrecorded run within it passes
    |   ok   the executed harnesses leave their committed output byte-identical
    |   ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
    |   ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
    |   ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute
    |   ok   harness contract refuses planted numpy+process_time script without pins/RESULT/thread_factor
    |   ok   harness contract refuses a harness missing one pin or importing numpy before pins
    |   ok   harness contract refuses comment-only thread_factor/RESULT
    |   ok   harness contract passes loop-pinned, individually-pinned, and pure-helper scripts (null controls)
    |   ok   harness contract refuses stale exemptions and new defect keys on grandfathered files
    |   ok   harness contract passes a partial copy with no git that lacks an exempted file
    |   ok   harness contract refuses a missing exempted file, and an empty corpus, in a checkout
    | 
    | 1 of 119 HARNESS HEADER CHECKS FAILED
--- agreement rc=1
    |   pair rule-frontmatter-paths: 2 readers, 17 items, 0 divergent
    |   pair finding-class-id: 3 readers, 97 items, 0 divergent
    |   pair finder-report-form: 2 readers, 284 items, 0 divergent
    |   pair entity-names: 2 readers, 189 items, 0 divergent
    |   discovery: 944 governance code files, 3396 distinct grammars, 54 shared by two or more files
    |   REFUSED       merge-subject-pr: Unexpected token 'p', "  pair rule-"... is not valid JSON
    |   REFUSED       dead-member-liveness: Unexpected token 'p', "  pair rule-"... is not valid JSON
    |   REFUSED       governance-workflow-jobs: Unexpected token 'p', "  pair rule-"... is not valid JSON
    |   REFUSED       budget-raise: Unexpected token 'p', "  pair rule-"... is not valid JSON
    |   REFUSED       attribution: Unexpected token 'p', "  pair rule-"... is not valid JSON
    |   REFUSED       raise-justification: Unexpected token 'p', "  pair rule-"... is not valid JSON
    |   REFUSED       stored-figure-block: Unexpected token 'p', "  pair rule-"... is not valid JSON
    | RESULT divergent=0 unregistered=0 dead=0 refused=7 seconds=8.7
    | AGREEMENT REFUSED: one concept, readers that disagree or a grammar written twice and unregistered

== note added after the run (box, not a tree finding) ==
agreement rc=1 is a fault of this seat's invocation: the driver fed agreement.mjs --py-json the stdout of agreement_py.py --run, which is readable text, not JSON, so all 7 REFUSED lines are a JSON parse error. It is not a readout of divergent readers (the log shows 0 divergent pairs in its first lines). Re-run needs the script's real JSON output; not re-run here.
harness_headers rc=1 is not diagnosed: the failure is a single non-ok check reported as "1 of 119 HARNESS HEADER CHECKS FAILED", and the h9_batch_cost_loop check measured cpu=16.9s of a 60s bound. Full log is logs/harness_headers.log. Possible load-sensitivity, not confirmed.
VERDICT stays FAIL: these two rc values are recorded as they are.
