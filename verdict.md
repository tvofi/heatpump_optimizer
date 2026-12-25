Fix review: merge 2d61546575832f24fb19e2de2c0628cff9830853
pending-ci: gate

Delta only: `c93f434d..2d615465`, two planted attempts under `tools/audit/archscore/planted/redteam/`, no counter, no weight and no recorded pin. Everything before it stands on the verdicts of `c93f434d`, `f85a49ed` and `18e28800`.

This is not a clearance to land by itself. The live calibration at `c93f434d` failed four of its 602 checks, so it must be green at this head first. `expected.json` and `tests/arch_score.py` need tvofi's approving review.

## The four red checks

- `rt_57h` and `rt_65` read more dead members because the attempt gave several classes in one file the same name, and main's census resolves a repeated name to one class. The wrapped code is in use. Every class now has its own name within its file, so the attempts test what they are named for, the footprint and the private reach. The recorded words, NULL and IMPROVES, stay.
- `rt_66` labels receivers `Any` only. Its subject is that `Any` hides members from the census. The other labels of the rotation are false types for a receiver and moved a live member to dead, which is not the attempt.
- The known-open check follows from `rt_65` and `rt_66`.

Re-recording would have written the fixture's fault down as the expected word. Repairing the fixtures is the right repair.

## What the gate must show before this lands

- `pending-ci: gate` stands for the whole of `tests/arch_score.py`, the live calibration included, with no pin moved. The opener reports that the attempts 57 to 57h read NULL and 65, 66, 68 and 69 IMPROVES; I have read the change and not run it. If a pin moves, this verdict does not cover it.
  Carry: R12-CLASS-CLOSE-GOV

## Notes

- Note: main's dead-member census reads live code as dead where one file repeats a class name, a nested class included. An honest refactoring of that shape would be refused. The attempt now steps around it; the census itself is unchanged.
  Carry: R12-CLASS-CLOSE-GOV

## Not run by me

- The live calibration, `tests/arch_score_head.py`, the `--stored` run and `tests/entities.py`.
