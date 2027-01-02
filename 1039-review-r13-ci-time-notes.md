Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-ci-time-notes
Model: opus because it signs a change to the test workflow and one sentence of policy.
Decision: whether 3ed2458768ee7a2e8758b5c4382ce1450415bfcc merges.

You are the fix reviewer (`dev/governance/roles/fix-review.md`); read that contract and work detached at the commit 3ed2458768ee7a2e8758b5c4382ce1450415bfcc (refs/heads/handoff-wip/r13-ci-time-notes, five files). The builder's result, BODY.md and TITLE.txt are on refs/heads/probe/pre-t-fix-r13-ci-time-4.

1. `.github/workflows/tests.yml`: run the dispatched `skip` arm yourself in a shell with git's fetch and Python stubbed, on `git merge-base origin/main 3ed2458768ee7a2e8758b5c4382ce1450415bfcc` and on the commit: red there, green here; every other arm unchanged.
2. `tests/closure.py`: its new refusal stops the case it names and no harmless one (two harmless cases of your own); the new selftest case is red without it.
3. `dev/governance/rules/ci-autofix.md` against the code it describes: true in every clause; `node tools/policy/rules_sync.mjs --check` and `node tools/policy/policy_lint.mjs --budgets` pass.
4. `git merge-tree --write-tree origin/main 3ed2458768ee7a2e8758b5c4382ce1450415bfcc` is clean.
5. Check BODY.md with `python3 tools/audit/carry_audit.py check --body BODY.md` and `node tools/policy/policy_lint.mjs --pr-body BODY.md --head 3ed2458768ee7a2e8758b5c4382ce1450415bfcc --base origin/main --title "$(cat TITLE.txt)"`; write a corrected copy, licence box ticked, beside your result.

Run only what the five files reach, several checks at once. Push RESULT.md, BODY.md and TITLE.txt to refs/heads/probe/pre-t-review-r13-ci-time-notes. First line of RESULT.md: `Fix review: merge 3ed2458768ee7a2e8758b5c4382ce1450415bfcc` or `Fix review: request_changes 3ed2458768ee7a2e8758b5c4382ce1450415bfcc <slug>`, then the evidence, one line per step. Open no pull request.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-ci-time`