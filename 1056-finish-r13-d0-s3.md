Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# finish-r13-d0-s3

Model: opus because the joined table can hold a new finding, and that is a finder's judgement.
Decision: dimension D0 is complete and its findings go to the judge.

You finish the report of finder D0-s3 (audit round 13, price optimality), whose session stopped answering. Repository tvofi/heatpump_optimizer. Read dev/governance/roles/COMMON.md and dev/governance/dimensions/D0.md (step M8 above all) in a clean checkout of the baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Do not read another finder's report, GitHub, or anything under a path named plants.
1. Its work: refs/heads/handoff-wip/finder-r13-D0-s3 at e7779a208dc03a9e632e396dbea5e267c32a1d4f, seats/D0-s3/ (REPORT.json, REPORT.md, its harnesses, results/). Put seats/D0-s3/ into dev/audit/rounds/round13/D0/s3/ of the checkout. Nothing already measured is run again.
2. 88 cells of D0.M8 are left for you (point 5). Start them first, detached, four workers, with the interpreter of the CI pin set: a small run_cells.py beside oracle.py that calls oracle.one((cell, False)) for each and appends the rows to rows.jsonl (the helpers' RESULT.md below says how they did it).
3. 335 further cells were run by five helper boxes with the same code: rows.jsonl on refs/heads/probe/pre-t-help-r13-d0s3-1 to -5 (each complete when its RESULT.md says `Cells done`). Join all rows to results/oracle.jsonl, each cell once, and run oracle_sum.py over the whole.
4. Read the joined table as D0.md's M8 asks, 48 h cells beside 24 h and 6 h. A regret that stands out is a finding only under COMMON.md's rules (an executed number, a null control, a perturbation); number it from D0-s3-11 on. Then update D0.M8's coverage row, the unfinished list (C12 and C13 stay: the bundle is private and not in the tree) and REPORT.md. Findings that stand keep their ids and text.
Save every ten minutes: seats/D0-s3/ whole and RESULT.md on refs/heads/probe/pre-t-finish-r13-d0-s3; first line INCOMPLETE until all is joined, then `Report done: <number of findings>, new: <ids or none>`. Waits of at most five minutes; never end your turn with cells running. Facts about code and tools only.
5. Your cells:
```
summer_negative/winter_cold/two-zone/dhw/manual-valve-buffer/48h
summer_negative/winter_cold/two-zone/dhw/valve-storage/48h
summer_negative/winter_cold/two-zone/dhw/wood/48h
summer_negative/winter_cold/two-zone/no-dhw/flow-setpoint-behind-valve/48h
summer_negative/winter_cold/two-zone/no-dhw/manual-valve-buffer/48h
summer_negative/winter_cold/two-zone/no-dhw/valve-storage/48h
summer_negative/winter_cold/two-zone/no-dhw/wood/48h
summer_negative/winter_mild/single-zone/dhw/flow-setpoint-behind-valve/48h
summer_negative/winter_mild/single-zone/dhw/manual-valve-buffer/48h
summer_negative/winter_mild/single-zone/dhw/valve-storage/48h
summer_negative/winter_mild/single-zone/dhw/wood/48h
summer_negative/winter_mild/single-zone/no-dhw/flow-setpoint-behind-valve/48h
summer_negative/winter_mild/single-zone/no-dhw/manual-valve-buffer/48h
summer_negative/winter_mild/single-zone/no-dhw/valve-storage/48h
summer_negative/winter_mild/single-zone/no-dhw/wood/48h
summer_negative/winter_mild/two-zone/dhw/flow-setpoint-behind-valve/48h
summer_negative/winter_mild/two-zone/dhw/manual-valve-buffer/48h
summer_negative/winter_mild/two-zone/dhw/valve-storage/48h
summer_negative/winter_mild/two-zone/dhw/wood/48h
summer_negative/winter_mild/two-zone/no-dhw/flow-setpoint-behind-valve/48h
summer_negative/winter_mild/two-zone/no-dhw/manual-valve-buffer/48h
summer_negative/winter_mild/two-zone/no-dhw/valve-storage/48h
summer_negative/winter_mild/two-zone/no-dhw/wood/48h
summer_typical/shoulder/single-zone/dhw/flow-setpoint-behind-valve/48h
summer_typical/shoulder/single-zone/dhw/manual-valve-buffer/48h
summer_typical/shoulder/single-zone/dhw/valve-storage/48h
summer_typical/shoulder/single-zone/dhw/wood/48h
summer_typical/shoulder/single-zone/no-dhw/flow-setpoint-behind-valve/48h
summer_typical/shoulder/single-zone/no-dhw/manual-valve-buffer/48h
summer_typical/shoulder/single-zone/no-dhw/valve-storage/48h
summer_typical/shoulder/single-zone/no-dhw/wood/48h
summer_typical/shoulder/two-zone/dhw/flow-setpoint-behind-valve/48h
summer_typical/shoulder/two-zone/dhw/manual-valve-buffer/48h
summer_typical/shoulder/two-zone/dhw/valve-storage/48h
summer_typical/shoulder/two-zone/dhw/wood/48h
summer_typical/shoulder/two-zone/no-dhw/flow-setpoint-behind-valve/48h
summer_typical/shoulder/two-zone/no-dhw/manual-valve-buffer/48h
summer_typical/shoulder/two-zone/no-dhw/valve-storage/48h
summer_typical/shoulder/two-zone/no-dhw/wood/48h
summer_typical/summer_cool/single-zone/dhw/flow-setpoint-behind-valve/48h
summer_typical/summer_cool/single-zone/dhw/manual-valve-buffer/48h
summer_typical/summer_cool/single-zone/dhw/valve-storage/48h
summer_typical/summer_cool/single-zone/dhw/wood/48h
summer_typical/summer_cool/single-zone/no-dhw/flow-setpoint-behind-valve/48h
summer_typical/summer_cool/single-zone/no-dhw/manual-valve-buffer/48h
summer_typical/summer_cool/single-zone/no-dhw/valve-storage/48h
summer_typical/summer_cool/single-zone/no-dhw/wood/48h
summer_typical/summer_cool/two-zone/dhw/flow-setpoint-behind-valve/48h
summer_typical/summer_cool/two-zone/dhw/manual-valve-buffer/48h
summer_typical/summer_cool/two-zone/dhw/valve-storage/48h
summer_typical/summer_cool/two-zone/dhw/wood/48h
summer_typical/summer_cool/two-zone/no-dhw/flow-setpoint-behind-valve/48h
summer_typical/summer_cool/two-zone/no-dhw/manual-valve-buffer/48h
summer_typical/summer_cool/two-zone/no-dhw/valve-storage/48h
summer_typical/summer_cool/two-zone/no-dhw/wood/48h
summer_typical/summer_warm/single-zone/dhw/flow-setpoint-behind-valve/48h
summer_typical/summer_warm/single-zone/dhw/manual-valve-buffer/48h
summer_typical/summer_warm/single-zone/dhw/valve-storage/48h
summer_typical/summer_warm/single-zone/dhw/wood/48h
summer_typical/summer_warm/single-zone/no-dhw/flow-setpoint-behind-valve/48h
summer_typical/summer_warm/single-zone/no-dhw/manual-valve-buffer/48h
summer_typical/summer_warm/single-zone/no-dhw/valve-storage/48h
summer_typical/summer_warm/single-zone/no-dhw/wood/48h
summer_typical/summer_warm/two-zone/dhw/flow-setpoint-behind-valve/48h
summer_typical/summer_warm/two-zone/dhw/manual-valve-buffer/48h
summer_typical/summer_warm/two-zone/dhw/valve-storage/48h
summer_typical/summer_warm/two-zone/dhw/wood/48h
summer_typical/summer_warm/two-zone/no-dhw/flow-setpoint-behind-valve/48h
summer_typical/summer_warm/two-zone/no-dhw/manual-valve-buffer/48h
summer_typical/summer_warm/two-zone/no-dhw/valve-storage/48h
summer_typical/summer_warm/two-zone/no-dhw/wood/48h
summer_typical/winter_cold/single-zone/dhw/flow-setpoint-behind-valve/48h
summer_typical/winter_cold/single-zone/dhw/manual-valve-buffer/48h
summer_typical/winter_cold/single-zone/dhw/valve-storage/48h
summer_typical/winter_cold/single-zone/dhw/wood/48h
summer_typical/winter_cold/single-zone/no-dhw/flow-setpoint-behind-valve/48h
summer_typical/winter_cold/single-zone/no-dhw/manual-valve-buffer/48h
summer_typical/winter_cold/single-zone/no-dhw/valve-storage/48h
summer_typical/winter_cold/single-zone/no-dhw/wood/48h
summer_typical/winter_cold/two-zone/dhw/flow-setpoint-behind-valve/48h
summer_typical/winter_cold/two-zone/dhw/manual-valve-buffer/48h
summer_typical/winter_cold/two-zone/dhw/valve-storage/48h
summer_typical/winter_cold/two-zone/dhw/wood/48h
summer_typical/winter_cold/two-zone/no-dhw/flow-setpoint-behind-valve/48h
summer_typical/winter_cold/two-zone/no-dhw/manual-valve-buffer/48h
summer_typical/winter_cold/two-zone/no-dhw/valve-storage/48h
summer_typical/winter_cold/two-zone/no-dhw/wood/48h
summer_typical/winter_mild/single-zone/dhw/flow-setpoint-behind-valve/48h
```


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `finish-r13-d0-s3`