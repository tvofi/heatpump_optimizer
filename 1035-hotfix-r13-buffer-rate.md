Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# hotfix-r13-buffer-rate
Model: opus because a wrong repair drops what real houses have learned.
Decision: whether the repair of the buffer rate issue is ready for its fix review and a hotfix release.

You are the fixer (`dev/governance/roles/fixer.md`). Fault: #5070; read it whole. Base: origin/main. Group R13-HOTFIX-LIVE-1.

1. Failing tests first, through the load path: (a) a store without the volume anchor, rate 6.0, 0 samples; (b) a store saved by v12 with the anchor present, the rate at its upper bound, 0 samples. Both must end at the tank's default.
2. Repair where the question is owned: one rule for all learned ratios, "a value nothing was learned for gives way", not a second rule for this one. If `_anchor_moved` can own it for an anchored store too, check that the COP scale and the solar aperture keep their behaviour or are right to change; no threshold, no special case for a value at a bound.
3. What does a store without `buffer_cooling_samples` at all mean? Read which releases wrote it, and never drop a rate that was learned.
4. Null controls: learned rates (1, 10 and many samples) survive, with and without the anchor; a changed tank volume still starts again; a house without a buffer plans as before. Matrix: throttling valve or none, one and two stores, combi.
5. Mutation proof, `tests/structure.py`, the scoped gate. Then `python3 tests/mutation_table.py --scope changed --base $(git merge-base origin/main HEAD) --pin-killed`, commit the pins, and the same with `--max 0` must accept. Golden drift claimed by the rules if it moves. No budget raise.

Another job repairs #5067 in the same file (`_async_learn_emitters`): keep your diff away from that function.
Only the figures in the issue may be used or published; never describe the installation further.

On `refs/heads/probe/pre-t-hotfix-r13-buffer-rate`: `RESULT.md` (first line INCOMPLETE until done, then `Fix done: <40-hex>`), `BODY.md` passing `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh BODY.md`, `TITLE.txt`. The commit on `refs/heads/handoff-wip/r13-hotfix-buffer-rate`. Save and push after each step. No pull request, no comment, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `hotfix-r13-buffer-rate`