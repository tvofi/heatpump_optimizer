Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# m2-body

Model: sonnet because the facts are in the commits and reports, and tools/pr/prepr.sh grades the form.
Decision: the pull request for the late repairs opens tonight, so that GitHub's own tests run beside the review.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Head: 9e0e1697e44ccbc84a8b5af4095840bd53213c43 on refs/heads/handoff-wip/r12-m2-three-reds; main dfbf802919. You write a text, no code, and open nothing.
Write the pull request's body in the form of .github/PULL_REQUEST_TEMPLATE.md; pull request 5030's body is the model for tone and length, shorter is better. Sources: `git log dfbf802919..9e0e1697e44ccbc84a8b5af4095840bd53213c43`, `git diff dfbf802919...9e0e1697e44ccbc84a8b5af4095840bd53213c43`, the reports pre-t-review-m2j-houses-3321d46d, pre-t-review-m2j-rest-3321d46d, pre-t-review-m2-pieces-early, pre-t-m2-final-alt under refs/heads/probe/.
First paragraph: what a user gets, in plain words (the safety repairs of the running house first). Then by area: product, texts and languages, tests, governance (main's self-test limit goes from 150 to 210 minutes on a push: why). Mutation proof and null control: three each, copied from reports with their numbers. Red checks: say "to be filled at the final head" and list which of main's known reds stay: tests/stress.py's coverage floor (54 scenarios; the owner allowed it on 30 December for this merge if speed is judged against main and 2ac50c3b08 together and every scenario neither judges is listed), nightly-status. Every note that stays open ends with its Carry line; group names only as they stand in dev/programme/rosters/wave-r12-groups.json on refs/heads/handoff/audit-r12-roster.
Rules: no closing keyword beside an issue number ("leaves #N open" where one is named); no statement about anybody but code and product; no home paths; no line saying who or what wrote it. If an id of a group has no published section: "Ids of these groups without a published section stay open carries on the roster", nothing more.
Check it: node tools/policy/policy_lint.mjs --pr-body on the file and tools/audit/carry_audit.py, exact rc.
Your result ref is exactly refs/heads/probe/pre-t-m2-body: BODY.md, TITLE.txt (one line, no issue number) and RESULT.md (first line INCOMPLETE until done). 15 minutes.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `m2-body`