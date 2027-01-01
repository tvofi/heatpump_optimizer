Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-ha-deps-3

Model: opus because an error lets a foreign package reach main without a person.
Decision: is the automatic Home Assistant update ready for its merge verdict?

You are a fixer (dev/governance/roles/fixer.md at main). tvofi/heatpump_optimizer, full history. PR 2 at 0774e16136288660d8dc10700e953e296b31453e (refs/heads/handoff-wip/r13-ha-deps-pr2) is blocked by G1 of refs/heads/probe/pre-t-review-r13-ha-deps-3 (39e3092f97, read it whole; harness/ holds live.py and repair_check.py). PR 1 (b1b9164b92) is approved: do not touch it.
1. G1, as the review writes it, in verify_bundle: an added pin must be named by a changed pin's requires_dist (unread: refused), and no pin moves down unless the target requires that version. Tests first; the review's four rows before and after; the control still passes.
2. Its cause: `prepare` runs code of the new lock and writes the bundle afterwards in the same step, so the bundle is only as trustworthy as that job. Say whether the bundle can be written and sealed before anything of the new lock runs (another job, or the order of the steps), and do it if it makes the whole simpler; if not, say why not in one paragraph.
3. This is the third block of one class. List every way a taken-over `prepare` can still influence what `publish` pushes, each with the condition that stops it, or as open. An open one is a finding, not a note.
4. The checks of the last round again: attack.py, state.py, mutate.py with the new code, entities, doc_claims, typing_ruler, structure, closure check, joined with main.
Push to refs/heads/handoff-wip/r13-ha-deps-pr2 (forward only); RESULT.md on refs/heads/probe/pre-t-fix-r13-ha-deps-3, first line INCOMPLETE until done, then `Fix done: <sha40>`. No pull request, the repository variable stays untouched; nothing merges before v12.0.0.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-ha-deps-3`