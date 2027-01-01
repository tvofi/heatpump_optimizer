Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-ha-deps-3

Model: opus because an error lets a changed dependency reach main without a person.
Decision: `Fix review: merge <sha>` for each of the two heads, or what blocks it.

You are an independent fix reviewer (dev/governance/roles/fix-review.md at main); you wrote none of it. tvofi/heatpump_optimizer, full history. Heads: PR 1 b1b9164b92 on refs/heads/handoff-wip/r13-ha-deps-pr1; PR 2 0774e16136 on refs/heads/handoff-wip/r13-ha-deps-pr2 (holds PR 1). Reports: refs/heads/probe/pre-t-fix-r13-ha-deps-2 (75f803babf) and the review before it, refs/heads/probe/pre-t-review-r13-ha-deps-2 (2ac74fe485).
Only the difference since that review: d1e272d047..0774e16136 and bcf4edc21f..b1b9164b92.
1. Is each finding (F1 to F5, N1 to N3, P4) gone? Run its harness at the new head, and attack each repair with a case of your own.
2. The points under "To know before the next review": rule on each.
3. check_scopes at step 3f10, red over the cap: whose is it, and does the merge make it worse?
4. State the dry run that must pass before HA_TYPING_AUTOMERGE is switched on, as steps with expected output.
RESULT.md on refs/heads/probe/pre-t-review-r13-ha-deps-3, first line INCOMPLETE until done, then one verdict line per head with 40 characters. No pull request; nothing merges before v12.0.0.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-ha-deps-3`