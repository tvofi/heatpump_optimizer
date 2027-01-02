Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-records-v12

Model: opus because the pull request changes policy, and the owner's approval under the mandate rests on this review.
Decision: `Fix review: merge <sha>` for the closing records of round 12, or what blocks them.

You are an independent fix reviewer (dev/governance/roles/fix-review.md at main); you wrote none of it. tvofi/heatpump_optimizer, full history. Under review: 683dda074a on refs/heads/handoff-wip/r12-m4-ready, against e8abc421c1b92c34d0c03020c4e1b03354bd2833 (pull request 5033, on which it will be merged). Its report, finish.sh and NOTES-v12.md: 55c85b7e or the head of refs/heads/probe/pre-t-m4-rehearse. A generated part (delivery rows, roster copy, state documents, objective record) is added by finish.sh after the merge; review the script for it.
1. Every changed policy file (.claude/workflows/audit-find.js, the dimension briefs, COMMON.md, RULINGS.md and whatever else is code-owned): does it say what the owner ruled and no more? The finder texts at 40656e6acd were reviewed before (c011d0b66f); read what changed since. Quoted rulings: against their words on issue 3394 (comment 8241494719 among them) and in the commits; a quote you cannot trace is a finding.
2. Truth: take every statement in HANDOVER.md, the root-cause notes, the round's report and NOTES-v12.md that can be measured at e8abc421c1 and measure it. For the notes also: is anything in the difference v11.3.5..e8abc421c1 that a user must do or would notice missing from them, and is the first section the action a user has to take? A last small pull request follows 5033 (speed of the hot-water hold, perhaps the disinfection hold of combined tanks, three README lines); say which sentences depend on it.
3. Does an unfinished thing read as finished anywhere? An id without a published section is an open carry and is named as unbuilt, nothing more.
4. Nothing states or implies an opinion of a person; no machine path; no private place; neutral pronouns; no attribution to a tool.
5. finish.sh: run `records` without --push against a clone where 5033 is merged locally, and try to make it pass over a fault of your own.
6. policy_lint.mjs (and --budgets), brief_lint.mjs, rules_sync --check, doc_claims.py, entities.py.
RESULT.md on refs/heads/probe/pre-t-review-records-v12, first line INCOMPLETE until done, then the verdict line with 40 characters; findings with the exact replacement text. No pull request, no comment.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-records-v12`