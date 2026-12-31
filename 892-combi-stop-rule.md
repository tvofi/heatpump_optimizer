Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# combi-stop-rule

Model: opus because it is decided which limit holds the written supply temperature in real houses with one shared tank.
Decision: whether the join of the late repairs with the big batch keeps the batch's rule, gets another one, or the migration carries the old limit over.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Follow dev/governance/roles/fixer.md at main. No pull request. This joins the last merge before v12.0.0; push a first answer within the hour, then the rest.
Tree: 8cf2c9488edd7a284e672a4261573b1179b5685a (parents d3371c25c8, the batch, and 3321d46ddb, the late repairs). Report and scripts: refs/heads/probe/pre-t-brc-on-m2-early at 0633f765afa96e2ff2b20d337a1199fbb1f5235f, RESULT.md section "Decision for the owner", repro/r33_batch.py.
Your result refs are exactly refs/heads/handoff-wip/r12-combi-stop-rule (code, only if a change is needed, one commit on 8cf2c9488e) and refs/heads/probe/pre-t-combi-stop-rule (RESULT.md, first line INCOMPLETE until done).
The open point: a house that set only its hot-water set-point (45) and left the store maximum at its default (70) is written 46, 48, 50, 53 and 55 at supplies of 45 to 54.5, as in v11.3.5; the late repairs held it at 45.
1. Is that a fault or the plan at work? Find out what moves the written value up: the plan storing cheap heat up to the store's maximum, or the feedback following the measured supply without the plan asking for it. Run it with a plan that asks for storage, and with one that does not, cold weather and mild, one zone and two, layered, uniform and tank in tank, and a house with separate tanks as null control.
2. Where the plan does not ask for the heat, writing above what the emitters and the hot water need is the fault. Then the bound belongs where the feedback is formed, from quantities the plan already uses, one rule for every store; no question for a kind of tank, no new threshold. Where the plan asks for it, the owner's store maximum is the right limit; say so.
3. The migration: may store_as_two_tanks carry the old hot-water limit over as store maximum? What would a house lose in stored cheap heat (kWh and money over a cold and a mild week)? Do it only if the figures say so.
4. Cost and comfort before and after over the houses of 1, and against v11.3.5 (a5b4956115); no house worse than v11.3.5 by more than the solver's own spread.
5. A pin that runs the loop, shown red without the change.
Exact rc and last line of features_actuation, features_dhw, guard_pins, features_model, structure (known reds on 8cf2c9488e are in the report). State the rule in two sentences for the release notes.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `combi-stop-rule`