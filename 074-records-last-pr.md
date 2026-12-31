Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# records-last-pr

Model: sonnet because the script exists and only learns one more pull request.
Decision: can the records be finished without hand work after one more merge?

tvofi/heatpump_optimizer, full history. refs/heads/probe/pre-t-m4-rehearse holds finish.sh, NOTES-v12.md and RESULT.md (read it whole); the records branch is refs/heads/handoff-wip/r12-m4-ready at 683dda074a. After pull request 5033 one last small product pull request merges before the records: speed of the hot-water hold (dhw_charges.py, no plan moves), one line of tools/audit/classes/p2_fact_twice.py, three README lines, and perhaps the disinfection hold of combined tanks.
1. finish.sh takes `--last <N>:<merge>` (optional) beside --late and --batch, everywhere it handles those two: delivery row, notes, checks, the tree it compares with. 5031 may also reach main inside 5033, without a merge commit of its own on GitHub: --late must then accept that its head is an ancestor.
2. The three README lines go into the product pull request; take care that the records branch no longer needs them.
3. NOTES-v12.md: a marked place for the last pull request, and the sentence for a user about each of its parts, ready to be dropped if that part does not come.
4. Rehearse `records` and `tag` with a planted last pull request, and the planted faults of the first rehearsal again.
Another seat (review-records-v12) reviews 683dda074a now: do not move that branch. Push finish.sh and NOTES-v12.md to refs/heads/probe/pre-t-records-last-pr with RESULT.md, first line INCOMPLETE until done. No pull request, no comment, no push to handoff-wip/r12-m4-ready.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `records-last-pr`