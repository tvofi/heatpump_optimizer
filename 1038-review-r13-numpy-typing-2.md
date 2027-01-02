Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-numpy-typing-2
Model: opus because a fix review is adversarial judgement.
Decision: whether the numpy 2.6 typing change may open as a pull request.

Round 2, by dev/governance/roles/fix-review.md. Round 1 (`probe/pre-t-review-r13-numpy-typing`) was request_changes at `4ee90bafc7b884d12eed9d67ecac354da34f4f5d` for stale-pins alone: types and values were right. New head `6752fa39441151e440d574f1f1e9e590e5bd1187` on `refs/heads/handoff-wip/r13-numpy-typing-2`. Judge only `git diff 4ee90bafc7b884d12eed9d67ecac354da34f4f5d 6752fa39441151e440d574f1f1e9e590e5bd1187` and that the one finding is settled.
1. No production, budget, golden, claim or version file differs between the two commits.
2. The eight deleted rows name lines that no longer exist; each of the nine added rows is killed by its recorded script (drive all nine); `mutation_table.py --scope changed --base <merge base> --max 0` accepts at the head and merged with main.
3. `tests/typing_ruler.py --mypy` with main's pins and with pull request 5056's pins.
4. Write BODY.md and TITLE.txt beside RESULT.md, by .github/PULL_REQUEST_TEMPLATE.md, checked with `node tools/policy/policy_lint.mjs --pr-body` (what changed, mutation proof, null control; "the numpy 2.6.0 update needs it"; no issue is closed).
`RESULT.md` on `refs/heads/probe/pre-t-review-r13-numpy-typing-2`: first line INCOMPLETE until done, then `Fix review: merge 6752fa39441151e440d574f1f1e9e590e5bd1187` or `Fix review: request_changes 6752fa39441151e440d574f1f1e9e590e5bd1187`. Batch the runs in the background. No pull request, no comment, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-numpy-typing-2`