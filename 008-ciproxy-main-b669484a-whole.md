Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

THE SCRIPT EXISTS (binding; overrides "write ONE script", the order of the commands and the shape of the record in this brief): `git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:whole.py > $HOME/whole.py`. It does the checkout and the merge, checks and repairs the box (every pinned module, the coverage job's tracer, node, strace), runs the plan in a fixed order with the short required steps first, publishes RESULT.md and the logs to your result ref as it goes and from a trap, and writes the one VERDICT line. Do not write a script of your own and do not change this one.
1. Write $HOME/plan.txt, outside the checkout: every command this brief names, one a line, none left out; `<name> :: <command>` names a line. `@wave` stands for all steps of governance.yml's wave-script job with the fold_ledger check, `@coverage` for the coverage job's measuring step, `@selftests` for the instrument self-tests the diff selects (do not list them yourself). Name the closures lines `derive_closures :: ...` and `closure-check :: ...`, the second reading the folder the first wrote under $RUNNER_TEMP. For "<main>" write $PINNED. A WHOLE test also holds `@wave` and `@selftests`. A plan that lacks a step every whole test owes ends in PART-PASS and names it; that is no pass.
2. `python3 $HOME/whole.py order $HOME/plan.txt` prints the order: read that nothing is missing.
3. Start it once, in the background, from the repository: `python3 $HOME/whole.py run --ref ciproxy/<your result ref> --head <the full sha> --from <the branch the brief names, or refs/pull/<n>/head> --plan $HOME/plan.txt > $HOME/whole.log 2>&1; touch $HOME/done-whole`. Add --no-merge only when the brief says to test the head without main. Then wait as CLAIM.md says (wait_for.sh on $HOME/done-whole) until DONE. Never set FRUGAL_ALLOW_INLINE.
4. A `BOX: missing <name>` line means this machine lacked a program or a module: that is never a FAIL of the pull request, and the record says INCOMPLETE. Do not edit the record. If a step cannot be said in a plan line, say so in your DONE line.
A test script run outside tests/run.sh needs PYTHONPATH=tests/hastub:custom_components:tests; whole.py sets it. homeassistant is never installed.

# ciproxy-main-b669484a-whole: trial run of whole.py on main at b669484a (blocks nothing)

tvofi/heatpump_optimizer. Read-only: no pull request, no branch push except the one result ref. This run tests the script, not a change: a red step is reported, never repaired.
Head: b669484abf32c74ee2fb01b441fda0407ac87a36, on `main`. Test it as it is: pass --no-merge.
Write exactly these lines to $HOME/plan.txt, none changed, none added:

```
@wave
node tools/policy/policy_lint.mjs
node tools/policy/brief_lint.mjs
python3 tests/closure.py no-copies
python3 tests/env_drift.py --claims-only HEAD^1
python3 tests/structure.py
python3 tests/class_ratchet.py
run.sh :: GATE_SCOPE=auto GATE_SCOPE_BASE=HEAD^1 GOLDEN_REF=HEAD^1 GOLDEN_MODE=drift ./tests/run.sh
derive_closures :: echo tests/manual_plan.py > "$RUNNER_TEMP/one.txt" && GOLDEN_REF=HEAD^1 ./tests/derive_closures.sh --scripts-from "$RUNNER_TEMP/one.txt" --out-dir "$RUNNER_TEMP/closures" --record-only
closure-check :: python3 -u tests/closure.py check --in-dir "$RUNNER_TEMP/closures" --partial
@coverage
mutation :: python3 tests/mutation_table.py --base HEAD^1 --max 0
@selftests
python3 tests/finite_boundary.py
```

Then, from the repository: `python3 $HOME/whole.py run --ref ciproxy/main-b669484a-whole --head b669484abf32c74ee2fb01b441fda0407ac87a36 --from main --no-merge --plan $HOME/plan.txt > $HOME/whole.log 2>&1; touch $HOME/done-whole` in the background, and wait as CLAIM.md says.
When it is done, put into your DONE line: the VERDICT line, how long the run took, `which strace`, and the last three lines of $HOME/whole.log without any path of your box. If whole.py itself stops or does something its text does not say, name it there; do not change the script and do not start it a second time.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ciproxy-main-b669484a-whole`