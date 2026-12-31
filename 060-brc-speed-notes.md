Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# brc-speed-notes

Model: sonnet because the reviewer gives each repair as a diff or a figure, and each has a check that must go red.
Decision: whether four small repairs go into the frozen head of the big batch (Batch R + Combi).

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Follow dev/governance/roles/fixer.md at main. No pull request. The freeze is near: push each repair when it is done.
Tree: cef71798ff50cffbf611cc6627f8013a3be91afb (refs/heads/handoff-wip/r12-cloud-brc-ckpt2-join). Review: 112289907c on refs/heads/probe/pre-t-review-brc4-speed-early (RESULT.md findings 2, 3, 4, 5; harness/walks.py; out/cure_stale.diff).
Your result refs are exactly refs/heads/handoff-wip/r12-brc-speed-notes (one commit per repair on that tree) and refs/heads/probe/pre-t-brc-speed-notes (RESULT.md, first line INCOMPLETE until done).
1. Finding 3 first, as the failing test: a check that walks one model through changed inputs (wind, outdoor temperature, clock hours, humidity, parameters, weather and defrost table edited in place, gains list edited in place) against a fresh model, from harness/walks.py, small, under about 20 seconds, in the test file that owns this seam. Drop each input from its key in turn: each must turn it red.
2. Finding 2: out/cure_stale.diff, a deep copy in both places. The check of point 1 goes green; 25 houses same bits as before; time of four solves before and after.
3. Finding 5: a bar for each of the three claimed cells without an upper limit, set to the larger measured gap of Haswell and SkylakeX in the review's table (0.42 %; for the two cells whose loss is 0.04 and 0.02 in money use an absolute bar in money, if the file has that form, else their percentage), in the form 67594bfde1 used. A claim stays a claim; it only gets a limit.
4. Finding 4: the bar of dhw|two|winter_moderate|winter_cold from 2.6 % to 0.4 %. This holds only with the hot-water repair in: put this commit last and alone, measure it with a5c8231e2023fde168063b76afc0d7783154adcc merged in, and say in its message that it must follow that commit.
Do not touch: the bar of dhw|one|winter_narrow|shoulder; tank_memory.py, pump_arbiter.py, `_worst_substep_rate`, dhw_planner.py, config_flow.py, tests/typing files. Other seats have them.
tests/structure.py: cef71798ff has no line to spare. If repair 2 adds a line, find it in the same function; no budget file touched.
RESULT.md: per repair the commit, red before, green after; rc and last line of physics_metamorphic, features_model, optimality (the cells you touched) and structure.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `brc-speed-notes`