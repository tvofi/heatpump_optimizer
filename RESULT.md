Design done: 9cab63b45e1c77fd9f7405cefff07af7ca4c9ee3

Group R13-SEAM-LEARN-EVIDENCE, third round, on design/r13-learn-evidence. Measured on 4989674191 (base), base + the second round's prototype, base + this one. Only the two open points changed; the rest of the note stands word for word.

## 1. An ended defrost
- Metered heat refuses a defrost only while it stands, as on the base. Store, ceiling and comfort asks refuse also one that ended since the sample opened and at most 30 minutes ago (`DefrostWindow.ended_within`, `RECOVERY_S`). The look-back no longer grows with the interval.
- Counters, -6 C, a defrost every 60 / 90 / 180 min, COP folds and planned over counted COP (1 is right):
  | interval | base | second round | now |
  |---|---|---|---|
  | 30 min | 99 each; 1.003, 1.000, 0.997 | 0, 33, 66; 1.074, 1.061, 1.031 | as the base |
  | 60 min | 99 each; 1.003, 0.999, 0.998 | 0, 33, 66; 1.072, 1.060, 1.031 | as the base |
  | 120 min | 49 each; 1.013, 1.007, 1.005 | 0, 0, 17; 1.072, 1.046, 1.027 | as the base |
- 96 cells (counters; heat meter as a mean, at the instant, with a slow recovery; -1 and -6 C; 3 intervals; 3 defrost rates and none): COP and house loss equal the base in all. Null, no defrost: all three trees equal. Perturbation, the metered kind looks back again: 1.061 at 30 min, 1.025 at 120.
- Store asks let through at 120 min, a defrost every 90: 396 / 2 / 264 of 396.
- A mark ahead of the clock now refuses nothing: 96 of 96 metered asks after the 400-day case. The marks of part 4 still need `not_ahead`.

## 2. The seeded record
One line in 2b and in Neighbours (a): an emitter record with `seeded_from_evidence` is asked for its seed, not its count. Row in counts.py: count 0, strength 1.309 loads; by count alone False, by count or seed True; never seeded: nothing loads, False.

## For the fixer, what differs from the second round
`Facts.defrosted`, `_STANDING_KINDS` and `_INSTANT_KINDS` without the metered kind, `ended_within` in place of `departed` for the defrost. Nothing else in the prototype moved.

## Weak points
- The 30 minutes are the interval the second round measured, not a measured recovery of the water; the rig has none.
- The finder's matrix reads 1 of 16 and not 0: the metered COP baseline, on purpose.
- A meter read at the instant plans 4 to 15 % too high a COP in frost at 30 min, on the base as here. Refusing does not change it at that interval.

## Suites, second round's prototype against this one
the same checks fail on both. features_inputs, features_surface, features_model and finite_boundary 1 each, all named in the note; guard_pins passes whole; entities 6 each. Four of those six are in the note (key reads, learner census). Two are not: the coverage job's cache key and the release ZIP's build step. This design touches no file of theirs, but they were not run on the base. Not run: goldens, plan matrix, architecture score.

No question for the owner.
