Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-hassfest-bump
Model: opus because every review runs on opus.
Decision: whether pull request #5046 may be approved and merged.

You are the fix reviewer (`dev/governance/roles/fix-review.md`). #5046 is Dependabot's: one line in `.github/workflows/hassfest.yml`, the pinned commit of `home-assistant/actions/hassfest` from `9e9565e68f5a70d874202871f4c4064d23814235` to `edeabbe599813c3fe3fedaca2291cb63968e4311`.
1. The new commit is on the upstream repository's own `master`, not only in a fork, and is a descendant of the old one.
2. Read what changed upstream between the two: anything that fetches or runs something new, or asks for more rights, blocks.
3. The hassfest job of the head ran with the new pin and passed; its failed test shard is a slow runner or not: say which, from its log.
`RESULT.md` on refs/heads/probe/pre-t-review-r13-hassfest-bump: first line `Fix review: merge <40-hex head>` or `Fix review: blocked <40-hex head> <class>`, then the evidence. If the upstream repository cannot be read from your box, say so in the first line instead of guessing.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review`