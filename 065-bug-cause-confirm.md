Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# bug-cause-confirm

Model: sonnet because each row is a blame that either holds or not, shown by git.
Decision: which of the 19 well-supported proposals replace a filled cause in the roster before v12.0.0.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Read RESULT.md at 91fb99399df0c993d15fa212129e2460bd253f95 (refs/heads/probe/pre-t-bug-cause-fill). You did not write it. Only the 19 rows whose method is "tool --files on commit(s) naming only this id", the one-item group form, or "unanimous". The 50 rows by cited functions are not used, and every other row keeps what is filled.
For each of the 19: open the repair commit and the lines it replaced, blame them yourself at the repair's parent, and read whether the named pull request really put the fault there, or only moved or reformatted the line. Verdict per row: CONFIRMED, WRONG (with the right one if git shows it) or UNDECIDED, each with file, line and the two commits.
Then write the set-bugs file with only the CONFIRMED rows from the seat's template, and try it on a copy of the roster without --push: exact rc, and `--require-recorded --round 12` before and after.
Your result ref is exactly refs/heads/probe/pre-t-bug-cause-confirm: RESULT.md (first line INCOMPLETE until done, then "CONFIRMED n of 19") and set-bugs-confirmed.json beside it, with your ref as confirmer. No other push, no pull request.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `bug-cause-confirm`