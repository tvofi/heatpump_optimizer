# BLOCKED: fixer-r11-ci-mutation-budget, PR #4123 at 7aae7ce57be12ec502a2c1c1ee7284d187cae94b

The fire note's repair cannot be made inside its scope ("commit tests/closures.json only ... Do not edit other files").

closures-autofix summary line (job 145963579106):

    closures-autofix: skip-merge-failed -- THE REPAIR DID NOT HAPPEN.

Named script, from `tests / closures` (job 145949706462):

    INERT READS UNDER-APPROXIMATED ... tests/entities.py: tests/case_closures.json

Refusing command, run at 7aae7ce5 on Linux (strace recording, about 43 minutes):

    ./tests/derive_closures.sh --single tests/entities.py

Last lines (exit 1; tests/closures.json left unchanged, so there is nothing to commit):

    closure: tests/entities.py would drop 3 file(s) the committed closure listed; keeping them.
        dev/audit/rounds/round5/D11/seat-b/corpus_churn.py
        tests/golden/card_claimed_drift.txt
        tools/pr/figure_registry.json
    closure: files on the INERT list are actually read by tests:
      tests/case_closures.json
      remove them from INERT in tests/closure.py, or except them,
      then re-run this merge -- check refuses this pair on CI.

The merge's own repair is an edit to tests/closure.py, outside this seat's scope. #4119 (R11-HOTFIX-CASE-CLOSURES, open) makes that edit (`inert_read_owners` skips an entry INERT names) and changes tests/closures.json in the same pull request. The red is inherited from main. It clears when #4119 merges and this head is re-run on that main. The body's `tests / closures` line already says this. No commit was made and the code head is unchanged.
