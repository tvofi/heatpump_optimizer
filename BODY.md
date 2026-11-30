Main's `tests / closures` job is red (job 142243196197 on f8e5c2f459, the #3967 merge): `closure.py no-copies` refuses `tests/ha_contract.py` defining `_release`, a name production's `fault_log.py` already defines. The test helper is a Home Assistant version-order function, not a copy; this renames it `_release_order`, with no behaviour change.

Cause: a semantic merge collision. #3870 (7095f4ac45) added `fault_log._release` to main; #3967's CI last ran at db44b7f9c8, whose base predates #3870, so its `no-copies` scan saw no collision and was green. The merge put both on main.

## Head

0a2e8ad7f848831bdcb09b706480777e78d84a20

## Mutation proof

Restoring `tests/ha_contract.py` from origin/main (the name `_release`) at this head: `python3 tests/closure.py no-copies` exits 1 with `COPY-CLAIMED: tests/ha_contract.py defines '_release', which is production's fault_log._release`.

## Null control

origin/main 19a1d2835f: `python3 tests/closure.py no-copies` exits 1 with the same line; at this head it exits 0 with `closure: no test file defines a symbol production also defines`.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none
