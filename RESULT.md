INCOMPLETE

# Second reader, R13-CHECKS-SAY-RED, at handoff-wip/r13-checks-say-red-wip 9266947df582

The change touches no code a home runs. Who meets a fault here is the next builder or reviewer: a check reads green and is not.

## Findings, by weight
1. A self-test that lost its verdict is green (proven by running). tools/ci/selftest_step.sh, `tallied`: a program that prints
   `  FAIL b` and `x self-test: 3 checks, 1 failed` and exits 0 gives rc 0, as a step and through `--as`; so does `0/12 passed`.
   tools/ci/refusal_sites.py leaves the `if __name__` line out because "a self-test that printed FAIL and exited 0 is the tally's
   matter (tools/ci/selftest_step.sh)", so nothing holds that line. Should: refused. The wrapper is new. Sent to the builder.
2. Seven self-test steps outside the job the wrapper covers still read only an exit status (proven: each step's text run with
   python3 and node replaced by programs that print nothing, all seven exit 0). nightly.yml slow, two steps, one of them new here
   as the repair of #5336; governance.yml wave-script (agreement.mjs, fold_ledger.py) and record (friction_issues.mjs); tests.yml
   replay (install_replay.py) and ci-ratchet (ci_ratchet.py). None of these programs runs in the wrapped job. Should: the same
   wrapper. main has the other six steps too. Sent to the builder.
3. A tally that is not counted from what ran (proven by running). tools/audit/seat/train.sh counts the lines `die "self-test:` in
   its own file, and the echo line holds those words: with every arm removed it prints `1 checks, 0 failed`, rc 0, green in the
   wrapper. tools/plan/group_costs.py prints a literal 7 (read, not run). Should: count an arm when it has run.
4. A tool with no self-test stands outside the new check (proven by running). A commit that adds tools/ci/new_guard.py, one
   refusal and no self-test, gets rc 0 from `refusal_sites.py check`: "1 touched refusal(s), 0 held by the tool's self-test,
   0 not, 1 in a tool with no control". 233 refusals in 53 tools stand there today, 7 of them in tools/pr/app_mint.sh, which the
   new approver reads; some are driven from tests/, and the list does not say which. tools/audit/seat/selftest_wiring.py refuses
   such a tool only under tools/audit/seat/ (read). Should: a new one is refused, as a new untested refusal is.
5. #5497 is not built (read): nothing in the diff runs the scoped gate or the ratchets on the merged tree before a recarry is
   pushed, and no file names the issue. #4731 and #4737 are roll-ups of 40 and 11 issues; the change closes members (#4623, #4639)
   and not the roll-ups, so neither may be closed with this group.
6. Open carries with no trace in the diff, by the roster's words (read): matrix settings built by the coordinator's own function; a
   plan lived on a colder day; the zone-group rows and the per-row before and after of the setup matrix; the cycle-lane house; the
   cycle memory floor that passes a doubled leak; the unjudged test leads; the named swap checks for a lost setting, for writes
   against the plan and for a line that is put back; the control for "no version edit" in prepr.sh.

## Followed and found right (read, not run)
- #5441 #5442 #5357 #5423 #5463 #5482: the six programs are gone with their names in closures, shard map and pins.
- #5339 #5340: decide, record and the diff step have pipefail; no nightly record without the gate's decision; one table of what
  each required job runs. A scan of all workflows found no step whose left side of a pipe fails unseen.
- #5352 #5359 #5360 #5361 #5362 #5363 #5386 #5394 #5419 #5424 #5464 #5481 #5509 #5794 #5795 #5085 #5216 #4560 #4623 #4633 #4639.

## Left
#5353 to #5356 by a probe, the nightly lane's input table for its four new programs, the 21 late-review carries, first run after the merge.
