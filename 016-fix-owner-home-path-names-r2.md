Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md; read it and CLAUDE.md. Call the owner tvofi. Owner item R12-OWNER-HOME-PATH-NAMES: PR #4916 at 2396ff814826cb22fe12169d346436bae00ce485 (refs/heads/handoff/r12-owner-home-path-names) is red by its own change.
The App push self-test (`bash tools/pr/app_push.sh --self-test`) fails 101 of 238 checks at that head and passes on main. First failing lines:
FAIL a passing body, a clean tip and no open pull request: pushed and created (got '1', want '0')
FAIL prepr ran before the mint, the mint before the push, the push before the pull request (#678's ordering) (got 'prepr=2 mint= push= pr=', want 'ordered')
FAIL the push resets the host's credential helpers before adding the App's (got '0', want '1')
FAIL the push argv carries -c http.postBuffer=64m (got '0', want '1')
FAIL and pushes over a token-free https URL to the branch (got '0', want '1')
FAIL the created pull request carries the body file's exact bytes (got '')
Reproduce first, find the cause, fix it with the failing test as proof, and run every `--self-test` that the job holding that step runs. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first. Push to refs/heads/handoff/r12-owner-home-path-names (fast-forward only) and the body with tools/audit/seat/body_push.sh. Open and edit no pull request. Write no machine path or account name in any pushed line or body. Post DONE with the head40 and end.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-owner-home-path-names-r2`