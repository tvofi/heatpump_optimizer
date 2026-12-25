Fix review: merge 9a1f74428cbc8a21d7f2953cc1b7abbb9cd88af1
pending-ci: gate

Third review of this group, a delta from 79ddea0d (blocked, `probe/pre-outside-why-now-79ddea0d-local`): one commit, seven label strings and one check in tests/card.mjs. The solver and the card file are untouched. The head merges with main 659aa761 without a conflict.

## The open block: resolved

`entity.sensor.plan_narrative.state.later_floor` no longer says that a later minimum temperature holds. In strings.json and all six languages it now equals the card's `reasons.later_floor`, word for word. The narrative's own sentences already had the neutral wording. None of the six old phrases is left outside `dev/`.

The sentences that still say the zone stays above the minimum (`whynow.later_floor`) are the card's, and it picks them only where the plan holds it; the last review checked that.

## The new check

"the sensor's later-floor label is the card's, in every language" passes at this head. Its comparison, run on both commits (`ev/labels.mjs`): all seven pairs differ at 79ddea0d and all seven agree here, so it would have found the block. The files it reads are already in the closure of tests/card.mjs, so a later edit to a translation selects it.

## Notes

- Note: body-head: the body still names 79ddea0d as its head and does not mention this repair. To be corrected when the pull request is opened.
  Carry: r12-outside-why-now

## Generality and simplicity

Text only: no number, no special case, no setup treated differently.

## Run here

- tests/plan_view.py: exit 0. tests/card.mjs, whole: all checks pass.

## Not run

- tests/card.mjs with an old label put back: stopped, because the machine was overloaded. The comparison above stands in for it.
- tests/entities.py (which holds the language parity checks), tests/features_surface.py and the rest of the gate. No pull request exists for this head, so there were no red checks to read.
- The sweeps, mutants and drift runs of the second review were not repeated; no code they cover has changed.
