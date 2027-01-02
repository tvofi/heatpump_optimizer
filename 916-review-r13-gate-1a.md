Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-gate-1a

Model: opus because this decides the only way into main, for every seat.
Decision: `Fix review: merge <sha>` for each of the two branches, or the findings that block it; nothing merges before v12.0.0.

You are an independent fix reviewer (dev/governance/roles/fix-review.md at main); you wrote none of it. tvofi/heatpump_optimizer, full history. Base main dfbf802919.
- refs/heads/handoff-wip/r13-gate-1a ea4b22cacc8d0753eacb332784c039e527048500 (the old way to merge removed; each merge call reads a green `gate`)
- refs/heads/handoff-wip/r13-gate-trial 53a9d71a08f429a1fd3c71df8b45d633f2a17052 (the kind `record`, two SHADOW lines, nothing decides)
- the builder's report: refs/heads/probe/pre-t-build-r13-gate-1a 639dabfee22245e8c5258f5e1e93d0c52fe10783; the approved design it names.
1. Look for a merge path left without a green `gate` read: every place that calls GitHub's merge, sets auto-merge, pushes to main, or writes a green status. The builder found one that the design's list lacked; find the next.
2. Between the read and the merge: a head that moves, a check rerun, a red that arrives late, a `gate` from another commit or another workflow of the same name.
3. Was a protection lost with the 2111 removed lines? Take each removed test: what did it guard, and who guards it now?
4. The trial must not be able to change an outcome: break each new part and see that the exit code stays.
5. Join the two branches and run their self-tests and tests/entities.py on the joined tree (the builder did not).
6. List each policy text that changed, in one line each, for the owner's approval.
Self-tests side by side, a log each. RESULT.md on refs/heads/probe/pre-t-review-r13-gate-1a, first line INCOMPLETE until done, then one verdict line for each branch. Facts about code and tools only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-gate-1a`