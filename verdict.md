Fix review: merge 01919f1c4fa74a330e47b730636ef557b10db859
pending-ci: gate

Round 2, a delta review of 44b614ca703cf10c3243c7a89ca3a541f2c69fce to 01919f1c4fa74a330e47b730636ef557b10db859. The head holds main ab7f45c2ad693af71ac60614e56cfc76a5e91581. Main is now 659aa761a9d82437857193287e2270798c9fe431 and has since changed only dev/programme/RULINGS.md; `git merge-tree` against it exits 0.

**Both blockers are resolved. The P07 removal can join the batch.** The branch's own production patch is the one the last round measured (`git patch-id` 9c97ea70df7f at both heads), so the delta is a merge of main and three commits that change only tests. Nothing in it calls for a full re-review.

## Earlier points

### B1. Features freeze: resolved

`features_freeze.tree_refusals` at the head returns nothing (1 refusal before). The 68 lines left `tests/features_inputs.py`, which is again as main has it. They were not moved to `tests/features_plan.py`, as I proposed, but to two pins in `tests/guard_pins.py`. That is as good: no span was pinned in the manifest, and the manifest is untouched. Compared by reading, all five second-level fee cases, the three scenario prices with their latch, the odd-row series and the two status answers are there with the same values.

`tests/entities.py` whole: 3357 of 3357 pass

Carry: dismissed: resolved at this head

### B2. Main's pins on removed rules: resolved

features_cycle passes 48 of 48 and features_surface 1320 of 1320, with main's five checks ported:

| check | what it still holds |
|---|---|
| a fee from an entity | unknown while the entity says nothing, now asked of `interval_fee`; all seven rows kept |
| a part's price | one row per stretch at its own price plus fee; NaN where unknown |
| a mean by the hours | weighted mean and unknown; the zero-hours row became equal values over unequal hours |
| the price rows of an interval | same rows, hours at twelve decimals |
| an interval's paid price | same rows, each part built with its one piece |

Carry: dismissed: resolved at this head

### N1 to N4: unchanged

The production patch is the same, so they stand as round 1 wrote them. N1, the shown price staying empty while the plan runs on the fixed part, is in the body as pending owner confirmation.

Carry: dismissed: no change since round one

## New notes

Note: body: the zero-hours row of the mean was dropped from the test, and the body names that table as ported without the reason I asked for. The reason: `pairs_interval` admits only 0.05 h and more before both `interval_parts` calls, so a mean over no time is never asked for. No guard is needed.
Carry: dismissed: unreachable case, the reason stands here

## Mutation proof

Thirteen mutants of mine at this head, all killed; an inert edit stays green in guard_pins, features_inputs and features_cycle.

| killed by | mutants |
|---|---|
| guard_pins.py | overlap weight, minute range, plan fallback, scenario latch, row that is no mapping, row without a start |
| features_inputs.py | absent fee key, unpriced scenario |
| features_cycle.py | unreadable fee read as zero |
| features_surface.py | unknown fee in the backfill, one stretch per part, unknown price booked as free, unknown mean |

The moved checks still refuse a wrong weight, a missing minute, a wrong latch and a bad row. The two status answers they also hold were compared by reading only.

## Null control and combination matrix

- `generality_matrix.py` at the head: 73 of 73 rows, 236 of 236 levels, 27477 of 27477 pairs.
- Carried from round 1 on the unchanged patch: the plan input is the same bits for no fee, a fixed fee and a fee entity, readable or not; with time rules it differs by at most 5.0e-16. No row can get worse, so a plant replay has nothing to measure.
- The body's matrix names a test for each row the change reaches and the reason for the rows it does not.
- No golden file, claim file, VERSION, manifest version or release note is touched. No budget rises. Architecture score taken anew: dS +0.0000 NULL. The change adds no threshold, gate or special case.

## Run whole at this head

| script | result |
|---|---|
| features.py | 6488 pass |
| features_plan.py | 482 pass |
| features_cycle.py | 48 pass |
| features_surface.py | 1320 pass |
| features_inputs.py | 289 pass |
| guard_pins.py | 658 pass |
| doc_claims.py | 487 pass |
| entities.py | 3357 of 3357 pass |
| structure.py, class_ratchet.py, comment_ratchet.py | pass |

Not run here: `stress.py`, `env_drift.py` (run in round 1 on the same patch) and the mutation table. The gate in CI decides those. No pull request exists, so no CI run and no red history was read.
