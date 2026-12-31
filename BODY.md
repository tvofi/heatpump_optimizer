The test double accepted service calls on unavailable entities, which Home Assistant skips (#3800), and four ratchet swap cases from an earlier branch were never landed. This adds the skip, its guard pin and the four cases. Test-only.

## Head

fc0f6f26418091b4876c8c7273fa6a7b887d2cc1

## Mutation proof

- With main's `tests/harness.py`: `FAIL R12-P3 FakeServices.async_call skips unavailable entity targets (#3800)`, 1 of 1205 guard pins.
- One change to the ratchet per swap case (measure at main's line commit instead of the merge base for A and D2, at main's tip for D1, raise check reading the line table for E): only that case fails, and the earlier cases pass.

## Null control

On the unmodified tree the structure self-check and the guard pins pass.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

`none`

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
