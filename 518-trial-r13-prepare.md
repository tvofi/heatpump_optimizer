Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# trial-r13-prepare

Model: haiku because it runs given commands and reports what they print.
Decision: may all sixteen finder boxes start on this script tonight. Urgent: about 30 minutes, report early.

tvofi/heatpump_optimizer. Baseline a639bc9d88b98c987119ad7bdfc177822b78a46e (refs/heads/handoff-wip/r13-trial-baseline); scripts <box>/prepare_box.sh at db5b0de315bba364c07cb3f588231c2b21533df3 (refs/heads/handoff-wip/r13-trial-prepare).
1. For each of B14, B9, B7, B11, one after the other: an own HOME (`mkdir -p $PWD/../h-<box>`), an own full clone there as repo with the baseline checked out, then `HOME=<that> REPO=<clone> bash prepare_box.sh`. Keep the whole output, the exit status and the seconds; then `bash prepare_box.sh --status` with the same HOME. If one says BLOCKED, keep the log of the failed part (last 40 lines) and go on with the next box. Change nothing in the script.
2. After the four: --status of each again, until warm, counts and d14 have ended or 20 minutes have passed; report rc and seconds of each, and the last 15 lines of a part that failed.
3. In the clone of B14: `git status --short | head`, and in the worktree audit-r13-D3-s1 `git log --oneline -2`.
4. `curl -sS -L -m 20 -o /dev/null -w '%{http_code} %{url_effective}\n'` to: https://contributors.home-assistant.io/core/quality-scale/ , https://www.bestpractices.dev/ , https://genai.owasp.org/ , https://www.iso.org/ , https://github.com/tvofi/heatpump_optimizer , https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/README.md , https://img.shields.io/ , https://developer.tibber.com/ , https://my.home-assistant.io/ , https://www.python.org/ , https://hacs.xyz/ , https://buymeacoffee.com/ . Table: reached or refused.
No fix, no pull request, no attribution lines. Push RESULT.md to refs/heads/probe/pre-t-trial-r13-prepare after step 1 (first line `Trial: prepare READY <n> of 4, rest running`) and again at the end (`Trial: prepare READY <n> of 4, done`).


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `trial-r13-prepare`