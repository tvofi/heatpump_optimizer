Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# repair-r13-docs-change-first

Model: sonnet because the reviewer spelled out every repair and each has a check.
Decision: a head the same reviewer can answer with `merge`, or the block that remains.

You are the fixer after the first review (dev/governance/roles/fixer.md at main). tvofi/heatpump_optimizer, full history. Take over the branch, do not start anew.
- Branch refs/heads/handoff-wip/r13-docs-change-first, head 24e4a25e47d20451584926388d61cd1aa600a82b; report, body and title on refs/heads/probe/pre-t-build-r13-docs-change-first.
- The review: refs/heads/probe/pre-t-review-r13-docs-change-first at 2917dcf38fcb, RESULT.md. Read it whole.
1. Repair B1 to B4 as it says. B1: name the ref outside the playbook section. B2: "steps 1 to 17 and 19", and one sentence with the line in docs/CONTRIBUTING.md. B3: any reason with a word character, without regard to case; `none: none` refused; its rows in the self-test. B4: one check for each of the three, shown red without the code it pins.
2. Its wording notes: take the four of section 1, and every later note marked for this change's repair. The file caps hold: pay a line with a line, raise nothing.
3. Merge origin/main only on a conflict. Run brief_lint.mjs, policy_lint.mjs, rules_sync.mjs --check, both self-tests whole and every self-test whose recorded closure holds a changed file (tools/ci/selftest_scope.py), to their ends, and quote their last lines.
Long runs in the background, in waits of at most five minutes; PROGRESS.log on your comms ref as the seat kit says. Push the branch, then RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-repair-r13-docs-change-first, first line INCOMPLETE until all is through, then `Fix done: <40-hex>`. No pull request, no comment. Facts about code and tools only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `repair-r13-docs-change-first`