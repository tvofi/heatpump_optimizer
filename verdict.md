Fix review: blocked f85a49ed5ce80f95c9ece655a177b3fbb8d7452c tests-red: four checks of this branch's own test fail once merged with main

Delta only: `18e28800` (merge verdict d0930ef3) merged with main `88b4b398`. That verdict does not carry.

This is not a clearance to land in any case: `expected.json` and `tests/arch_score.py` need tvofi's approving review.

## The block

`PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored` ends with 4 of 375 failed. All four are in `dead_public_names()`, which this branch adds: "a dead public function / constant / class / method raises both dead-name metrics, costs 1.00 and not 2.00". Each reads `dead_members 1->2`, dS -0.585, where the check wants 0->1 and -1.00.

- Cause: the test plants a small package whose `HeatPumpOptimizerCoordinator` has no base class. Main's `34dbfaaa` (R12-SEAM-structure-counters), which the reviewed head did not hold, counts `_async_update_data` as called only on a class whose family has `DataUpdateCoordinator` (`is_ha_method_root` in `tests/structure.py`). So the plant without a dead name already holds one dead member.
- Git merges this without a conflict. The test is not on main, so it is not main's red.
- The counters are right; only the plant is out of date.

| tree | `is_ha_method_root` | `dead_public_names()` |
|---|---|---|
| `18e28800` | no | 5 of 5 pass (the second reviewer's run) |
| `f85a49ed` | yes | 4 of 5 fail |
| `f85a49ed`, planted class given its real base | yes | 5 of 5 pass |

Repair: in the planted `coordinator.py`, import `DataUpdateCoordinator` from `homeassistant.helpers.update_coordinator` and write `class HeatPumpOptimizerCoordinator(DataUpdateCoordinator):`.
Carry: R12-CLASS-CLOSE-GOV

## Owed by the next head

- The live calibration on the merged tree. The body's "602 of 602, the whole live calibration included" was measured with the old `tests/structure.py`. Main has since changed about 3500 lines of it, and the score measures through that file, so the branch's pins in `expected.json` have not been compared with the counters they will land beside. `--stored` does not do that. CI's run of `tests/arch_score.py` does, or a cloud run of the full script. If a pin moves, it is re-recorded with the reason in the commit message.
  Carry: R12-CLASS-CLOSE-GOV
- Note: the body names `18e28800` as its head and says to wait for #4862. Both are out of date: #4862 is in this main.
  Carry: dismissed: for whoever opens the pull request

## What I compared

- The branch's own diff before (against `fea8c79d`) and after (against `88b4b398`): the added and removed lines are equal, except that `tests/closure.py` has left the diff and `closures.json` no longer adds `ABOUT.md`, which main now has.
- `git show --remerge-diff`: the only hand resolution is the docstring of `_is_archscore`, taken from main. The function's code is the same on both sides. That wording came with a repair commit of mine on #4862, which another seat reviewed.
- `tests/closures.json`: the entry of `tests/arch_score.py` holds 175 files. Every tracked file under `tools/audit/archscore/` is in it, and every entry exists.
- `python3 tests/closure.py selftest`: all 137 pass.

## Not run

- The whole `--stored` run was the second reviewer's (371 of 375, Python 3.14); I ran `dead_public_names()` alone, as it stands and with the repair.
- `--smoke`: started and stopped once the block was clear. No result.
- The live calibration, `tests/entities.py` and the Linux recording of the closure. pending-ci: gate
