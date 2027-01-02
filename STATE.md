# State at 510d4965bf (refs/heads/handoff-wip/r13-honest-saving-wip)

Base origin/main 33fe6194ce, design 891bd3afc2, card helpers 4fca91e5d5 merged in. The coordinator edit is the last commit, alone with its test. BODY.md here still holds two marks to fill: `@HEAD@` and `@PINS@`.

## Done
- Failing tests first, the fee, the peaks, the month length, the parts, the card with "More electricity" in six languages, the docs, the Savings picture, two fixtures with their claims, the harness `dev/audit/harnesses/r13_honest_saving.py`, one structure row lowered.
- **H1 of the live review is repaired** (b4597e8f5f): warmer rooms cost no more than the room heat bought. Its summer month reads 0.00 and 68.45, where it read -50.19 and 118.64.
- Of H2 only this group's own sentence in docs/dashboard-card.md is corrected: the heat line is what the plans expected, not what was measured. The total is as on main.

## Measured at 13a949ad93 (since then only mutation pins and a shorter text in docs/dashboard-card.md)
- The finders' scripts at both ends (run before H1, which touches none of them): 0.15, 6.0 kW and 800 SEK on main; 0 here.
- 50 golden houses, 150 rows: largest gap 0.00, no part in the null arm, no other key moved.
- `env_drift.py --all origin/main`: no unclaimed drift, no stale fixture.
- 18 hand mutants, each caught. 20 of 22 new checks fail on main's code; the other two are nulls.
- Gate: 35 scripts run, all green: every script the scope names but features_plan and arch_score.
- Before H1, on c1bae4d094 or earlier: the whole browser lane, features_plan. H1 changes neither the card nor tariff.py.

## Left
1. Pins: 11 sites pinned. Open: `price_tiles.py` CONST, `sensor.py` CLAMP_DROP, three at `tariff.py` close_ended. Hand mutants show the month constant and the close_ended comparison are caught.
   `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --pin-killed --jobs 2 --per-file 9 --max 20 --timeout 4000 --scripts tests/features_model.py,tests/features_plan.py`, then `--max 0`. features_plan takes about 20 minutes a mutant.
2. The gate's last two scripts, features_plan and arch_score (over 50 minutes on a busy box: it hit my own limit once and has no verdict), and doc_claims once more for the shortened text. `stress.py` is left to CI.
3. `tools/pr/prepr.sh` scoped: my one run was cut off by my own time limit after its check scopes step, which refused D6 s8 at 4509 of 4500 units. The text is cut and that step now passes at 4499; the steps after it have not run. One more sentence in README.md, docs/dashboard-card.md or another file of that scope goes over again. Then the two marks in BODY.md, the push to refs/heads/handoff-wip/r13-honest-saving, and `Fix done:`.

## For the lead
- "Cheaper hours" has no second word below zero, as "Less electricity" now has. The design does not ask for one; not built.
- The licence box in BODY.md is for whoever opens the pull request.
- Carried by the design: the electric heater's own line, to R13-BACKUP-HEATER.

## Ruled out
- Recording the two fixtures whole here: old values move on this machine. They were patched in 14 paths each, each value 30.4 times the recorded cost_per_day.
- A bound on warmer rooms by the energy bought beyond the thermostat's: it reads 0 in all ten golden houses with warmer rooms.
