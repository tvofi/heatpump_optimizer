head=63d4de3282c864a1f18aaa03d788ab1997ceac92
target=HEAD
main=a331d3f6988c0b5738ed975c3dce9c477e4c4af2
merged-tree=e3da65da675e7910ed41b6e8017448de6c30f448
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=1 133 gated steps selected (MODE: FULL, a gate file changed: .github/workflows/governance.yml); run in the instrument-self-tests job's step order, each run: text as written in governance.yml, SELFTEST_TRACE empty; 108 passed in the earlier attempt, 27 re-run after a driver fix (always() condition), 1 failed: loop-ledger (rc=1); 5 uses: steps and 2 trace-only steps not run
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL
Cause of loop-ledger rc=1: tools/audit/seat/loop_ledger.py:340 reads round_metrics.SUBJECT, which this PR deletes from tools/audit/seat/round_metrics.py (the merge subject regex moved to topic_grammar.MERGE_SUBJECT); the self-test raises AttributeError. Reproduced in the merged worktree; main still defines SUBJECT.

--- last 60 lines of loop-ledger log (selftests rc=1) ---
ok    NULL: hotfix share: no merged group reads none, never 0%
ok    hotfix share: only a merged group counts, a machinery hotfix over them
ok    hotfix share: a product hotfix is an escape, not a machinery one
ok    hotfix share is read beside an unread loop line
ok    a non-escape hotfix owes found_by: refix reads unread, escapes stay read
ok    owned_split splits by dimension, and is unread with an unrecorded escape
ok    k counts a countermeasure's children in every period, not only its own
ok    refix counts only a follows naming a roster group
ok    a group with no entry time falls in the week unentered
ok    a group carried into a later roster is counted once in its week
ok    an unrecorded list names its first five groups, and an ellipsis only past five
ok    owed: a plain group owes nothing; a machinery hotfix owes no owned_by
ok    generation: a cycle and a missing parent are None
ok    history: each group's week is its first roster entry, carried into a later roster or not
ok    --dir has no history: its weeks are unread
ok    reds: a red and a later green run at one head_sha reads external
ok    reds: a red cleared at its head by a later edit run reads its own pull request, never external
ok    reds: a red cleared at its head by a later label run reads its own pull request, never external
ok    reds: a red cleared at its head by a later kernel-points run reads its own pull request, never external
ok    reds: a red cleared at its head by a later review run reads its own pull request, never external
ok    reds: the first later green at the head decides its kind: an edit before a code run reads the pull request
ok    NULL reds: a code run before an edit run at the head reads external, never the pull request
ok    reds: a re-judging green at a head naming no pull request reads unread
ok    reds: a green at the head whose title None does not parse reads unread, never external
ok    reds: a green at the head whose title 'Merge branch x' does not parse reads unread, never external
ok    reds: a green at the head whose title 'CI code pr=5' does not parse reads unread, never external
ok    reds: a green run before the red at its head_sha clears nothing: uncleared, never external
ok    reds: a gate red at attempt 1 and green at attempt 2 of one run reads external, on the attempt's own row
ok    reds: the same run with no job listing reads unread, the count unread with it, and is never dropped
ok    reds: a green attempt before the red one clears nothing
ok    reds: a gate that did not conclude failure is no red
ok    reds: a failed first attempt with no job listing reads unread
ok    reds: a main red with no later green and no red spell read reads uncleared, never unread
ok    reds: a run on the branch main that is no push is a head row and opens no red spell
ok    reds: a listing cached at an older attempt is no listing
ok    reds: a red cleared by a later commit of its own pull request reads #<that pull request>
ok    reds: another pull request's green clears nothing
ok    reds: the pull request's green before the red clears nothing
Traceback (most recent call last):
  File "/tmp/claude-0/-home-user-heatpump-optimizer/9118f429-194b-59b1-9cb9-6b1927ec8570/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 923, in <module>
    sys.exit(main(sys.argv[1:]))
             ~~~~^^^^^^^^^^^^^^
  File "/tmp/claude-0/-home-user-heatpump-optimizer/9118f429-194b-59b1-9cb9-6b1927ec8570/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 439, in main
    return self_test(not a.no_mutants)
  File "/tmp/claude-0/-home-user-heatpump-optimizer/9118f429-194b-59b1-9cb9-6b1927ec8570/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 915, in self_test
    _self_test_reds(check, Path(tmp), repo)
    ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
  File "/tmp/claude-0/-home-user-heatpump-optimizer/9118f429-194b-59b1-9cb9-6b1927ec8570/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 564, in _self_test_reds
    got = lines(spell, listed, subj)
  File "/tmp/claude-0/-home-user-heatpump-optimizer/9118f429-194b-59b1-9cb9-6b1927ec8570/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 488, in lines
    return red_lines(d, (subjects or {}).get)
  File "/tmp/claude-0/-home-user-heatpump-optimizer/9118f429-194b-59b1-9cb9-6b1927ec8570/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 392, in red_lines
    got = gate_reds(Path(d), subject)
  File "/tmp/claude-0/-home-user-heatpump-optimizer/9118f429-194b-59b1-9cb9-6b1927ec8570/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 373, in gate_reds
    word, why = cause(r, attempt, gates)
                ~~~~~^^^^^^^^^^^^^^^^^^^
  File "/tmp/claude-0/-home-user-heatpump-optimizer/9118f429-194b-59b1-9cb9-6b1927ec8570/scratchpad/wt/tools/audit/seat/loop_ledger.py", line 340, in cause
    m = round_metrics.SUBJECT.match(subject(op.get("head_sha")) or "")
        ^^^^^^^^^^^^^^^^^^^^^
AttributeError: module 'round_metrics' has no attribute 'SUBJECT'
TOKENS input_tokens=136 output_tokens=27512 cache_creation_input_tokens=89608 cache_read_input_tokens=6033171 turns=63
METER started=2026-12-13T08:17:59Z finished=2026-12-13T09:24:41Z wall_s=4002 logs_bytes=3001277 model=claude-haiku-5-5
