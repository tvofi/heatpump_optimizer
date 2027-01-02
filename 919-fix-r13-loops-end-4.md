Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-loops-end-4

Model: opus because three review rounds each found new faults in the same tool; the next step must make it smaller.
Decision: whether the tool that ends stale loops is ready for round 13, or is cut down to what is proven.

tvofi/heatpump_optimizer, full history. Head d4af157ba4962ca9453648bd744310b38a66dcc2 on refs/heads/handoff-wip/r13-loops-end; base dfbf802919. Third verdict: 0edcedae9e2fe61b714de2a75ab527edad6941c7 on refs/heads/probe/pre-t-review-r13-loops-end-3 (blocks F1, F2, F3, with replays in harness/).
1. Three rounds on one tool is a design signal: first list each state, source and refusal the tool has, and what each protects. Then remove what can go. Candidates: a head read from anywhere but origin (F2: no local ref ever answers; anything but a plain answer is a failed reading); more than one owner of the pid file and the registration (F1: whoever wrote a file removes it, nobody else).
2. Repair F1 to F3 inside that smaller design, each with a check red before and green after. Nothing the earlier rounds proved may be lost: replay B1 to B5 and N1 to N5 with the reviewers' harnesses in their refs.
3. Report lines before and after; the change should be smaller than it was.
Self-tests of the changed files side by side, a log each; macOS bash 3.2 rules. No pull request; nothing merges before v12.0.0.
Your result refs are exactly refs/heads/handoff-wip/r13-loops-end (on top of its head) and refs/heads/probe/pre-t-fix-r13-loops-end-4 (RESULT.md, first line INCOMPLETE until done).

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-loops-end-4`