Fix review: merge c93f434dcd28eb1648255c480ecb4f4058f163a7
pending-ci: gate

Delta only: `f85a49ed..c93f434d`, one file, `tests/arch_score.py`, three changed lines. The verdict of `f85a49ed` (43011054) was blocked `tests-red`; that block is resolved. Everything before it stands on that verdict and on the one of `18e28800` (d0930ef3).

This is not a clearance to land by itself: `expected.json` and `tests/arch_score.py` need tvofi's approving review.

## The block: resolved

The package that `dead_public_names()` plants now has `class HeatPumpOptimizerCoordinator(DataUpdateCoordinator):` and imports that base. Main's `is_ha_method_root` therefore counts `_async_update_data` as called, and the plant without a dead name holds no dead member. This is the repair the last verdict named, and nothing else changed. All five checks of `dead_public_names()` pass here on Python 3.14; four of them failed at `f85a49ed`.

## What the gate must show before this lands

- `pending-ci: gate` stands for the whole of `tests/arch_score.py`, the live calibration included. The pins in `expected.json` were measured before main's `34dbfaaa` changed `tests/structure.py`, and no run has yet compared them with those counters. If a pin moves, this verdict does not cover the re-recorded file.
  Carry: R12-CLASS-CLOSE-GOV

## Notes

- Note: the three notes for `R12-CLASS-CLOSE-GOV` and the dismissed ones in d0930ef3 stand unchanged.
  Carry: R12-CLASS-CLOSE-GOV

## Not run by me

- The whole `--stored` run and `tests/arch_score_head.py` (18 of 18): the opener's figures.
- The live calibration, `tests/entities.py` and the Linux recording of the closure.
