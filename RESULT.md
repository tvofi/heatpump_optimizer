Fix review: blocked ad52e4eac46d552367e43d6f1be98c066fa14075 metric-gamed: module_excess_loc: the fall from 16678 to 16677 is one deleted blank line

# review-r13-ha-deps-pr3 (first round)

**One small thing blocks; the rest is ready to merge.** `config_flow.py` lost a blank line, and the structure budget was lowered by one for it. Put the line back and restore the budget entry. This can go into the commit that is coming for `governance.yml`, and the next review is then only that delta.

I found no change in behaviour, no hidden type error and no conflict. The follow-up head `handoff-wip/r13-ha-deps-pr3b` was not up when I finished, so this verdict is for `ad52e4eac4` alone.

Reviewed: `8c190ab5ae..ad52e4eac4`. Main is `9fdad610b6`. The harnesses in `harness/` are mine, not the builder's.

## The block

`config_flow.py` had two blank lines before `class _ShowFormParent` and now has one. `tests/structure.py`, same tree otherwise:

| tree | `module_excess_loc` |
|---|---|
| base | 16678 |
| head | 16677 |
| head with the blank line back | 16678 |

So the recorded fall comes from white space alone. The message of 842b535ee4 does say that a blank line went, so nothing was concealed, but it places the line beside the `voluptuous` import, and it is not there. `fix-review.md` step 14 blocks a budget move of this kind.

**Fix:** restore the line, set `module_excess_loc` to 16678 and `recorded_at` to its old value in `tests/structure_budgets.json`, and drop the figure from the body. That puts the budget back to main's value, so it is no raise.
Carry: r13-ha-deps

## 1. Behaviour: unchanged

**The code.** I compiled both trees and compared all 6370 functions and classes, without line numbers and annotations (`cmpcode.py`). Four differ: `_fetch_weather_forecast` (the cast), `handle_assign_entity`, and the type-only classes `PredictiveInfo` and `SolvedSlice`. Outside functions, only imports and the store's exception import differ. A planted `if setpoint:` is found.

**In real Home Assistant.** `live.py` imports every module at 2025.6.0 and at 2026.12.4, for base and head. The output is the same for both trees at both releases.

| point | 2025.6.0 | 2026.12.4 |
|---|---|---|
| `vol` in the seven modules | the real `voluptuous`, same object | `probatio`, same object |
| `EntityCategory`, `DeviceInfo`, `Debouncer` | same objects as before | same objects as before |
| the store's exception | absent, as before | the same class that Home Assistant's storage raises |
| a store file from a newer version | same result as before | same result as before |

- **A set-point of 0** is accepted by the service schema, stored and returned as 0.0, before and after. I tried 28 cases of slot, entity and set-point. With another slot the set-point is ignored, as before.
- **The cast** returns its argument. A reply of any other shape fails as before.
- **Solver:** no solver function differs, so I did not repeat `env_drift.py --all`.

## 2. Typing: 0 errors, none hidden

- `typing_ruler.py --mypy`, fresh environment from the new lock: 10 of 10 checks, 0 errors. The base gives 62 errors in 10 files there.
- No new `type: ignore` and no exclusion. The one new cast is the one the builder names; without it mypy gives 7 errors.
- Expressions typed `Any`: 15397 before, 15399 after. The two are in `services.py`, from the set-point read, which was `Any` before too.
- Faults I planted in the repair flow, the set-point, `predictive_info`, `EntityCategory` and the cast are all caught.
- The six mutants in `BODY.md` on the ruler, the lock and the types give the stated results. So do the slot condition and the two re-keyed guards. I did not rerun the two on the bump workflow and its time line.
- `tests/entities.py` at this head: all 3527 checks pass. `finite_boundary`, `ha_contract`, `structure` and `ha_floor.py check` pass too.

**N1, note. An environment built from the old lock gives 29 false errors.** This seat's preinstalled one still has `homeassistant-stubs`. mypy then reads the old stubs, while guard 2 says both pins are right. It is a false red, not a false green. CI installs afresh and is not affected, but every seat with `HPO_TYPING_PYTHON` set to an old environment will see it after the merge. One check in guard 2 that refuses an installed `homeassistant-stubs`, with "rebuild from the lock", would explain it. Until then, rebuild the seat image at the merge.
Carry: r13-ha-deps

