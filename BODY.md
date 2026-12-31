The typing ruler pinned `homeassistant-stubs` 2026.9.3. Upstream has emptied and deprecated that package, because Home Assistant ships `py.typed`. The ruler now reads the annotations of the Home Assistant release the lock installs. The 62 `mypy --strict` errors this exposed are repaired in the types, and the census stays at 0 errors and 0 ignores. This follows the first two dependency changes and contains them until they merge.

- **The pin.** Guard 2 holds the installed `homeassistant` to `tests/requirements-typing.txt`. `tests/typing_budgets.json` names it without a version, so a routine bump does not touch that file. Its `ruler` block is frozen by `budget_raise_gate.py`, so this change needs the owner's review.
- **The schemas (40 of the 62).** Home Assistant types its schemas with `probatio` and, since 2026.9, makes `import voluptuous` resolve to it. At the floor, 2025.6.0, it is still the real `voluptuous`. The new `schema_lib.py` states that once: `probatio` for the checker, `import voluptuous` at run time as before.
- **The rest.** Names are imported from the module that defines them, the repair flows return `RepairsFlowResult`, and `predictive_info` has a `TypedDict`.
- **The beta arm.** `ha-beta.yml` runs the unchanged `nightly-ha` action on the `beta` image on days 1-7 and 24-31. It is advice only: no pull request starts it, it is read-only, and no required lane names it.
- **From the review of the second change.** A check reads the bump workflow's own default for `HA_TYPING_AUTOMERGE`, so an unset variable stays off. The bump's body now gives the time from which the release is old enough for the unattended merge.

One `cast` is new, in `_fetch_weather_forecast`. It states the reply shape Home Assistant's `get_forecasts` service returns. The alternative was a check that raises by hand the error Python raises already.

## Head

`ad52e4eac46d552367e43d6f1be98c066fa14075`. The product code is the same as at `842b535ee4`, where the drift run and the suites that read only the product were taken.

## Mutation proof

Each line is a mutant, then the check that goes red.

- `check_pins` accepts any installed homeassistant: `guard 2 accepts the lock's homeassistant and refuses another, none, or a lock without the pin`
- `third_party` names `homeassistant==2026.12.4`: `the ruler block holds no versioned homeassistant, so an HA bump leaves the budget file alone`
- the lock loses its homeassistant pin: `the typing job's hashed lock installs the recorded pins`
- `schema_lib.py` typed as `voluptuous` again: 40 errors
- `store.py` imports from `helpers.storage` again: 1 error
- `predictive_info` is `dict[str, object]` again: 2 errors
- `handle_assign_entity` takes the set-point for any slot: `a manual setpoint sent with another slot is ignored`
- the workflow's default is `'on'`: `ha-typing-bump.yml reads an unset HA_TYPING_AUTOMERGE as off`
- the bump's time is not rounded up: `the bump's body states the time from which the release is old enough for the unattended merge`

## Null control

Unmutated, the source ruler passes and mypy reports no issues. Before the change, the three new ruler arms were red. `tests/env_drift.py --all` on the base's product code against main reports no drift, and so does this head.

## Figures

- 62 errors before, 0 after: `python3 tests/typing_ruler.py --mypy`
- 57 scenarios, no drift: `python3 tests/env_drift.py --all d04c3bef186f3f4df0bc8d4eead12773a32b869c`
- `module_excess_loc` 16678 to 16677: `python3 tests/structure.py`
- floor names, 0 missing and 0 unrecorded: `python3 tests/ha_floor.py check`

## Red checks

- `budget-raise-gate`: red until the owner approves at the head. It signs no edit of the frozen `ruler` block, and this change makes two; `## Raise justification` names them. No cheaper detector exists: the gate is the detector, and a red here is its purpose. Standing cost: none beyond the review.

## Raise justification

No count rises. The gate reads two edits of pinned values in `tests/typing_budgets.json`:

- `ruler.homeassistant_stubs`: `2026.9.3`, removed with the package.
- `ruler.third_party`: `homeassistant` added without a version; `threadpoolctl` removed, because the integration no longer requires it.

Payments tried: none changes this, because no code pays for it. Keeping the key would pin a package nothing installs. Storing the Home Assistant version there instead would make every routine bump need the owner's review.

Architecture score: dS +0.0000 NULL

## Unpinned sites

- `custom_components/heatpump_optimizer/schema_lib.py:11 GUARD_OFF`: equivalent at run time; triaged in `tests/mutation_ledger/survivor_triage/schema_lib.py/`.
- `custom_components/heatpump_optimizer/services.py:1016 GUARD_OFF`: killed by `a dumb mixing valve persists the manual setpoint without an entity` in `tests/entities.py`; re-pinned in `tests/mutation_ledger/killed_by/services.py/`.
- `custom_components/heatpump_optimizer/services.py:1040 GUARD_OFF`: killed by the same check; re-pinned in `tests/mutation_ledger/killed_by/services.py/`.

## Forward-carry

none

## Friction

`none`

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
