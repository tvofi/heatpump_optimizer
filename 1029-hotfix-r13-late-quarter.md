Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# hotfix-r13-late-quarter
Model: opus because it changes when the solver may book heat.
Decision: whether the repair is ready for its fix review and then for a hotfix release.

You are the fixer (`dev/governance/roles/fixer.md`). Base: origin/main. This is a hotfix for a fault reported from a live installation; its issue is #5065, read it first. Be quick, but keep every proof.

The fault: a plan starts at the beginning of the running quarter (`custom_components/heatpump_optimizer/solve_pipeline.py`, about line 155) and does not count how long the solve takes. Hot water is booked in that first quarter; published after the quarter has ended, the charge is never run, and the next plan does the same. On a machine that solves in 7 to 21 minutes a cold tank stays cold all evening. It also believes at the next solve that the tank was heated ("56 C" in the plan, 44 measured): establish whether that comes from the plan's start state or only from its first step.

1. First a failing test through the coordinator: a solve of 8 minutes across a quarter boundary, a cold tank inside its demand window; after publication the pump must get a hot-water duty, now or in the next quarter. Null control: a solve of 20 seconds.
2. Find the soundest simple repair and say why: the plan's first usable step counted from the expected publication (the last solves' measured time), a ban on placement in a quarter that will be over (`placement_ban` in `dhw_planner.py` exists), or the arbiter running what a late plan still owes. It must be general: space heating's first quarter has the same question; measure what is lost there too, and repair both by one mechanism if that is the sounder design.
3. Solve times vary: show what happens when the estimate is too short, too long, missing (first solve after a start) and when a solve is shortened or fails. An installation that solves in seconds must get a byte-identical plan.
4. Repeat over several cycles in a closed loop: tank cold at 17:00, window 17 to 21, solve times 0.3, 4, 8, 14 and 21 minutes, 15-minute interval: tank temperature at the window's end, on main and with the repair.
5. `tests/structure.py`, the golden checks and the scoped gate green; mutation proof for the new lines (pin the killed sites); no budget raise. Golden drift is claimed only where the values must move, with the reason.

Result on `refs/heads/probe/pre-t-hotfix-r13-late-quarter`: `RESULT.md` (first line INCOMPLETE until done, then `Fix done: <40-hex>`), `BODY.md` passing `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh BODY.md` (one line `Closes #5065`), `TITLE.txt`. The commit on `refs/heads/handoff-wip/r13-hotfix-late-quarter`. Save and push after each step. Another job repairs `pump_arbiter.py`: do not touch it. No pull request, no comment, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `hotfix-late-quarter`