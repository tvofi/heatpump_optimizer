Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-ha-deps-4

Model: opus because this workflow may later merge dependency updates without a person.
Decision: `Fix review: merge <sha>` for the second pull request of the Home Assistant dependency group, or what still blocks it.

You are an independent fix reviewer (dev/governance/roles/fix-review.md at main); you wrote none of it. tvofi/heatpump_optimizer, full history. The delta only: `git diff 0774e1613628 fb51262cbed2f7413317d38fb6cb98457ffbe910` on refs/heads/handoff-wip/r13-ha-deps-pr2; report at refs/heads/probe/pre-t-fix-r13-ha-deps-3. The review with G1: refs/heads/probe/pre-t-review-r13-ha-deps-3.
1. G1, with your own first harness: an added pin nobody requires, a pin moved down, two added pins that name each other, all refused by name; the ordinary update passes.
2. The new split prepare, check, publish: can anything that runs the new lock change what publish reads, other than the one exit code? Read the workflow as run, permissions and artifacts included.
3. Compiling builds only main's own source-only pins: show it red with a new source-only release.
4. The open points O1 and O2: is what they say true, and is automatic merging still off by default until the owner says otherwise? State whether either must be closed before it is switched on.
5. Take away five new conditions, your choice: a self-test goes red. Joins with main 3e0d92eee2 without a conflict.
RESULT.md on refs/heads/probe/pre-t-review-r13-ha-deps-4, first line INCOMPLETE until done, then the verdict line with 40 characters. No pull request, no comment, no repository variable; nothing merges before v12.0.0.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-ha-deps-4`