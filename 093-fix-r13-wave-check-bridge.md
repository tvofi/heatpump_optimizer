Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-wave-check-bridge

Model: sonnet because the two rows are named and both ends can be run to show the repair.
Decision: pull request 5037 (finders cover every universe) can pass GitHub's wave-script check; round 13's finders wait for it.

tvofi/heatpump_optimizer, full history. Read CLAUDE.md, dev/governance/roles/fixer.md, .github/PULL_REQUEST_TEMPLATE.md at main. Base: origin/main as it stands.
GitHub grades a pull request's .claude/workflows/audit-find.js with main's copy of tools/policy/check-wave-script.mjs. At head 558d111d6a2eed76131ebde728ef8cc1251c9bc9 (branch policy/r13-finder-full-universe) main's copy prints 337 passed, 2 failed; the branch's own copy 383 passed, 0 failed. The two rows:
 - "once D15.md exists, its finders carry the named bundle and export, or are told to report every step unfinished"
 - "a seat whose report carries no denominator is dispatched twice, ends missing, and intake does not run"
1. In main's tools/policy/check-wave-script.mjs alone, let these two rows accept main's audit-find.js and the branch's, each by what that script promises: the old form whole, or the new form whole, never a mixture and never less than either demands today. A driver that does neither must still fail: show one planted fault per row and form.
2. Prove at both ends, with the new checker: main's audit-find.js, all passed; the branch's audit-find.js (`git checkout 558d111d6a -- .claude/workflows/audit-find.js` and the other files its rows read, in a copy), all passed. And the old checker on the branch: the two named failures, no third.
3. The branch rewrites these rows itself. Its merge with this change must be clean or trivially resolved: run `git merge-tree`, and say which text wins (the branch's, which knows the new form only).
4. No other row, no other file unless a check demands it. brief_lint, policy_lint with --budgets, structure.py, prepr.sh scoped.
5. BODY.md by the template and TITLE.txt (`test(governance): ...`); no attribution lines.
Push the head to refs/heads/handoff-wip/r13-wave-check-bridge; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-wave-check-bridge, first line INCOMPLETE until done, then `Fix done: <head in 40>`. No pull request.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-wave-check-bridge`