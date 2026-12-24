Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Whenever the script writes `VERDICT: FAIL`, the line above it names the reason (the command, its rc and the failing line); a FAIL with no named reason is a broken script.
In a whole test also run `python3 -I tools/audit/fold_ledger.py check` on the merged tree as it is (without the wave-script job's restore of tests/entities.py from the base), besides that job's own steps.
A WHOLE test also runs every run step of governance.yml's wave-script job (seconds each) and the diff-scoped instrument-self-tests steps, unless a named -it part of the same head does. The line UNRECORDED-BARRIER for N-instrument-locator from fold_ledger.py is inherited from main d46b45d3: name it as inherited, not this PR's failure.
VERDICT RULE (binding, overrides any other wording in this brief): RESULT.md starts with `VERDICT: INCOMPLETE`. `VERDICT: PASS` is written only by the last step of the script, after every planned command has run and each has rc 0. A stage published before that (a ref with -r1 and the like, or any record that does not hold every command this brief names) ends in `VERDICT: PART-PASS <name of the stage>`, never in a bare PASS, and no record holds two VERDICT lines. The EXIT/TERM trap publishes what ran and NEVER writes PASS. A list of the planned commands stands at the top, each with its rc or NOT RUN.
HOW TO RUN (binding, overrides any 'wait with sleep' wording below): the session refuses repeated check-type calls, so never poll. Write ONE script that does everything: checkout, merge as this brief says, every command with its rc, then writes RESULT.md (head=, target=, main=<sha>, tree=, each command and rc, FAIL lines, VERDICT line), commits and pushes it to your result ref. Publish at the end also after a failure or a time limit, through a `trap` on EXIT/TERM, naming which scripts finished and which did not run (never FAIL for one that did not run). Start the script once in the background (run_in_background), then END YOUR TURN; the completion notice wakes you. No sleep/tail loop. Never set FRUGAL_ALLOW_INLINE.
A result with any NOT RUN step is never PASS: end with VERDICT: NOT RUN and the list. Run every command your brief names, by its command; do not choose a subset.
ENVIRONMENT (binding): a test script run outside tests/run.sh needs `PYTHONPATH=tests/hastub`, as CI sets it, and nothing more; tests/run.sh needs none. Without it homeassistant is missing; with custom_components in it features.py fails the check `_bootstrap drops the package directory`, a red of the box alone. For a red suite publish every line that starts with FAIL with the 3 lines after it, never only the count. homeassistant is never installed. Set it in your script for every command; a step that failed with ModuleNotFoundError homeassistant is re-run, never reported as not run or red.

# ciproxy-pinfast-b-ae0c5f19-s1: batch B's pins, shard 1 of 6 (critical path)

tvofi/heatpump_optimizer. Read-only: no pull request, no branch push except your result ref. The script exists and is binding; write none of your own and do not change it. It does the checkout, repairs the box, checks itself, measures, publishes its record after every site and from a trap, and writes the one VERDICT line.
1. `mkdir -p $HOME/pf && git fetch -q origin refs/heads/dispatch/q12-claim && for f in pinfast.py selftest.py known12.json live3.json c-money.json c-nzone.json c-sysid.json c-other.json; do git show FETCH_HEAD:$f > $HOME/pf/$f; done`. Put nothing else in that folder.
2. Start it once, in the background, from the repository, with PYTHONPATH unset (it sets what each driver needs): `python3 $HOME/pf/pinfast.py run --ref ciproxy/pinfast-b-ae0c5f19-s1 --head ae0c5f19093cd65c19e4887262a3099140c87f99 --from refs/heads/handoff/r12-batch-b --shard 1/6 --minus a0fcecb386756d1ebf08e13d0d79550722095b0c --minutes 90 --topic ciproxy-pinfast-b-ae0c5f19-s1-r2 --prove > $HOME/pinfast.log 2>&1; touch $HOME/done-pinfast`
   `--topic` is your seat topic, the one your comms refs carry; the script obeys a STOP by itself.
3. Wait as CLAIM.md says (wait_for.sh on $HOME/done-pinfast). Your heartbeat stays as the comms text says; the script publishes a sign of life at least every 4 minutes. If the box restarts, start the same command again: it goes on where it ended.
4. The verdict: PASS = every site killed and pinned. FAIL = a site no driver notices. INCOMPLETE = sites left open; the pins written count all the same. Do not edit the record, do not triage anything, do not rerun a site by hand. Post DONE with the ref and end.
Never set FRUGAL_ALLOW_INLINE. homeassistant is never installed.


The result ref already holds pinned sites from an earlier box: leave them; the script reads the ref and drives only what is left. Never end your turn while the script runs.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ciproxy-pinfast-b-ae0c5f19-s1-r2`