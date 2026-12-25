Fix review: merge c93f434dcd28eb1648255c480ecb4f4058f163a7
pending-ci: gate
bus-nonce: 981080118646a7bdd1ef2a4d29ff211f

Delta only: `f85a49ed..c93f434d`, one file, `tests/arch_score.py`, three changed lines. The verdict of `f85a49ed` (43011054) was blocked `tests-red`; that block is resolved. Everything before it stands on that verdict and on the one of `18e28800` (d0930ef3).

This is not a clearance to land by itself: `expected.json` and `tests/arch_score.py` need tvofi's approving review.

## The block: resolved

The package that `dead_public_names()` plants now has `class HeatPumpOptimizerCoordinator(DataUpdateCoordinator):` and imports that base. Main's `is_ha_method_root` therefore counts `_async_update_data` as called, and the plant without a dead name holds no dead member. This is the repair the last verdict named, and nothing else changed. All five checks of `dead_public_names()` pass here on Python 3.14; four of them failed at `f85a49ed`.

## What the gate must show before this lands

- `pending-ci: gate` stands for the whole of `tests/arch_score.py`, the live calibration included. The pins in `expected.json` were measured before main's `34dbfaaa` changed `tests/structure.py`, and no run has yet compared them with those counters. If a pin moves, this verdict does not cover the re-recorded file. Carry: dismissed: the gate at this head runs it before anything lands

## Notes

- Note: figure: the body's "602 of 602 at the head, the whole live calibration included" was measured at `18e28800`, as its own section on the head says of figures without a named head; it is not a run on this head. Carry: dismissed: the gate's own run replaces it
- Note: the notes of d0930ef3 stand unchanged; the three it routed go to the round-12 group named there. Carry: dismissed: routed by that verdict, and the dispatcher puts them on the group's row

- Note: checks: at signing, `gate` is red only because another run at this head is still being judged, and `tests / nightly-status` is red for surviving mutants on main. Neither comes from this change; the other finished checks pass, and `tests / arch-instrument`, the test shards and the governance jobs still run. Carry: dismissed: the gate decides them

## Not run by me

- The whole `--stored` run and `tests/arch_score_head.py` (18 of 18): the opener's figures.
- The live calibration, `tests/entities.py` and the Linux recording of the closure.
