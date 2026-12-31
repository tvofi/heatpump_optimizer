Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-finder-scope-3

Model: opus because these texts decide what every finder of round 13 examines and what counts as examined.
Decision: `Fix review: merge <sha>` so that the texts can open right after the v12.0.0 tag, or what still blocks it.

You are an independent fix reviewer (dev/governance/roles/fix-review.md at main); you wrote none of it. tvofi/heatpump_optimizer, full history. The delta: `git diff 40656e6acd23b24a27e4bed7667192ad3ef4ec81 852f19fa4f` on refs/heads/handoff-wip/r13-finder-scope-2; report at refs/heads/probe/pre-t-fix-finder-scope-2 (12ad1e47cf); the earlier review with notes 1 to 11 is c011d0b66f. A small part of the older texts goes to main with the records of round 12 (handoff-wip/r12-m4-ready).
The owner's ruling, 2026-12-31: "All finders, in every round, should always cover the full universe of that dimension. Rerunning on old ground can find new bugs".
1. Notes 3 to 11: answered or not, read in the files. Does any new sentence add direction the ruling does not carry, or leave an escape by which a step reads as covered when it is not?
2. Take away six of the new conditions in audit-find.js and audit-verify.js, your choice: a case of check-wave-script.mjs goes red.
3. Note 4 and D3: with 13491 sites and three boxes the round cannot pass intake without `args.relaunch`. Is that wanted by the text, is it loud, and can the round deadlock? Say what is simplest that keeps the ruling whole.
4. The capacity figures (44 boxes, 23 with the pre-screen): recompute from ev/; say what they assume.
5. Joins with handoff-wip/r12-m4-ready without a conflict; the checks of the report at the joined tree.
RESULT.md on refs/heads/probe/pre-t-review-r13-finder-scope-3, first line INCOMPLETE until done, then the verdict line with 40 characters. No pull request, no comment; nothing merges before v12.0.0.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-finder-scope-3`