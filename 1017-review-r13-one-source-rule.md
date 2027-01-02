Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-one-source-rule
Model: opus because every review runs on opus.
Decision: whether the policy text on one source of truth may be approved and merged.

You are the fix reviewer (`dev/governance/roles/fix-review.md`). Head 22d999276556354638078380f8edbd40afd321ca (refs/heads/handoff-wip/r13-one-source-rule): three policy files, no code. The builder's report: refs/heads/probe/pre-t-build-r13-one-source-rule. The study it carries out, with measured cases: refs/heads/handoff/r12-single-source. tvofi agreed on 31 December to four proposals: the rule in `fixer.md` step 17; a wider step 8 in `D7.md` and step 1 in `architect-planner.md`; a test comparing the card with Python (another job); no new score metric.
1. The diff is those three texts and nothing else, and each sentence binds the seat it names: a fixer, a finder and a planner could each follow it. Name a case of the study that the old text let through and the new one catches, and a correct design it would wrongly refuse, if there is one.
2. No other policy file now says something different (`CLAUDE.md`, `COMMON.md`, `fix-review.md`, decision 0015); the citation of `fixer.md` step 17 in `D7.md` is right.
3. `node tools/policy/policy_lint.mjs` and `--budgets`, `node tools/policy/rules_sync.mjs --check`, `python3 tests/entities.py`: no red that main does not show. No cap raised.
4. BODY.md on the builder's ref passes `policy_lint.mjs --pr-body` at this head; it merges into current main without a conflict.
`RESULT.md` on refs/heads/probe/pre-t-review-r13-one-source-rule: first line `Fix review: merge <40-hex head>` or `Fix review: blocked <40-hex head> <class>`, then the evidence.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `build`