Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# brc-hotwater-pin

Model: opus because it must be decided whether a red check shows a fault of the hot-water step or an expectation that the step outgrew.
Decision: whether guard_pins 5b123e9e is repaired in the code or in the check before the freeze of the big batch.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Follow dev/governance/roles/fixer.md at main. No pull request; the freeze is near, keep it short.
Tree: 2021c46d9f (refs/heads/handoff-wip/r12-brc-structure-pay) with the production part of a5c8231e2023fde168063b76afc0d7783154adcc (refs/heads/handoff-wip/r12-cloud-brc-hotwater-f1). In tests/features_dhw.py and tests/features_plan.py that merge conflicts; leave these two files at 2021c46d9f.
Your result refs are exactly refs/heads/handoff-wip/r12-brc-hotwater-pin (one commit, only what this repair needs, on 2021c46d9f; say if it needs a5c8231e20 beneath it) and refs/heads/probe/pre-t-brc-hotwater-pin (RESULT.md, first line INCOMPLETE until done).
The red: tests/guard_pins.py, pin 5b123e9e "step at p_dhw_max - 1e-6 is full", red on a5c8231e20 alone. Probable cause, read by another seat and not run: the step that takes back a charge which did not help also takes back the top-up of 2e-6 kW that the pin expects.
1. Reproduce it, prove the cause by removing it.
2. What did the pin guard, which mutant does it kill, and does the owner lose anything? Then one of two: the code keeps full steps full (if a real step can be left short), or the pin gets a case whose top-up is worth something, so that the same mutant still dies. Show the mutant alive without and dead with the new pin.
3. The eight cells of the hot-water patch and twelve plans of tests/stress.py's list bit for bit as before, if you touch code.
4. Other pins in guard_pins.py that are red on the joined tree: name them, repair none.
tests/structure.py must pass; three lines are free. Exact rc and last line of guard_pins, features_model, structure.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `brc-hotwater-pin`