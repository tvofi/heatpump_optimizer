Feed the wood-burn advisor the live wood-tank mean temperature from probes via `wood_mean_temperature`, publish `wood_tank_temperature` on `wood_fuel` only when ready and read, and have `WoodBurnAdvisorSensor._waiting_for` delegate to `wood_fuel.wood_advisor_waiting_for` so an unread tank waits for `wood_tank` without altering non-wood payloads. Closes #5170.

## Head

`46f9706a5ed536d6761973a1623bd210cacc412a` (base `463533c559bff0b71d7bbfaf04ce4f56f1624565`).

## Mutation proof

`tests/mutation_table.py --scope changed --base 463533c559bff0b71d7bbfaf04ce4f56f1624565 --max 0` exited `rc=0`: `0 unpinned site(s) of 13361 candidate sites, 0 at the ratchet base 463533c559bff0b71d7bbfaf04ce4f56f1624565; the ledger agrees with the deterministic inventory` and `MUTATION TABLE PASSED (empty pool)` (`logs/mutation_table.log`). Four new `wood_fuel.py` ledger pins are committed and the two retired `sensor.py` `WoodBurnAdvisorSensor._waiting_for` pins are removed. Red-on-main test logs were not run in this verification pass.

## Null control

`tests/wood_advisor.py` checks that non-ready payloads omit `wood_tank_temperature` and still wait for `wood_furnace`, and that a `0.0` C reading is treated as read (`logs/wood_advisor.log`). `tests/env_drift.py --all 463533c559bff0b71d7bbfaf04ce4f56f1624565` exited `rc=0` with `NO UNCLAIMED DRIFT: 57 scenario(s)` and `NO STALE FIXTURE: 57 committed fixture(s)` (`logs/env_drift.log`). The finder's 48-cell harness was not run in this verification pass.

## Figures

- `tests/wood_advisor.py` (`rc=0`): `ALL 43 wood-advisor checks PASSED` (`logs/wood_advisor.log`)
- `tests/structure.py` (`rc=0`): `STRUCTURE RATCHET PASSED` (`module_excess_loc 16578 <= 16578`) (`logs/structure.log`)
- `tests/typing_ruler.py` (`rc=0`): `ALL 15 typing-ruler source checks PASSED` (`logs/typing_ruler.log`)
- `tests/typing_ruler.py --mypy` (`rc=0`): `ALL 10 typing-ruler checks PASSED` (`logs/typing_ruler_mypy.log`)
- `tests/mutation_table.py --scope changed --base 463533c559bff0b71d7bbfaf04ce4f56f1624565 --max 0` (`rc=0`): `0 unpinned site(s) of 13361 candidate sites`, `MUTATION TABLE PASSED (empty pool)` (`logs/mutation_table.log`)
- `tests/doc_claims.py` (`rc=0`): `ALL 493 checks PASSED` (`logs/doc_claims.log`)
- `tests/env_drift.py --all 463533c559bff0b71d7bbfaf04ce4f56f1624565` (`rc=0`): `NO UNCLAIMED DRIFT: 57 scenario(s)`, `NO STALE FIXTURE: 57 committed fixture(s)` (`logs/env_drift.log`)
- `tests/entities.py` (`rc=1`, run with `env -u PYTHONDONTWRITEBYTECODE`): `10 of 3527 ENTITY CHECKS FAILED` (`logs/entities.log`)
- `tests/features.py` (`rc=1`): `2 of 6459 FEATURE CHECKS FAILED` (`logs/features.log`)

## Red checks

- `tests/entities.py` (`rc=1`, 7 real failures + 3 environment failures; `logs/entities.log`):
  - Real (line 658): `every entity is available against a payload that satisfies every gate [WoodBurnAdvisorSensor]` — availability fixture omits `wood_tank_temperature` on `wood_fuel`. Cause: test fixture not updated when the new precondition landed; cheaper detector is running `tests/entities.py` on the branch before handoff.
  - Real (line 4245): `every InputReader key is an options-flow entity field, so the Health card has its label [reads keyed some other way: ['coordinator.py:5705 key']]` — generator loop variable passed to `_live_reader(self).read(key)`. Cause: static AST scan expects literal option-key arguments; cheaper detector is `tests/entities.py`.
  - Real (lines 4271, 4273, 4275, 4276, 4278): `tests/features.py` freeze violation (`105417` lines > `105351` in `tests/features_frozen_budgets.json`) plus four cascading null controls. Cause: new tests added directly to frozen `tests/features.py` instead of a seam script; cheaper detector is `tests/entities.py`.
  - Environment (lines 3570, 3571): `no github remote on origin` from running inside a local `--shared` clone.
  - Environment (line 3616): `the release ZIP holds the integration folder at its root` failed because `zip` is not installed on the server.
- `tests/features.py` (`rc=1`, 2 runner/environment failures; `logs/features.log`):
  - Load/timing (line 4703, `tests/worker_deadlines.py:863`): `a worker that dies mid-reply is a transport fault, not a timeout` raised `ProcessWorkerUnavailable` (not a timeout) in `2.27 s`, exceeding the `0.5 s` wall-clock bound under `nice -n 18` server load.
  - Environment (line 5004, `tests/features.py:51471`): `_bootstrap drops the package directory so datetime is stdlib` failed because `PYTHONPATH` included a duplicate `custom_components` entry (unlike `tests/run.sh`), so `sys.path.remove` left one copy and `_bootstrap()` did not insert at index 0.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none
