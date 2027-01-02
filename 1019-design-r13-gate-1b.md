Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-gate-1b
Model: opus because it decides how a review counts as independent.
Decision: what R13-GATE-writer-reviewer builds.

You are the designer (`dev/governance/roles/designer.md`) of group R13-GATE-writer-reviewer. Three notes went before; the third (1e94f8dacc, refs/heads/design/r13-gate-three-v3, step 1) got a third `revise`, so this is the re-cut, not a fourth argument. Read its review whole: refs/heads/probe/pre-t-review-r13-gate-three-v3, the part "Proposed smallest cut" and the finding that names the queue's claim commit.
Step 1a, the old way to merge, is on main. Write step 1b only, in the reviewer's shape:
1. One statement per seat, made at its start, of which session it is, as a short hash. The queue's claim commit already carries `seat=<hash>` for cloud seats: use it before inventing a ref. Say what a local seat and an Antigravity seat write, and where.
2. One comparison: the reviewer's hash differs from every writer's hash of the branch's own commits. Name the one place that asks it and the places that call that one.
3. Missing means reported, not refused, until two days of merges show no healthy case hit. Say what is counted, who reads it and what ends the two days.
4. The limit in one sentence: it catches a mistake, not a seat that lies.
Replay: the seven merges of the third note (#4967, #4962, #4958, #5017, #5019, #5016, #5021) and the last 20 merges on main, as far as origin shows who wrote: how many would be reported, how many healthy ones wrongly. No signature, no dispatcher list, no line of parents. At most 80 lines; what the build changes, file by file, with its tests. What it costs per merge in seconds.
DESIGN.md on refs/heads/design/r13-gate-1b; RESULT.md on refs/heads/probe/pre-t-design-r13-gate-1b: first line `Design ready: <40-hex head>` or `Design stopped: <why>`.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design`