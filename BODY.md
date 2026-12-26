Six groups that mostly remove special cases, joined on batch F. Production: 362 lines added and 556 removed in 22 modules. It closes no issue.

## What a user sees change

- The hot-water charge settle window is a plain 30 minutes after the charge ends; a flat interval late in it keeps the charge open one window longer.
- A clock set back no longer teaches a wrong heat output, a disinfection stamped ahead of the clock no longer holds off the next one, and a pump mode read ahead of the clock counts as expired.
- The learned internal gains no longer climb to their ceiling in the hours never sampled.
- The what-if preview refuses a wood price that is not a finite number in the options page's range.
- An experiment on an hourly install now pairs its shorter cycles; the buffer tank's standing-loss sample uses the same longest gap as the house learners.
- A zone group beside one with an unread thermometer now learns.
- A scenario price row that is over the bound as published but plausible after the currency factor is now kept.
- A forecast record the reader would refuse is no longer stored by the debug collector.

## What it holds

| item | reviewed sha | its body | verdict |
|---|---|---|---|
| R12-SIMPLIFY-P01 | `8ce175257bdc10b1edb7c1b06876b5679939e7e1` | `handoff-body/r12-simplify-p01` at `bfdbfeefbcbd` | `probe/pre-simplify-p01-8ce17525-local` at `257eb0feaa9d` |
| R12-SIMPLIFY-P02 | `a57488aa660b97ab1920cd236e565ca031a7604d` | `handoff-body/r12-simplify-p02` at `765af9086a57` | `probe/pre-simplify-p02-a57488aa-local` at `462d13710b50` |
| R12-SIMPLIFY-P07 | `01919f1c4fa74a330e47b730636ef557b10db859` | `handoff-body/r12-simplify-p07` at `78f85ed0ae3d` | `probe/pre-simplify-p07-01919f1c-local` at `61a05b01f224` |
| R12-CLASS-CLOSE-PRODUCT part 3 | `1e6d9668313d879fd46db3d9a060b4330e5cf520` | `handoff-body/r12-class-close-product-p3` at `2a1bf3937903` | `probe/pre-class-close-product-p3-1e6d9668-local` at `77c0aca29988` |
| R12-SIMPLIFY-P15 | `98ce470e4953d1451e6f63e8ee6fc4c5090339bc` | `handoff-body/r12-simplify-p15` at `3f7e6caa1e73` | `probe/pre-simplify-p15-98ce470e-local` at `f5c6f60418f2` |
| R12-SIMPLIFY-P06 | `3b9ffbc5b0c51ccdf1844baa14565500b3113419` | `handoff-body/r12-simplify-p06` at `2495dc767f71` | `probe/pre-simplify-p06-3b9ffbc5-local` at `00c57b771de7` |

The join itself is reviewed: `probe/pre-batch-g-03d37f3a-local` at `c83edd513068`, no finding; only the two hand resolutions differ from the automatic merges. Batch F (#4935) is on main; this head holds it through `abdbc16458d5`, so read the diff against main. The delivery rows of #4933 are not in it.

### Rules removed, by member

- P01: the falling-tank test that could extend a 15-minute window, with its four thresholds.
- P02: `actuation_slot`, the neighbour gate, `_in_order`, `_PAIR_R` with the `collinear_pairs` list, and a second `climate.` filter.
- P07: three copies of the grid fee's window, mean and mode rules; one owner reads the fee of an interval and the ledger's price of it.
- P15: the plan record's second validator and its tolerances, two array-length guards, one repair loop's copy and three copies of one recording test.
- P06: the experiment gate's told-COP term and unmetered cap, the second copy of the house at its start, two copies of the clock test, the buffer tank's own sample limit and two spellings of an interval's cost.
- Part 3 of the class close adds no rule of that kind; its added rules are listed in its body.

Each member's body names what decided each removal and the rows it left in, with their numbers.

### Hand resolutions of the join

`coordinator.py`, the accuracy sample: P06's `interval_cost` with batch F's cycle-mean draw (`drawn = cycle_draw.mean_kw(...)`). The structure record is re-recorded on the join; every row is under main and under both parents.

## Head

`29f5879b27cb59b8885d99bdaf42b9dd6fa72c4d`.

On the reviewed join `03d37f3ab22a` it adds ledger rows for the join's unpinned sites, one test change in `tests/features_actuation.py` (the stored-probe check reads a raised `ValueError` or `OverflowError` as a failure instead of stopping the script) batch F through `abdbc16458d5`, and two rows of `tests/entities.py` that named lookups the simplifications removed, then one more ledger row.

## Mutation proof

Each member's proof is in its own body, taken at the reviewed sha. On the join, `tests/mutation_table.py` against batch F counted 25 added unpinned sites; 23 `killed_by` rows for them are in this head, the last for `sysid.py` line 1430.

## Null control

Each member's null control is in its own body. The join adds no behaviour: the two hand resolutions are each held by a check that fails when the line is put back (`tests/features_inputs.py`, "its kWh and its cost are that mean's over the cycle": 2 of 370 fail; `tests/features_plan.py`, the interval's mean price at each one's own draw).

## Figures

- `python3 tools/audit/archscore/score.py --diff b747001e 03d37f3a` -> `Architecture score: dS +0.0000 NULL`
- `git diff --numstat b747001e 03d37f3a -- custom_components`, at the reviewed join -> 362 added, 556 removed, 22 files

## Red checks

CI has not read this head. Run outside CI:

- `tests / fast`, `tests/stress.py` ("no scenario exceeds its own recorded cost by the budget factor"): `winter/tariff+cycle` and `winter/tariff+pv+cycle` are over their budget on the box, as they are for other heads on this main. Paired with main `959b258ff49d` on one machine, three rounds, median CPU ratio new/old 0.9922, 0.9790 and 0.9456 over the three scenarios, with equal evaluation and simulation counts (`ciproxy/job-stress-pair-g-29f5879b`).
- `tests / replay`: `cycle_cost` fails on `install-away.json` and `synthetic-dhw-only.json`, the two fixtures that also fail on main; the figures of this head are not above those of batch F on the same machine (`ciproxy/batch-g-replay-29f5879b`).
- Nightly floor arm (Home Assistant 2025.6.0): 70 of 72; `hb:positive_control` and `run:exit_status` fail on this kind of box (`ciproxy/batch-g-nightly-29f5879b`).
- At `680ef8f6`, one ledger file behind this head: `tests/entities.py`, `tests/structure.py`, `tests/class_ratchet.py`, `tests/typing_ruler.py`, `tests/comment_ratchet.py` and `check_scopes.py` exit 0.
- Instrument self-tests the diff selects, at this head with batch F's `d678adf52766`: 94 of 94 exit 0 (`ciproxy/batch-g-selftests-29f5879b`).
- Nightly stable arm (Home Assistant 2026.12.3, Python 3.14): 72 of 72 passed (`ciproxy/batch-g-nightly-stable-29f5879b`).

## Forward-carry

- none beyond the members' own. Three review notes belong to R12-CLASS-CLOSE-PRODUCT and already stand on the round 12 roster (`handoff/audit-r12-roster` at `e10f706604c9`, not yet on `main`): part 3's two note carries, one of them that its two-zone room-error tables are not re-derived, and from P06 the prediction held while the experiment commands the pump and the third copy of the clock test in `DrawRange.learned_max_kw`. Carry: dismissed: nothing for this pull request to land; the three are routed on the round 12 roster, which this check does not read.

## Friction

`none`

## Approval

No policy file changes. Pending the approving review of `@tvofi` for the code-owned files in the diff. No approval is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
