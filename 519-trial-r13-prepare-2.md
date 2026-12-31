Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# trial-r13-prepare-2

Model: haiku because it runs given commands and reports what they print.
Decision: may the boxes of dimension D4 start tonight. Urgent: 15 minutes.

tvofi/heatpump_optimizer. Baseline a639bc9d88b98c987119ad7bdfc177822b78a46e (refs/heads/handoff-wip/r13-trial-baseline); script B9/prepare_box.sh at a4de96bc75deefc18752dee014293abbb35a693d (refs/heads/handoff-wip/r13-trial-prepare).
1. A new HOME outside the checkout, a full clone in it with the baseline checked out, then `HOME=<that> REPO=<clone> bash prepare_box.sh`. Output, exit status, seconds, `--status`, and $HOME/prep/browser.log whole.
2. Is $HOME/prep/browser.png there, and what does it show?
3. In the worktree audit-r13-D4-s1 (or the export), with the python, NODE_PATH and PLAYWRIGHT_BROWSERS_PATH that BASELINE.md there names: run the shortest check of the browser lane, the one tests/run.sh or .github/workflows/tests.yml runs for tests/pwlane, for at most 6 minutes; the last 20 lines. If it needs a package from a closed host, name it.
4. If something fails: `env | grep -i playwright`, and where Chromium lies on this box (`find / -xdev -name 'chrome*' -perm -u+x -type f`), with versions.
No fix, no pull request, no attribution lines. RESULT.md on refs/heads/probe/pre-t-trial-r13-prepare-2, first line `Trial 2: <READY or BLOCKED>, browser lane <works or fails>`.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `trial-r13-prepare-2`