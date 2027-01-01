Fix review: merge c4e55564b1c1e83287bf94a0c545944baed72bdc

Round 2, delta from a5659b5280. Base: main 4989674191. Docs: none owed (README says "the room at the economy floor", which is now so).
Production measured at 7d5c8ecada and again at ca4f3a9581, which re-cut `_space_floor`; c4e55564b1 adds two ledger rows and nothing else.
Instruments: F2 is the finder's (h_findings.py, sha1 7fb2fb46ef). matrix.py and zones2.py are round 1's; harness/ holds this round's, all the reviewers' own. They run from the tree with `PYTHONPATH=<round 1's harness folder with the finder's rig.py>:tests/hastub`.

## The three points of round 1

1. Settled. A zone with its own target is judged at the plan's floor. zones2.py, zones from `build_groups`: first zone 17/17 and 18/17 read 16.5 and hold at 17.25 and 16.25, as main does; 23/23 reads 22.5 and lets heat in at 18.25, which main holds.
2. Settled. An unheated first zone keeps its own floor: target 12 reads 11.5, held down to 15.25 as on main. The stored shape (floor 12, then 21): 0 cells differ from main, in round 1 it was let through up to 19.75.
3. Settled. At c4e55564b1 `mutation_table.py --scope changed` gets past the ledger: 0 unpinned of 13602 sites, the ledger agrees with the inventory. At ca4f3a9581 it was still refused for two sites; those are the two rows added. I did not run the whole table; CI does.

## Attacks

- Every reader of `delivered_floors_c`: the power guard, the space pump's rail, a comfort pin and the block. rails3.py, 18 houses x 11 states (home, night, frost, no outdoor reading, away 16 and 18, recovery, holiday day and night, night drop) x 56 temperatures per zone, 101640 readings: 5492 differ from main, 0 unexplained.
- Of those, guard 1192, pump 752, pin 1192: every one lies between the zone's old and new floor (pump: 0.3 K above), and only in houses whose form zone has its own target. No zones, two floors, form zones without a target and groups stored with their own figures: 0 differ in these three.
- Plan's floor: for these form zones the floor read equals the solve's in every state but two, where the reader differs on main too: a holiday (the solve applies it step by step) and away without an outdoor reading (lowers nothing).
- Heat let through before and held now, block: none, here and in round 1's matrix (15392 cells, 824 differ, 0 held again). The line is never under 15 degrees, which was main's.
- The other three do hold where main did not: form zones with a target under the house's, between their own floor and the house's (guard 604, pin 604, pump 416). That is the plan's floor and the purpose of the change.
- First hour after updating, blocks pressed and stored by v12.0.0, seven houses booted at v12.0.0, main and 7d5c8ecada: v12.0.0 and main alike; head differs only for floor 19 at 17.0 (one setting, two-floor setting) and a first zone at 23 with 20.5: heat on in the first cycle, stored end kept, no error. Zones 17/17 and a cold store first: as main.
- No block pressed, four houses, 6 hours: every write and action as main. Only the switch's `block_release` text appears (round 1's note).
- Finder's F2: main 2.25 K, 7d5c8ecada -0.25 K; perturbed 0.3 and between -0.5 and -0.25. Round 1's figure.
- The re-cut at ca4f3a9581: all 28024 cells of both matrices read the same as at 7d5c8ecada. The floor is now read with no room reading too; those cells are in the matrix, no error.
- My mutants: 19 at 7d5c8ecada, the 10 of boost.py again at ca4f3a9581. All killed, null green. They ran on a cut of features_actuation.py plus block_duty, guard_pins and manual_plan; the one the cut let live (listed rooms dropped from the rails) fails the whole features_actuation.py.
- No other place reads a form zone's stored figures without the house's margins: each caller of `own_figures` and `zone_configs` checked.

## Scripts and numbers

- Green at ca4f3a9581: features_actuation (767), block_duty, guard_pins, manual_plan, structure; env_drift --all too (57 scenarios, no unclaimed drift).
- Open when this was written: my runs of entities.py and features.py had not ended, and the builder's gate at ca4f3a9581 (35 scripts) was still on features.py and arch_score.py. The lead adds its result; a red there reopens this verdict.
- Architecture score dS 0 against main, re-derived. `seam_cut_total` 306 to 305: one cross-seam read less, not a raise.
- `tests/closures.json` did not move and need not: every closure with boost.py has zone_solver.py; features_actuation's has zone_answers.py.
- VERSION, manifest, notes, golden and claim files untouched; merges clean with main.
- Note: away with no outdoor reading, the block lets go at the home floor less 1.2 K though the plan is set back; more heat, never less. Carry: dismissed: the reader's stated rule.
