Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-plant-build-speed

Model: opus because it touches what a prepared plant copies, where a missed field gives a wrong plan silently.
Decision: whether dev/audit/rounds/round4/D7/sysid_estimator_frontier.py ends under 240 s on GitHub's slowest runner, so that main and pull requests stop going red by chance.

tvofi/heatpump_optimizer, full history; dev/governance/roles/fixer.md at main. Base: d80588f0e958218565f31c69e6af301c52c4386d (refs/heads/handoff-wip/r13-step-speed), being reviewed; report refs/heads/probe/pre-t-fix-r13-step-speed, section "Where the frontier script's time goes". A second small change on top of it, on a ref of its own.
1. The build of a plant (about 118,000 in that script, 24 % of its time): copy only what can be edited in place instead of the deep copy of all; do not scan scalar types for editable fields. The builder's estimate is 10 % of the script together. Anything simpler that removes the rebuild where nothing changed is better.
2. General and simple: one mechanism for every house, derived from the field types, so that a field added later is covered without a list being typed. A pin: a new field of an editable type is copied and watched.
3. Never stale: the predecessor's stale.py, thread.py, crash.py and ident.py on refs/heads/probe/pre-t-review-r13-step-speed; bit identity on random houses of one to three zones and every store setup.
4. The script's processor time, base and head, five alternating, and scaled to the slow runner (342 s before the first repair). Say plainly whether it gets under 240 s there. Cut no test, raise no limit.
5. guard_pins, features_model, golden in drift mode, structure without a raise, mutation_table changed scope --max 0, prepr.sh scoped.
Push to refs/heads/handoff-wip/r13-plant-build-speed; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-plant-build-speed, first line INCOMPLETE until done, then `Fix done: <head in 40>`. No pull request, no attribution lines.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-plant-build-speed`