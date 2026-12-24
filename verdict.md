Fix review: merge 2d9479b74e15db7a5bca0523d4694e53dc01b3b5

pending-ci: gate

Delta review of ca6960e5..2d9479b7. The verdict at ca6960e5 (`probe/pre-nzone-schema-ca6960e5`) and its round 1 stand for everything unchanged.

## The delta

The group's own patch against main is the same in every file but three (`ev/owndiff.txt`):

- `zone_groups.py`: `_slot` is now `_read_actuation_slot` and `_lost` is `_lost_keys`, at their definitions and calls. No other line moved.
- `tests/entities.py`: `entry_config.py` joins the migrated modules, with one dispositioned site, `warn_refused_zone_groups`. The reason given is true: `EntryConfig.zone_groups` is empty there and cannot say that a list is stored or why it is refused. A later key read in that module stays refused.
- `tests/structure_budgets.json`: `class_excess_loc` 16207 against main's 16209.

## Both blocking findings of ca6960e5 are resolved

- The mapping-read census (`ev/census.txt`): fails at ca6960e5, passes at this head and at main 29be5a78.
- `python3 tests/closure.py no-copies`: exits 0 at this head.

## Merge

No conflict with main 29be5a78, which this head already holds, nor with 0437a8e4 or 1a9285d3; the ledger driver settles `tests/closures.json` and `tests/structure_budgets.json` on both.

## Not run

- `tests/features_inputs.py` did not finish within 100 s here, so it is not run at this head.
- `tests/entities.py` whole, `tests/structure.py`, the closures, golden and every mutant. pending-ci: gate

## Findings

- Note: the published body names ca6960e5 as its head and says a run of `tests/entities.py` is still going. It needs this head and that result before the pull request opens. Carry: R12-NZONE-SCHEMA
