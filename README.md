# Seat S2: convergence and the objective

Code read: main at `d38f3c78` (PIN). Evidence: `study/archscore/evidence` at `a8b005fd`, published rows only. The held-out rows were not sought.

## Answer

1. **One arm carries evidence: `coord_footprint`.** A function in the coordinator, or handed it, is fixed more often than its size and earlier change explain: rate ratio 1.34 per doubling [1.21, 1.48]. It stands on the floor weight today. Multi-assigned attributes separate too (1.52), but add nothing once the footprint is held.
2. **The heaviest arm carries none.** `duplication_copies` (8.93) reads 0.91 [0.62, 1.29], and 0.86 [0.43, 1.54] for fixes of the copy classes its weight is charged with. This is "not shown", not "shown to be zero".
3. **Today's score has little left to steer with.** Nine of its 17 weighted arms read 0 at the PIN. Of the 63.6 points left, 25.1 sit in the last six duplicate copies.
4. **Proposal: one real change.** Pay the footprint 0.1 point per statement, linearly; make `coordinator_multiassigned_attrs` gate-only; leave every other weight alone.
5. **No arm is shown to prevent defects when it is lowered.** The score can point at where defects are fixed. That lowering an arm makes them fewer is not established for any arm, the footprint included.

The gain over today's table is modest and rests mostly on round 10. If the held-out rows do not repeat it, keep today's table.

## What the objective allows

Decision 0018 is an ordering of terms, never one weighted sum, and the architecture is not one of its terms: the score is an instrument for D7. So an arm earns weight only by moving a term. Its floor on defects is `N' <= (1 - p(1 - q)) N + g`; an arm can act through `q` (defects injected per one removed) and through lead time. What the record allows:

| term | read by | result |
|---|---|---|
| injected | fixes landing within 21 days on functions a merge changed (a stand-in; the record names four causes in all) | rises with footprint exposure, 1.25 per sd [1.12, 1.39], and multi-assigned, 1.20 [1.09, 1.31]; no other arm clears both its interval and its null |
| lead time | hours open of 97 fixing pull requests | no arm separated; footprint 1.00 [0.83, 1.22] |
| conflicts, red runs, review rounds | 266 merges | footprint: conflicts 1.21 [1.04, 1.43]; no arm raises red runs or review rounds |
| escapes, refix | 18 escapes, all in round 10; refix not recorded | not tested |
| regret, operation, generality | no per-round reading exists | not tested |

## How it was tested

Every count is by fixing pull request, not by row, and every interval resamples those. Fixes that touch more than 25 functions are left out of the main reading, since they say little about any one function. That leaves **70 pull requests, 45 of them in round 10**, four in round 11 and six in round 12. Each test has a shuffled null.

- **Prediction** (`predict.py`): the arm at a round's opening against fixes during that round. Null for the footprint: at most 1.06. With all pull requests kept, `hub_solve_writes` (1.36) and `shared_inplace_writes` (1.73) also separate; both now read 0.
- **Is it coupling or only the busy file?** (`confound.py`) Without constructors: 1.35, unchanged. In files other than `coordinator.py`, against neighbours in the same file: 1.17 [0.84, 1.45], **not separated**. So "the coordinator is where fixes land" is shown; "being handed the coordinator causes them" is not. Multi-assigned given the footprint: 1.06 [0.91, 1.28], nothing of its own.
- **Did cleaning help?** (`cleaned.py`) Cleaned places against places also changed but not cleaned: footprint 0.76 [0.37, 1.16], duplication 0.62 [0.26, 3.11]. No arm separates at either level. A first version compared with untouched places and showed large gains; that was regression to the mean, and it was replaced.

## Forms (`form.py`)

- **log2 ratio.** At the PIN, one of 2,509 footprint statements pays 0.0006 and the last duplicate copy pays 8.93: about 15,000 to 1. Nothing in the data supports a rising price near zero. Inside a function, the footprint's effect is best described by "any at all" (left-out deviance -129), then log2 (-106), and worst by a straight line (-69). Summed over functions, that argues for a steady price per carrier, not one that depends on how many remain.
- **Linear** is therefore proposed for the footprint. It was not tried by itself on the small arms: replacing `+1` by `+10`, or paying shares of round 10's count, changed nothing measurable (`tables.py`).
- **Reference point.** The merge base stays. Both forms add up over a chain of merges, so the order of merges cannot be gamed.
- **Gate-only against weighted.** Any rise is refused at any weight, so an arm at 0 works as a guard and its weight is idle.
- **One pool or parts.** Fixes per 1,000 statement-rounds: core 7.0, config 6.8, solver 5.2. The footprint exists only in core, so outside core no tested arm steers. The card cannot be tested. One pool stays; a part-wise score would have no evidence behind three of its four parts.

## Replay of rounds 10 to 12 (`replay.py`, `tables.py`)

96 merges lowered some arm. Each table orders the same moves by points per line changed, a move takes time in proportion to its lines, and the count is of recorded fixes on its functions that still lay ahead: fixes that *could at most* have come earlier or not at all.

