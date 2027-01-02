Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-ha-deps-pr3

Model: opus because the change types the whole integration against Home Assistant's own code and must not change behaviour.
Decision: the third Home Assistant change merges, the last code condition before round 13's finders start.

tvofi/heatpump_optimizer, full history with tags; dev/governance/roles/fix-review.md at main. Head ad52e4eac46d552367e43d6f1be98c066fa14075 (refs/heads/handoff-wip/r13-ha-deps-pr3); report, BODY.md, mutants.txt, astdiff.txt on refs/heads/probe/pre-t-build-r13-ha-deps-pr3. It is stacked on the second change, 8c190ab5aec59ad13674b3d3d83733f7ac3bcf86, reviewed `merge` (refs/heads/probe/pre-t-review-r13-ha-deps-2-delta): review only `git diff 8c190ab5ae...ad52e4eac4`. Read the builder's ref again before you end: its run of tests/entities.py at this head was not in when this was written, so run it yourself.
Start with an early result on your ref within 20 minutes if you already see a block.
1. Behaviour: your own check that no plan, entity, service or flow changes, at the floor 2025.6.0 and at 2026.12.4: `schema_lib.py`, the store's exception import, `services`' slot condition and the two `setpoint is not None` guards (a set-point of 0), the cast in `_fetch_weather_forecast`. Not the builder's harness.
2. The typing: `typing_ruler.py --mypy` from the new lock in a fresh environment; no error hidden by a cast, an `Any` or an exclusion the builder does not name.
3. tests/typing_budgets.json: the two edits of the frozen `ruler` block follow from the stubs' removal and hide no count. Say so in words the owner's approval can cite, or block.
4. N1 and N3 of the delta review (refs/heads/probe/pre-t-review-r13-ha-deps-2-delta) are met. N2, the trial-run text, belongs in this pull request's body: write the lines.
5. Conflicts and stale counts against origin/main and against the open pull requests 5037, 5040, 5041, 5043, 5044.
6. The builder's found defect: `_forecast_in_model_units` in coordinator.py at `row = dict(entry)`. Reproduce it on main with your own test, with its null control, and say what a user sees: does the plan fall back, for how long, and which weather integrations can send such a row. Not a block.
RESULT.md on refs/heads/probe/pre-t-review-r13-ha-deps-pr3, first line `Fix review: merge <head in 40>` or `Fix review: blocked <head in 40> <reason>`. No attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-ha-deps-pr3`