**N2, note. mypy no longer sees a wrong name on `vol`.** `probatio` answers any name, so `vol.NoSuchThing` alone gives no error, where the old package did. A name that only `probatio` has would also pass and then fail at 2025.6.0. All 12 names used today exist in the floor's `voluptuous` 0.15.2. Adding `vol` to the names `ha_floor.py` checks would close it. mypy also accepts `vol.All[str]` around `Coerce(int)`, so the new type argument proves little.
Carry: r13-ha-deps

## 3. `tests/typing_budgets.json`

For the owner's approval to cite:

> The two edits of the frozen `ruler` block follow from removing the stubs package. `homeassistant_stubs` goes because nothing installs it any more. `homeassistant` joins `third_party` without a version, because its version is held in the hashed lock, and guard 2 refuses an installed release that differs from it. `threadpoolctl` leaves because the integration neither requires nor imports it. No recorded count is raised or hidden: errors stay 0 and ignores do not grow, measured in a fresh environment from the new lock, where the code before this change gives 62 errors.

The lock differs from the base's by exactly those two packages. The mypy and Python pins are the same.

## 4. The delta review's notes

- **N1 is met.** A check reads the workflow's own default for `HA_TYPING_AUTOMERGE`.
- **N3 is met.** The bump's body states when the release is 24 h old, or that the time could not be read.
- **N2 is not in `BODY.md`.** Add these lines, for example as `## Trial run`:

> Before `HA_TYPING_AUTOMERGE` is set to `on`, run `ha-typing-bump.yml` once with `dry_run` unticked while the switch is off. A dry run skips `publish`, so it proves nothing about the merge conditions.
>
> - At least 24 h after the release, the `publish` log must hold exactly one `REFUSED:` line: `HA_TYPING_AUTOMERGE is 'off', not 'on'`. Any other `REFUSED:` line is a condition that would also have stopped the merge.
> - Before 24 h, it must also say `release-age cooldown not yet satisfied`.
> - `gate` must be seen green on the pull request itself; the log does not show it.
> - `status=skip-unread` or a skipped `publish` is not a trial. Run it again.

Carry: r13-ha-deps

## 5. Conflicts and stale counts

- The head merges cleanly with main and with 5037, 5040, 5041, 5043 and 5044. 5041 adds nothing to it.
- `tests/closures.json` is also changed by 5040 and 5044. It merges cleanly without the local merge driver too.
- No text still says the stubs are installed, outside archives. No `threadpoolctl` text is made wrong.
- `tests/entities.py` on the merge with 5043, which changes it too: all 3530 checks pass. I did not check the counts in the texts of 5037 and 5044.

## 6. The builder's found defect: real, but Home Assistant stops it first

Reproduced on main with my own test (`row.py`), 24 good rows and one bad:

| row | °C | °F, no forecast held | °F, forecast held |
|---|---|---|---|
| none bad (control) | 24 rows | 24 rows | 24 rows |
| `"x"` or `None` | bad row dropped, 24 rows | whole fetch fails, forecast made from the present weather | whole fetch fails, old forecast kept |

**What a user would see.** The plan goes on with the forecast it holds, at any age. If it holds none, it uses 48 hours of the present temperature without sun. `weather_forecast_stale_hours` rises, the log has one warning, and no repair issue appears. The fetch is tried again at every update and recovers with the first good reply.

**Which weather integrations can send such a row: none I found.** Home Assistant turns each row into a dict itself before it replies. I gave a real weather entity the same bad rows at 2025.6.0 and 2026.12.4: the service raises, in °C as well as °F. No weather integration in Home Assistant's own code replaces that step. Only custom code that replaces the `weather.get_forecasts` service could send one. So it needs no group; a one-line guard can go with the next change to that function.
Carry: dismissed: Home Assistant refuses the row first

## Not done

The workflows were read, not run. The red history, the mutation table and the browser lane are left to CI. The architecture score was not measured again.
