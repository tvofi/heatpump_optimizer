Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-docs-change-first
Model: opus because it reviews a policy text that binds every later fix review, and the owner's approval is given on this review.
Decision: whether 24e4a25e47d20451584926388d61cd1aa600a82b merges.

You are the fix reviewer (`dev/governance/roles/fix-review.md`) and the independent policy reader, not the builder; read that contract whole and work detached at the commit (`refs/heads/handoff-wip/r13-docs-change-first`, one commit on main 371bff4f1b). The builder's `RESULT.md`, `BODY.md`, `TITLE.txt` and `tool/` are on `refs/heads/probe/pre-t-build-r13-docs-change-first`; its order and the measurement behind it are in the brief of that job, the commit message and `BODY.md`. The owner chose, in place of a matrix from document parts to code, "the simpler form": the reviewer reads the documents against the change, and the verdict carries a line on it.

1. Policy: `fix-review.md` step 19, `fixer.md` step 6 and `dev/audit/README.md`'s closure step say one thing, once; they contradict no other contract, rule or ruling; a reviewer who reads only them knows what to do, when nothing is owed, and what it costs. Name each sentence you would do differently. The caps in `dev/governance/config/policy_budgets.json` were not raised; what was cut to pay for the new text lost no duty.
2. Code: with a throwaway repository and HOME, post a verdict of each word (`merge`, `blocked`, others) with the line right, missing, malformed, with the wrong head, and not owed; an old nonce; a carry; the approval and relay paths (`app_comment.sh`, `cloud_relay.sh`, `merge_train.py`) that read verdicts. No right verdict may be refused and no owed line may be missed. A refusal says what to write.
3. `docs-line` in `review_packet.py`: take 12 merges of main of your own choosing, product and tools, with at least three that change a user-facing value or label and three that change none; is the line owed where it should be, and do the printed constants and labels help? Name false ones.
4. Each new check fails for its mutant and for a second wrong form of yours. `tools/ci/selftest_closures.json`: the three re-recorded steps only. `field_coverage.mjs` was not finished at the head: run it in the background to its end. The scoped gate, `policy_lint`, `brief_lint`, `check-wave-script`, `rules_sync --check`.
5. `git merge-tree --write-tree` with `origin/main` and with `refs/heads/handoff-wip/r13-gate-1b`: clean, and the joined `fix-review.md` stands within its cap and reads as one text.
6. `BODY.md` describes this head and keeps every rule of the template.

`RESULT.md` on `refs/heads/probe/pre-t-review-r13-docs-change-first`, first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: request_changes <40-hex> <class>`, then a line `Policy: approve` or `Policy: revise <why>`, then the points with their numbers, each note with its `Carry:` to a live group. Save and push after each step; long runs in the background; read only what you need. No other push, no pull request, no comment, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-docs-change-first-review`