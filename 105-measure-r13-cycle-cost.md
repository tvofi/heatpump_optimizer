Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# measure-r13-cycle-cost

Model: sonnet because it runs a known measurement and must separate noise from effect.
Decision: is the red of `tests / replay` on #5048 the pull request's or main's own, and does #5045 cure it. Urgent; finders wait on it. Aim at 35 minutes, first result after 15.

tvofi/heatpump_optimizer. Job log: actions job 164096103983 (install-away.json loop_cpu_ratio 0.2286 over 0.2269; synthetic-dhw-only.json cpu_ratio 2.726 over 2.708, reference 31 ms). Earlier on the same machine class: e8abc421 (the large batch now in v12.0.0) 3.00 and 3.03; before that batch 2.33 to 2.39.
Four trees: main 3080188d92 (M); M joined with #5048 52fc2a7f85 (H); M joined with #5045 0ba91f5919 (S); M joined with both (HS). Run the replay's cycle-cost measurement (the command is in .github/workflows/tests.yml, job replay) on synthetic-dhw-only.json, eleven rounds in turn M, H, S, HS, nothing else running, threads pinned as in CI. Then install-away.json, three rounds in turn, shortened if the tool allows it; say how.
Report median and range of cpu_ratio, loop_cpu_ratio and peak_kib per tree, the difference H minus M and S minus M with a paired interval, and the null control: M against a second copy of M. One sentence each: does #5048 add cost; would main itself pass the budget on that class; how much does #5045 take away.
Nothing is changed or raised. RESULT.md on refs/heads/probe/pre-t-measure-r13-cycle-cost, first line INCOMPLETE until done, then `Cycle cost: <one sentence>`. No pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `measure-r13-cycle-cost`