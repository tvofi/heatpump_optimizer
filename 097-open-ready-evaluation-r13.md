Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# open-ready-evaluation-r13

Model: sonnet because the content is reviewed and ruled; what is left is where three files are classified, and a body.
Decision: round 13's start evaluation merges, the first of four conditions for the finders.

tvofi/heatpump_optimizer, full history with tags. Head e5585be6e2870310ddb5bb2bf8202137093d48e6 (refs/heads/eval/r13): dev/audit/yardstick/round13/EVALUATION.json with its review and the owner's 18 rulings, and three scripts under dev/audit/rounds/round13/evaluation/.
1. Join with origin/main if it moved; keep every commit (the review's sha 39df9e3498359090889f76c38d31ca8b4080880b must stay an ancestor).
2. Classify the four new files by CLAUDE.md's rule: in a measured closure if a script reads them, else on tests/closure.py's INERT list, as round 11's and 12's evaluation files are handled at main. tests/entities.py passes; `closure.py check` and `no-copies` too. If a comparison with round 12's merge shows another place that names the files (figure list, claims, layout), the same there.
3. `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD --round 13`: no gap from the evaluation.
4. No word of EVALUATION.json changes.
5. BODY.md by .github/PULL_REQUEST_TEMPLATE.md and TITLE.txt: what the evaluation says (six terms read, seven unread; 233 objects, 220 keep, 13 change, 0 remove; 17 cards accepted, 1 rejected, none holding all finders); `## Approval`: the owner's review is owed (dev/audit/yardstick/ is code-owned). prepr.sh scoped, brief_lint, policy_lint --budgets.
Push to refs/heads/handoff-wip/r13-evaluation; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-open-ready-evaluation-r13, first line INCOMPLETE until done, then `Ready: <head in 40>`. No pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `open-ready-evaluation-r13`