| order | share of 524 pairs ahead | minus today |
|---|---|---|
| today's table | 0.43 (225 pairs) | |
| **proposed** | **0.475 (249 pairs)** | **+0.050 [+0.016, +0.085]** |
| footprint alone | 0.52 | [+0.043, +0.154] |
| smallest first, no score at all | 0.50 | +0.073 [+0.020, +0.135] |
| best possible | 0.60 | +0.170 [+0.119, +0.231] |
| null: vectors shuffled among the moves | 0.44 [0.39, 0.49] | |

- **Today's table is no better than a shuffled one, and the proposal, though better than today's, is still inside the shuffled band.** Taking small moves first does at least as well as either. Points per line matters more than the weights.
- By round: round 10 gains (0.65 to 0.69); round 11 is a tie (0.216 to 0.212), as few fixes follow it.
- What would have moved: `#3185 R10-LEARNED-STORE-LOAD` and `#2375 R10-STORE` enter the first ten, with 7 and 8 later fixes on their functions. The first four places do not change.
- 18 tables were tried. Footprint prices from 0.03 to 1 a statement all beat today, and 0.01 does not. 0.1 is the middle of that range on a log scale, not the best performer; higher prices scored better on these same rows, which is a reason for the verifier to test them, not to adopt them.

## Proposed table, all 24 arms (`PROPOSAL.json`)

| arm (value at the PIN) | form | weight | status | why |
|---|---|---|---|---|
| `coord_footprint` (2509) | linear, points per statement removed | 0.1 | changed | predicts fixes beyond size and the shuffled null, with a signal of its own; any price from 0.03 to 1 beats today in the replay |
| `coordinator_multiassigned_attrs` (99) | none | 0 | to gate-only | adds nothing once the footprint is held (1.06 [0.91, 1.28]); a design reading finds 68 of 99 counted only because construction is its own function |
| `duplication_copies` (6) | log2 ratio | 8.9278 | undecided, old weight stays | no signal overall (0.91) or for its own classes (0.86 [0.43, 1.54]); too few carriers to call it zero |
| `hub_solve_writes` (0), `shared_inplace_writes` (0) | log2 ratio | 5.4429 | old weight stays, acts as a guard | reads 0 at the PIN: can earn nothing, a rise is refused at any weight |
| `untyped_payload_keys` (0) | log2 ratio | 6.9045 | old weight stays, acts as a guard | reads 0 at the PIN: can earn nothing, a rise is refused at any weight |
| `family_splits` (0) | log2 ratio | 5.466 | old weight stays, acts as a guard | reads 0 at the PIN: can earn nothing, a rise is refused at any weight |
| `dead_members` (0), `coordinator_private_reach` (0), `import_cycle_modules` (0), `public_unused` (0), `card_dead_definitions` (0) | log2 ratio | 1.0 | old weight stays, acts as a guard | reads 0 at the PIN: can earn nothing, a rise is refused at any weight |
| `literal_clone_copies` (92), `params_over_10` (7) | log2 ratio | 1.0 | undecided, old weight stays | no signal beyond size in the main reading |
| `private_cross_module` (6), `layer_violations` (2) | log2 ratio | 1.0 | undecided, old weight stays | place is too weak to test by function; file-level cleaning not separated |
| `card_clone_copies` (100) | log2 ratio | 1.0 | undecided, old weight stays | the evidence charges a card fix to the whole file, so no test is possible |
| `reflective_writes` (10), `computed_attr_access` (27), `shape_copies` (21) | none | 0 | gate-only, as today | no signal beyond size in the main reading |
| `card_rule_copies` (67) | none | 0 | gate-only, as today | no test is possible on the card |
| `family_orphan_overrides` (0), `unread_private_globals` (0), `unused_boundary_imports` (0) | none | 0 | gate-only, as today | reads 0 at the PIN |

## What it would steer toward

| move, measured at the PIN | today | proposed |
|---|---|---|
| M2 solve pipeline, parts P1 and P3 (footprint 2509 to 2407, multi-assigned 99 to 92) | 0.16 | **10.20** |
| M3 duplication, patches P2 and P4 (copies 6 to 3) | **7.21** | 7.21 |

Today three copies are worth 44 times the solve pipeline; under the proposal M2 comes first. **17.4 points is the reachable figure shown by a prototype.** Both trees compile; their tests were not run here. M2's P4 conflicts on top of P1 and P3, and P5 was not measured. Four M3 patches no longer apply and one changes nothing. M1, M4 and M5 have no prototype and get no figure.

The next large move is the learners' state leaving the coordinator. The M2 design counts 418 statements as an upper bound, so at most 42 points; without a prototype it must not become a target. The standing target of +22.7 per round is in today's units and has to be restated with any change of table.

## What would prove this wrong

- On the held-out rows the footprint's ratio falls to 1.06 or below, or the proposal does not beat today's table.
- After M2 lands, the functions that left the coordinator are fixed as often as before.
- A same-file comparison with more data settles at 1.0: then the footprint only marks a busy file, and weighting it buys nothing.

**Strongest argument against the proposal:** defects are found where finders look, and they look at the coordinator. The record holds no measure of attention per function, so this cannot be excluded.

## Run it

`python3 scripts/<name>.py EVIDENCE_DIR PIN_TREE` from this directory, for `predict`, `cleaned`, `process`, `confound`, `form`, `replay`, `tables`, `classes`; each takes under a minute. `measure_moves.sh TREE OUT` reads one tree. Printed results are in `out/`.
