Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# R13-BETA-CHANNEL, repair after the first review (sonnet: three named lines, a given check)
Model: sonnet because the three lines are named and the self-test judges them
Role: fixer (dev/governance/roles/fixer.md at origin/main). Branch: take the head 00578b12712991cfc04ee4bc90a3c4bac638456f, push commits on refs/heads/handoff-wip/r13-beta-channel (fast-forward only; if the branch does not hold that head, say so and stop).
Review: refs/heads/probe/pre-t-review-r13-beta-channel, RESULT.md. Read it whole.
1. Blocking: the three mutants push_always, push_nokey and push_force in trial_run of tools/release/stamp.py must die. Add the two rows the review describes, show each mutant killed and the unchanged file passing.
2. The three notes, each in the smallest way with its own self-test row: a heading with a trailing blank is refused before the tag; the trial checks origin again right before its push and refuses when a regular version at or above its own has landed; a run without --push leaves no local tag, or says plainly how to remove it.
3. Write BODY.md for the pull request on refs/heads/handoff-body/r13-beta-channel by .github/PULL_REQUEST_TEMPLATE.md: no keyword that closes an issue, no attribution lines, no machine path.
Run: stamp.py --self-test, tests/structure.py, and the scoped gate (.claude/rules/gate-scoping.md). Nothing merges before v12.0.1; the lead opens the pull request.
Result: RESULT.md on refs/heads/probe/pre-t-fix-r13-beta-channel-2, first line INCOMPLETE until `Fix done: <40-hex>`, at most 30 lines. Start within ten minutes by pushing INCOMPLETE.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-beta-channel-2`