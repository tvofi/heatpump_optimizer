Question: the closures repair for PR #4130 needs an edit to tests/closure.py (INERT_EXCEPT). The fire note forbids editing any file but tests/closures.json. Who authorises that edit, or who makes it?

Fire: standing-dispatch 2026-12-06T10:50Z, repair, PR #4130, head 41603df593256c2e0faf5c45c3e0fb43be82e5a1.

closures-autofix summary line (job 145970113130):
    closures-autofix: skip-merge-failed -- THE REPAIR DID NOT HAPPEN.
Script it names: tests/entities.py. The closures job (145952155874) says:
    INERT READS UNDER-APPROXIMATED
      tests/entities.py: tests/mutation_survivors.json
      tests/entities.py: tools/audit/check_scopes.py
      tests/entities.py: tools/audit/enumerate.py

Refusing command, run on Linux in a worktree at 41603df593:
    ./tests/derive_closures.sh --single tests/entities.py
It recorded the script (exit 0) and then refused the merge. Last lines:
    closure: tests/entities.py would drop 3 file(s) the committed closure listed; keeping them.
        dev/audit/rounds/round5/D11/seat-b/corpus_churn.py
        tests/golden/card_claimed_drift.txt
        tools/pr/figure_registry.json
    closure: files on the INERT list are actually read by tests:
      tests/mutation_survivors.json
      tools/audit/check_scopes.py
      tools/audit/enumerate.py
      remove them from INERT in tests/closure.py, or except them,
      then re-run this merge -- check refuses this pair on CI.
tests/closures.json was left byte-identical, so there is nothing to commit.

The repair that is already in the tree: add the three files to INERT_EXCEPT in tests/closure.py. That is the route the entries at tests/closure.py:682-689 took (prefix stays INERT, file joins the recorded closure). Then re-run the --single derivation and commit tests/closures.json. The branch adds tests/mutation_survivors.json (+108 lines), and tests/entities.py now reads it.
