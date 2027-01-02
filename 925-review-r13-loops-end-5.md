Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-loops-end-5

Model: opus because it is the verdict on a tool that ends other processes.
Decision: `Fix review: merge ac55a8396f0b96488f049d38b45af8a8a79f1280`, or what still blocks it.

You are an independent fix reviewer (dev/governance/roles/fix-review.md at main); you wrote none of it. tvofi/heatpump_optimizer, full history. Head ac55a8396f0b96488f049d38b45af8a8a79f1280 on refs/heads/handoff-wip/r13-loops-end; last reviewed head e11e359b2c194ffe5183029f801e886e6989554d (verdict 38b45275a7670699d9a1ddbd48567b0fd0493dbe on refs/heads/probe/pre-t-review-r13-loops-end-4, its only block F4). The repair report: 2d4f41de138a12de1a1c60f93f94d172ab3b9b34 on refs/heads/probe/pre-t-fix-r13-loops-end-5.
Read only `git diff e11e359b2c194ffe5183029f801e886e6989554d ac55a8396f0b96488f049d38b45af8a8a79f1280`.
1. F4: that verdict's harness/disk4.py at both heads; does any line the watcher writes still bypass the helper; can the helper hide something the owner has to see (the session hook must still print it)?
2. The small repairs beside it (a NUL in head_ref, the raised settle time, the new checks): right, and does the longer settle time slow or hide anything?
3. Remove each new line in turn: a self-test goes red. The self-tests of the changed files, side by side.
Everything else was judged earlier and is not opened again. RESULT.md on refs/heads/probe/pre-t-review-r13-loops-end-5, first line INCOMPLETE until done, then the verdict line. No pull request; nothing merges before v12.0.0.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-loops-end-5`