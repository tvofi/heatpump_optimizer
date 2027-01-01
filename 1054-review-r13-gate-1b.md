Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-gate-1b

Model: opus because this names who reviewed what, for every seat.
Decision: `Fix review: merge <sha>` or `Fix review: request_changes <sha>` with the findings that block it.

You are an independent fix reviewer (dev/governance/roles/fix-review.md at main); you wrote none of it. tvofi/heatpump_optimizer, full history.
- refs/heads/handoff-wip/r13-gate-1b f6b9e7ec9b6e6ec9cd2055e1e032cf17511a8daf, base main 8eef4ff1b8be7808075df70a4a96b467a687d698.
- the builder's report, body and title: refs/heads/probe/pre-t-build-r13-gate-1b-2 (RESULT.md, BODY.md, TITLE.txt); the approved design and its review notes are the ones the body names.
1. The design's notes 1, 2, 3, 4, 6, 7, 8 and 9: is each built, and does a control go red when you remove it? Notes 5 and 10 and the two local-machine checks are carried: is each carry line in the body true and sent to a live group?
2. tools/ci/seats.py: try a wrong, missing, copied or reused name, two seats with one name, a seat started inside another seat's box, and a name with characters a shell or a git ref treats specially. What does `me`, `name`, `ask` and `report` say each time, and can one of them claim a name it did not get?
3. The body says nothing refuses. Break each new part: does any caller's exit code or outcome change? Every changed script under tools/audit/seat/ must do its old work when seats.py is absent, slow or fails.
4. .claude/hooks/session-start.sh: a local machine, a cloud box, and a box without python3.
5. Was a check or a line of policy lost? List every changed policy text in one line each, for approval under mandate 7995383668.
6. The builder reads tests/typing_ruler.py red at 29 on its branch and on untouched main in its box. Confirm on both, and say whether main's own CI shows it.
Run the self-tests the diff reaches side by side, a log each; long runs in the background. Do not read anything under a path named plants. RESULT.md on refs/heads/probe/pre-t-review-r13-gate-1b, first line INCOMPLETE until done, then the verdict line, then the findings. Facts about code and tools only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `gate-1b-review`