Fix done: ad52e4eac46d552367e43d6f1be98c066fa14075

# build-r13-ha-deps-pr3

The third dependency change is on `handoff-wip/r13-ha-deps-pr3`, on the second change at 8c190ab5ae and main at 718a1296a7. `BODY.md` and `TITLE.txt` are here. No pull request was opened, and `HA_TYPING_AUTOMERGE` was neither read nor changed.

**Needs the owner's review.** `budget_raise_gate.py` signs no edit of the frozen `ruler` block of `tests/typing_budgets.json` and reads two raises: `ruler.homeassistant_stubs` removed, and `ruler.third_party` with `homeassistant` in and `threadpoolctl` out. The spec orders both, so I did not stop for them. No count rises; `module_excess_loc` falls from 16678 to 16677.

**Left for whoever opens the pull request.** The licence box in `BODY.md` is unticked, because the statement is made by opening the request. It is the only error the body lint gives. The red history was not read here.

## The errors

62 `mypy --strict` errors in 10 files before (`mypy-before.txt`), 0 after. The count after comes from `typing_ruler.py --mypy` in a fresh environment installed from the new lock with `--require-hashes --no-deps`. No `type: ignore` was added.

40 of the 62 have one cause. Home Assistant 2026.12.4 types its schemas with `probatio` and makes `import voluptuous` resolve to it. Monthly releases carry it from 2026.9.0; the floor, 2025.6.0, requires the real `voluptuous`. `schema_lib.py` holds both.

**One cast, for the reviewer to judge.** `_fetch_weather_forecast` casts the `get_forecasts` reply to the shape Home Assistant's weather component returns. The call's own type is any JSON value. A check there would have to raise by hand the error Python raises already.

## No change in behaviour

- `tests/env_drift.py --all` against main d04c3bef18: 57 scenarios, no drift. The base's product code equals that commit's, and the base against it is clean too.
- `astdiff.txt` holds the syntax-tree comparison without annotations: 15 of 160 files differ. What differs:

| file | difference | why behaviour is the same |
|---|---|---|
| seven flow and service modules | `vol` comes from `.schema_lib` | that module runs the same `import voluptuous as vol` |
| `binary_sensor`, `button`, `sensor` | `EntityCategory` from `homeassistant.const` | same object, at the floor too |
| `coordinator`, `entity` | `DeviceInfo` and `Debouncer` from their own modules | same objects, at the floor too |
| `store` | `UnsupportedStorageVersionError` from `homeassistant.exceptions`, in the same `try` | of the monthly releases from 2025.6.0 to 2026.12.0, all from 2026.3.0 have it in both places and none before has it in either |
| `repairs` | `FlowResult` import gone, `RepairsFlowResult` under `TYPE_CHECKING` | annotations only |
| `coordinator` | the cast | `cast` returns its argument |
| `services` | the slot condition moved into `setpoint`; two guards read `setpoint is not None` | same truth value; now tested for another slot too |
| `payload` | new `PredictiveInfo` `TypedDict` | used in an annotation only |

## Tests

- At 842b535ee4: 35 scripts, all exit 0 (`suites-842b535ee4.txt`). The product code has not changed since.
- At b42d101afb: 8 scripts, all exit 0 (`suites-b42d101afb.txt`).
- At the final head, which adds only re-keyed mutation pins: `tests/entities.py`, all 3527 checks passed.

`mutants.txt` holds six mutants of the ruler, the lock and the types, all caught. Six more were caught by `tests/entities.py`: the two set-point guards, the slot condition, the switch's default, and two of the bump's time line (one of these by an error, not a red check).

`tests/closure.py record` was run for 10 scripts. It found one missing entry, which is added. The other new entries in `tests/closures.json` follow the imports and were not measured. `tests/stress.py` and the browser lane are left to CI. `prepr.sh` ran scoped at the final head and refuses one thing, the body lint. The errors it showed are repaired except the licence box; with that ticked the lint gives 0 errors.

## The delta review's points

- **N1:** done, a check reads the workflow's default; `|| 'on'` turns it red.
- **N2:** the trial-run text is not in the tree. It belongs in the second change's body, which this job does not own.
- **N3:** done, the bump's body gives the time, rounded up to the minute. No text in the tool, the workflow or decision 0011 says "24 h on every path"; the subject of commit a4435a998e does.

## A defect found, not repaired

`coordinator.py`, `_forecast_in_model_units`, at `row = dict(entry)`. One forecast row that is not a mapping fails the whole fetch when the weather entity uses other units than the model's. In model units the same row is dropped. Reproduced with a row `"x"` and a row `None`: °C keeps the good row, °F raises `ValueError` and `TypeError`. It is older than this change and needs a group.

## The spec, checked against this base

- "About 70 errors": 62.
- `tests/run.sh:670` and the listed budget lines held. `tests/entities.py`, `tools/audit/seat/cloud-setup.sh` and `.github/workflows/tests.yml` name the package too, and are changed.
- "`action.yml` line 127" is now a little lower; the gating on `stable` is as described, and the file is unchanged.
- "Dropping the override": `homeassistant` stays an override, because its requirement line now has no version and the override is what fixes the release. The lock's header listed the other overrides wrongly and is corrected.
- The recompile removed `homeassistant-stubs` and `threadpoolctl` and moved nothing else.
- `tests/ha_floor_names.json` was recorded from the 2025.6.0 wheel on PyPI, not through `gh`, because this seat may not read `home-assistant/core`. The same route reproduces the old file byte for byte.
