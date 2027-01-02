Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# all-houses-v12

Model: opus because every red has to be told apart: a fault of the program, or of the test.
Decision: does any of the test houses keep v12.0.0 from its tag?

tvofi/heatpump_optimizer, full history. Head e8abc421c1b92c34d0c03020c4e1b03354bd2833 (pull request 5033).
Known: nightly job 163684654881 on main dfbf802919 (`tests/setup_outcomes.py --nightly`) was cancelled at house 78 of 163, and every house printed `refused`. Hidden among them houses 30 and 72 got no plan at all: ValueError "truth value of an array ... ambiguous" at valve_store.py:212 tank_charge_rate, called from simulate_trajectory_batch (a combined tank with an internal coil behind a mixing valve). At e8abc421c1 house 72 plans normally (status optimal, three cycles).
1. Run every breadth house (0 to 162), every curated house, the 55 combi houses, the two combi checks and the cooling cases at e8abc421c1. Split them over your cores with `_run_job_worker`, one thread each, results written as they come. Two or three helper seats are fine if one box is too slow.
2. Per house, apart from `refused`: a failed or missing plan, an exception or a logged traceback, not finite, over_max, over_cap, form errors, a hung or very slow cycle. Every one of these is looked into until its line is found, and it is said whether main dfbf802919 and v11.3.5 do the same.
3. `refused`: which keys are named unread, differing (tp_diff valve_curve_shift_k) or unstored in how many houses, and for each key: is it really not used by the program in that house, or does the test look in the wrong place? A setting that a user can set and that does nothing is a fault of the program.
4. The warning "divide by zero" at dhw_charges.py (share = room / self._rise(...)): can it change a plan? Show it on the house that prints it.
5. Repair of the program where a fault keeps the tag: smallest change with a test that is red before, on refs/heads/handoff-wip/r12-all-houses, built on e8abc421c1; last-hold-speed works in dhw_charges.py's hold_to_the_hour and brc-hygiene-hold in hold_steps, leave those two functions alone. Repair of the test itself (it finishes in its time, and red means red): write it down with the exact change, it is built in round 13.
RESULT.md on refs/heads/probe/pre-t-all-houses-v12, first line INCOMPLETE until done; push a first table after 30 minutes. First sentence of the finished report: how many houses have a fault that keeps the tag. No pull request, no comment.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `all-houses-v12`