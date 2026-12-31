The typing ruler pinned `homeassistant-stubs` 2026.9.3. Upstream has emptied and deprecated that package, because Home Assistant ships `py.typed`. The ruler now reads the annotations of the Home Assistant release the lock installs. The 62 `mypy --strict` errors this exposed are repaired in the types, and the census stays at 0 errors and 0 ignores. This follows the first two dependency changes and contains them until they merge.

- **The pin.** Guard 2 holds the installed `homeassistant` to `tests/requirements-typing.txt`. `tests/typing_budgets.json` names it without a version, so a routine bump does not touch that file. Its `ruler` block is frozen by `budget_raise_gate.py`, so this change needs the owner's review.
- **The schemas (40 of the 62).** Home Assistant types its schemas with `probatio` and, since 2026.9, makes `import voluptuous` resolve to it. At the floor, 2025.6.0, it is still the real `voluptuous`. The new `schema_lib.py` states that once: `probatio` for the checker, `import voluptuous` at run time as before.
- **The rest.** Names are imported from the module that defines them, the repair flows return `RepairsFlowResult`, and `predictive_info` has a `TypedDict`.
- **The beta arm.** `ha-beta.yml` runs the unchanged `nightly-ha` action on the `beta` image on days 1-7 and 24-31. It is advice only: no pull request starts it, it is read-only, and no required lane names it.
- **From the review of the second change.** A check reads the bump workflow's own default for `HA_TYPING_AUTOMERGE`, so an unset variable stays off. The bump's body now gives the time from which the release is old enough for the unattended merge.

One `cast` is new, in `_fetch_weather_forecast`. It states the reply shape Home Assistant's `get_forecasts` service returns. The alternative was a check that raises by hand the error Python raises already.

## Approval

This diff amends decision 0011 and, with the second change it carries, adds one line to `CLAUDE.md`. It also edits the frozen `ruler` block (below).
The owner's approving review at the head is pending; nothing here records it.

## Head

`bafd9cb66cd229cf78d7c6b12f09ba438298e110`, two commits on `ad52e4eac4`. The only product change since then is the blank line back before `class _ShowFormParent`, so the drift run and the suites that read only the product, taken at `842b535ee4`, still apply.

This pull request carries the second change's commits too, so pull request 5042 lands with it.

The two commits also repair what the joined tree showed red:

- `dev/audit/harnesses/dependabot_stale_hash.py` gains a counted self-test line and a scoped step in `governance.yml`, with its read set recorded.
- The `publish` job of `ha-typing-bump.yml` reads main's lock from a named source (a `source` step giving the checkout's head, as `PINNED`), so the pin reader classifies the job. The reader is unchanged.
- `tests/entities.py` builds the bumper test's throwaway repositories through the shared helper.
- `config_flow.py` gets its blank line back, and `tests/structure_budgets.json` returns to main's `module_excess_loc` and `recorded_at`.

## Trial run

Before `HA_TYPING_AUTOMERGE` is set to `on`, run `ha-typing-bump.yml` once with `dry_run` unticked while the switch is off. A dry run skips `publish`, so it proves nothing about the merge conditions.

- At least 24 h after the release, the `publish` log must hold exactly one `REFUSED:` line: `HA_TYPING_AUTOMERGE is 'off', not 'on'`. Any other `REFUSED:` line is a condition that would also have stopped the merge.
- Before 24 h, it must also say `release-age cooldown not yet satisfied`.
- `gate` must be seen green on the pull request itself; the log does not show it.
- `status=skip-unread` or a skipped `publish` is not a trial. Run it again.

## The ruler block

The two edits of the frozen `ruler` block follow from removing the stubs package. `homeassistant_stubs` goes because nothing installs it any more. `homeassistant` joins `third_party` without a version, because its version is held in the hashed lock, and guard 2 refuses an installed release that differs from it. `threadpoolctl` leaves because the integration neither requires nor imports it. No recorded count is raised or hidden: errors stay 0 and ignores do not grow, measured in a fresh environment from the new lock, where the code before this change gives 62 errors. The lock differs from the base's by exactly those two packages. The mypy and Python pins are the same.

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
- the structure ratchet passes with its budgets equal to main's: `python3 tests/structure.py`
- 185 self-testing, 185 wired, 0 unwired (before: 1 unwired): `python3 tools/audit/seat/selftest_wiring.py --check`
- `dependabot_stale_hash self-test: 4 checks, 0 failed`: `python3 -I dev/audit/harnesses/dependabot_stale_hash.py --self-test`
- 0 raw git init or clone sites (before: 4): `python3 -I tests/throwaway_git.py --check`
- floor names, 0 missing and 0 unrecorded: `python3 tests/ha_floor.py check`

## Red checks

- `governance / instrument-self-tests` (run 52970939414, on the second change's commit `8c190ab5ae`): `UNWIRED dev/audit/harnesses/dependabot_stale_hash.py`, because `tools/ci/ha_typing_bump.py` imports it. Repaired by the new step. The cheaper detector is `selftest_wiring.py --check`, which runs locally.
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

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
