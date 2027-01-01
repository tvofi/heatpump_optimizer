Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Model: opus because judging whether a user text is true against the code has no test.
Decision: whether an untrue text in these merges goes into merge 2 of the round 12 closeout, before v12.0.0 is tagged.

# review-late-text-4965-4968-4974: late review of three text merges that carry no reviewer verdict

Repository tvofi/heatpump_optimizer. Read only; push only your result to probe/pre-t-late-4965-4968-4974 (RESULT.md first line `INCOMPLETE` or `DONE`). Contract: dev/governance/roles/fix-review.md and dev/governance/dimensions/D5.md and D6.md on main, read them first.
Run `git fetch --unshallow --tags origin` first.

Merged with an owner approval and no `Fix review:` verdict on the pull request:
- #4965 merge 1f2437be, head 4c383a50: product strings and set-up docs (7 production files, +663 -383)
- #4968 merge 555db4e3, head d15e82a4: card and test comments, mechanics docs, product strings (12 production files)
- #4974 merge 69f6d292, head 2b17eaf7: developer docs (1 production file)

First find which member heads were reviewed (search every `probe/pre-*`, `probe/rev-*`, `review/*`, `verdict/*` ref for the members' shas; a verdict counts only for the same diff; known: probe/pre-text-comments-tests-9082a648-local, probe/pre-text-dev-docs-081f855e-local, probe/pre-text-dev-docs-a98364af-local). Then, for what no verdict covers and still stands on main 5f85c2f174: (1) prove with an AST or string comparison that no production file changed behaviour, or name what did; (2) check every changed user-visible sentence, in English and in each language, against the code by running or reading the function it describes; (3) every claim of a number by its command. Skip a sentence that main or handoff-wip/r12-cloud-m2-joined* has since rewritten.

Report: a table (file, sentence, true / untrue / unclear, evidence), untrue ones first with the shortest true wording. No attribution lines, no machine names or home paths. Interim push every 20 minutes. End after 90 minutes at most.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `late-4965-4968-4974`