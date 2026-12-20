Nightly run 50561151761, job `mutation-ledger-push`, exited 1 on register rows in `tests/mutation_survivors.json` with no `owner` older than `ROUTING_AGE_DAYS`. #4130 (the routing mechanism) is merged and in this base, so this PR does not change the mechanism. It routes the rows. Every row with no owner, 266 in all, gets the D3 debt seat that `suggest_owner` proposes when given no live groups. That is the owner grammar and the method used by 1d4875c50a, 169727c00e and d6c041693a. All 266 are routed, not only the 90 that were past age. The other 176 would turn the same lane red as they age.

No kill or pin: 266 sites cannot be killed soundly in one hotfix (brief item 4). Each is now owed by its seat, at the following counts. `debt:D3-s3` gets 191, `debt:D3-s1` gets 62 and `debt:D3-s2` gets 13, as counted by `python3 tests/mutation_table.py --routing --today 2026-12-20` at the base. When given the live roster, `suggest_owner` proposed `R11-OWNER-TWO-TANK-COUPLING-COP` for 20 of these rows. That proposal was not taken. `routing_problems` re-reddens a group owner once the group stops being live, and that group's brief names none of these sites. A debt seat stays valid as long as `dev/audit/config/scopes.json` covers the module.

## Head

c74d6fb517028d7cc80be3c33acdb2382ac3e26b, measured on 2026-12-20 at 22:06 UTC with origin/main at 93a8170c3dcef67257f9d7cf7b89527f67badcf8.

## Mutation proof

This was a hand mutation, because the diff is data and no line is a `LINE_REVERT` site. I removed the `owner` from one routed row, `custom_components/heatpump_optimizer/__init__.py:_take_fresh_handover GUARD_OFF 4adf9e60`. Then I ran `python3 tests/mutation_table.py --routing --today 2026-12-20 --live-groups <live.json>`, which exited 1:
`MUTATION ROUTING @2026-12-20: 432 open, 431 routed, 1 unrouted (1 past 3 d), ...` and `- custom_components/heatpump_optimizer/__init__.py:_take_fresh_handover GUARD_OFF 4adf9e60: unrouted since 2026-12-12, past 3 days`.

## Null control

The base is 93a8170c. The same command (the `routing_problems` read the lane grades) exits 1 there: `MUTATION ROUTING @2026-12-20: 432 open, 166 routed, 266 unrouted (90 past 3 d), 69 gap, 0 gap unowned, 0 gap past due`. Its 90 `unrouted since … past 3 days` lines match the 90 in job 156076921662's log. That count comes from `gh api repos/tvofi/heatpump_optimizer/actions/jobs/156076921662/logs | grep -c 'unrouted since'`. At the head the command exits 0: `432 open, 432 routed, 0 unrouted (0 past 3 d), 69 gap, 0 gap unowned, 0 gap past due`.

## Figures

- unrouted rows at the base and at the head: 266 → 0, past age 90 → 0. Command: `python3 tests/mutation_table.py --routing --today 2026-12-20 --live-groups <live.json>`. `<live.json>` is `mutation_table.live_groups()` at `handoff/audit-r11-roster`, which has 3 groups.
- diff: 266 lines are added and every one is an `"owner": "debt:D3-s<k>"` line. Command: `git diff 93a8170c...HEAD -- tests/mutation_survivors.json | grep '^[-+] ' | grep -cv '"owner": "debt:D3-s[123]",\?$'` prints 0.
- gate: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=93a8170c ./tests/run.sh` reports `MODE: SCOPED -- 1 script(s) run` (`tests/entities.py`) plus the run_always scripts, with 5 passed and exit 0. `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`.

## Red checks

`tests / nightly-status`: this lane, red on main through `mutation-ledger-push`. It is not in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints (`tests / mutation`, `tests / typing`, `validate / validate-hacs`), so no root-cause answer is owed. The cheaper detector already exists: `mutation_table.py --routing`, which runs in seconds. What failed is that the rows were left unrouted for longer than the age limit. Hand routing has now been done five times (9bea76b601, d6c041693a, 169727c00e, 1d4875c50a, and this PR). The process cause is under Friction.

## Forward-carry

none

## Friction

- dev/governance/rules/ci-autofix.md: cost: the ledger bot records unowned survivor rows every night, and only a hand routing pass assigns owners. The register went from 2026-12-09 to 2026-12-20 without one, so 90 rows went past `ROUTING_AGE_DAYS` and reddened `mutation-ledger-push`. This is the fifth hand routing (commits named under Red checks), so a root-cause seat is owed for a recurring error, and the orchestrator dispatches it (root-cause.md runs beside a fix, never inside it). Carry: dismissed: no live roster group, carry file or issue owns the routing cadence, and a fixer seat may not file or cut one for it; recorded here for the orchestrator's dispatch

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
