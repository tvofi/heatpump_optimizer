The hot-water charge settle window is now a plain 30 minutes after the charge ends. The falling-tank test that could extend a 15-minute window, `_is_falling`, is deleted (R12-SIMPLIFY-P01; judge `audit/r12-special-cases-judge` b752a0e03207, row a5 py4-17, ordered by the owner's ruling of 25 December on special cases).

Removed rule: "a tank still falling beyond standby at the 15-minute edge keeps the charge open up to 30 minutes" (four thresholds: 0.02 h, 0.15 K, 0.05 K/h, the sample cap) - removed because it booked draw nobody drew and changed no real draw.

Rules and constants added: none. `DHW_CHARGE_SETTLE_HOURS` stays 0.25 and `ChargeSettle.classify` uses the factor 2.0 the code already had. The judge's arm raised the constant to 0.5 instead. That was not taken: `UnflaggedCharge` also reads the constant, for how long an unflagged fall waits for the heat counter, which the row does not cover and the judge's arm did not drive. Two `features_inputs.py` checks of that path fail with 0.5; they pass unchanged here.

## Head

8ce175257bdc10b1edb7c1b06876b5679939e7e1, base 381da76e (main, v11.1.1).

## Mutation proof

`mutant_run.py --probe --diff 381da76e...HEAD --cmd "python3 tests/features_model.py"`, five mutants on the two added lines, all killed, each green on the head and on an inert edit:

- `dhw_learning.py:122` CMP_BOUND, CONST_SWAP, RETURN_DEL
- `dhw_learning.py:638` LINE_REVERT, STMT_DEL

`PROOF custom_components/heatpump_optimizer/dhw_learning.py:638 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

The two ratcheted sites are recorded in the mutation ledger (`mutation_table.py --pin-killed`: 2 pinned, 0 left unpinned).

## Null control

Installs without the hot-water tank sensor or with hot water off never call this learner: `golden.py` in drift mode against 381da76e passed with no claim file edited. Real draws are booked identically at base and head (every cell of section A of the judge's `logs/learners/dhw.py`).

Combination matrix (axes the diff reaches):

| row | covered by | result |
|---|---|---|
| hot water off, or no tank sensor | `golden.py`, learner not run | unchanged |
| flagged charge, 5/10/30 min refresh, external-station combi | `features_model.py` `_cs_late_dip` | a late dip books 5% of the dip or less |
| flagged charge, window edge | `features_model.py` edges, `features.py` `_chg_edge` | settles at 30 min, not at 31 |
| heat counter, unflagged charge | `features_inputs.py` `UnflaggedCharge` checks, unchanged | unchanged |
| charge with no hot-water flag (space heating) | `features.py` `_chg_space` | unchanged |
| away, plant-frozen, sample gap | `features_inputs.py` `_uf_cut`, code untouched | unchanged |
| zones, emitters, valves, heat sources, cooling | none read by `ChargeSettle` | unchanged |

No closed-loop plant run was made: the compared quantity is the learner's booking, which is what the plan reads, and it only falls in no-draw cells.

Behaviour that does differ: a flat or rising interval 15 to 30 minutes after a charge now holds the charge open one window longer, so its deferred usage is released later.

Tests that pinned the removed rule and changed with it: `features_model.py` (the grace-cap, edge and `_is_falling` checks replaced by one window-edge check), `features.py` (`_chg_draw`, `_chg_edge`, `_chg_space_draw`, `_chg_partial`, `_chg_partial_sat`, `_chg_late` traces lengthened or moved to the 30 min edge), `entities.py` (the `_is_falling` disposition entry), six stale `mutation_ledger` records deleted and two added.

## Figures

- The proof harness of the judge row is the special-cases audit part a5 settle harness, kept on its audit ref and run from a scratch copy that calls the settle method without the falling flag: base books 0.40 K of draw nobody drew, head 0.00 K, over 32 cells; the real-draw columns at head equal those the base ships.
- The judge ref's hot-water learner log script, base against head, run from a scratch copy: the only differing cells are no-draw mixing dips, each lower at head (for example 0.57/0.95 K to 0.12/0.47 K).
- `git diff 381da76e HEAD --numstat -- custom_components`: 6 added, 23 removed; one function and its two branches gone, and the two-way settle condition is one comparison.
- `python3 tools/audit/archscore/score.py --diff 381da76e HEAD`: `Architecture score: dS +0.0000 NULL`.
- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=381da76e ./tests/run.sh`: MODE: SCOPED, 35 test scripts passed, 10 scoped out; `structure.py`, `typing_ruler.py` (pinned mypy census), comment and class ratchets among those passed.

## Red checks

none

## Forward-carry

none

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
