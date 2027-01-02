Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-ci-time

Model: opus because it decides what may safely not run, on every change this repository merges.
Decision: the design of group R13-OWNER-CI-TIME for the Round 13 plan; nothing is built or merged from this job.

The owner's order of 31 December, verbatim: "One group I want in round 13, a CI optimization group. It should aim for safely reducing the median CI time by 30-50%, by for example scopeing both which scripts run and which parts of scripts run, sharding, ideally dynamic sharding, eliminating waiting time, among other improvements. Both github, cloud and standin ci in scope"

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`), origin/main at dfbf802919 or newer. You are the designer (dev/governance/roles/designer.md). Checkpoint every 30 minutes.

**First measure, then design.** State the baseline so that the goal can be checked by a command at the end of the round:
1. GitHub: the time from a head's push to the end of its `gate`, median and 80th percentile, over the pull-request heads of the last 21 days, split by scope (full, scoped, light), first runs apart from reruns, cancelled heads apart; the same for pushes to main (about 115 minutes in the median at a first look). Split each into waiting for a runner, set-up, work, and waiting for another job. tools/audit/seat/ci_critpath.py and dev/audit/harnesses/ hold earlier work: use it, and read dev/audit/rca/r10-ci-critpath-3.md and R9-CI-2.md for what was tried and why it stopped.
2. Cloud and stand-in CI: the same from the result refs (probe/ci-*, ciproxy/*, probe/pre-t-*suite*, *stress*, *pins*): time from order to machine, set-up, work, idle processors, whole runs lost or repeated.
3. Which jobs and scripts decide the end time, how often each script found something no other did, and how much of each run repeated work already proven at the same inputs.

**Then the design**, each move with its measured saving, its risk and its proof:
- which scripts run: tighter measured closures, results carried when every input is byte-equal;
- which parts of a script run: the long scripts (features.py, guard_pins.py, entities.py, stress.py, mutation_table.py, closures recording, coverage) cut into blocks with their own measured inputs;
- sharding by measured time, and dynamic: workers take the next block from one list, so no machine idles while another is behind; the same list and the same block runner on GitHub, in the cloud and on a stand-in machine;
- waiting: jobs that wait without needing a result, repeated set-up, bot commits that start a new run, serial leases, what runs twice for one head;
- anything better that the numbers show. Simple and general beats many special cases; deleting a mechanism is a good move.

**Limits.** No test or check is dropped and no threshold loosened to gain time; a part is skipped only by a measured, fail-closed reason (anything unknown runs), and the full set still runs on main and before a release. Every scoping move owes a planted-fault trial: faults planted across the tree, all found by the scoped run that the full run finds, with a null control. No more runners, no paid plan, no second account: refused by the owner. The required check stays named `gate`. A stand-in result needs a valid proof: the new gate (probe/pre-t-build-r13-gate-1a, being built) owns that; fit to it, do not redesign it. The pages of dev/governance name what a policy change needs; list each text that would have to change.

**Deliver** on refs/heads/probe/pre-t-design-r13-ci-time: RESULT.md (first line INCOMPLETE until done) with the baseline and its command, the design, the parts as separate pull requests in order (size, files, saving, what each waits for, what may start on the first day), what is reached with the first two parts alone, an honest estimate against 30 and 50 %, and what you advise against. Harnesses beside it. Facts about code and tools only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-ci-time`