The verdict-bearing score line outside the section (#2647, run41): the gate
reads the section up to the next level-one or level-two heading only.

## Head

`0000000000000000000000000000000000000000`

## Mutation proof

Reverting the guard turns `tests/structure.py` red on `max_cc`.

## Null control

The unmodified tree passes.

## Raise justification

Payments tried: moved the helper into its caller; arch_score read it worse.

## Figures

Architecture score: dS +0.1000 IMPROVES

`37 passed`: `node tools/policy/check-wave-script.mjs`

## Red checks

none

## Forward-carry

`dev/governance/dimensions/D7.md`

## Friction

`ratchet-budgets`: `cost`: a one-sided cap is measured at head only, so two branches can
each be honest and their merge red.
gate-scoping: unenforced: a directory prefix reads as a safe over-approximation.

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
