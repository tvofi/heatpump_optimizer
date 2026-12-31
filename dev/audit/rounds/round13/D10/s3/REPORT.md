# D10-s3, round 13: the Platinum rules

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Cells: D10.M1 and D10.M2, axis platinum, the whole tree.

## Method

One executed check per Platinum rule, against the rule's own page. developers.home-assistant.io is blocked on this
box; the pages were read from their source: raw.githubusercontent.com/home-assistant/developers.home-assistant master, docs/core/integration-quality-scale (checklist.md, _includes/tiers.json, rules/{async-dependency,inject-websession,strict-typing}.md), fetched 2026-12-31. mypy ran from `tests/requirements-typing.txt` in its own venv.

The export holds five `._*.py` files that are not tracked at the baseline (AppleDouble debris). `tests/typing_ruler.py`
stops on them with a UnicodeDecodeError, so the ruler ran on a `git archive` of the baseline; the harnesses skip them.

## Tier table

| rule | tier | register | measured | evidence | result |
|---|---|---|---|---|---|
| async-dependency | platinum | done | done | `io_paths.py` | dep_io_events=0, blocking_calls_in_async_def=0 |
| inject-websession | platinum | done | done | `io_paths.py` | callers_injected=3 of 3, own_sessions=0 |
| strict-typing | platinum | done | **todo** | `entry_attr_types.py` | untyped_entry_attributes=4 |

`quality_scale.draft.yaml` is the baseline register with strict-typing set to `todo`. That rule needs no Home Assistant
API, so no minimum release is owed. All 54 checklist rules have a row in the right tier (`tier_table.py`).

## Finding

**D10-s3-01 (low, bug): Four class attributes holding the config entry are typed Any while the strict-typing row says none are.** At the baseline 4 class attributes that hold the config entry are annotated Any, although Home Assistant's strict-typing rule requires the typed config entry throughout and the register's row reads done and says every attribute annotation is typed.

away._AwayCoord.entry, boost._BoostCoord.entry, early_cutoff.CutoffInputs.entry and pump_arbiter.ArbiterInputs.entry are Any. Any silences mypy --strict (0 errors), and tests/doc_claims.py:untyped_entry_params walks function parameters only, so no check sees a class field. The coordinator passes self.entry into all four.

As shipped, mypy reports 0 of 4 reads of a non-existent attribute through these fields. With the fields typed it reports
4 of 4, plus one real mismatch at `early_cutoff.py:373`, where an optional entry reaches `switch_supply`.

The number is this round's; the known open entry with the same id (threadpoolctl) is a different mechanism.

Fix scope: Annotate the four fields HeatPumpOptimizerConfigEntry under TYPE_CHECKING. ArbiterInputs.entry defaults to None: drop the default, or narrow at early_cutoff.py:373, where mypy then reports one arg-type error. Extend untyped_entry_params to class fields.

Not counted: generic `owner: Any` parameters (for example `log_latch.log_held`), which take the coordinator, `hass` or
the entry alike as a key.

## Non-findings

- inject-websession holds: each of the three HTTP callers (config_flow.validate_tibber_token, coordinator._fetch_tibber_prices, open_meteo.async_refresh) sends every request through the session async_get_clientsession gives it. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s3/io_paths.py`: callers_injected=3 of 3, own_sessions=0 (perturbed 1), session_sites_ast=3, own_sessions_ast=0, foreign_http_imports=0
- async-dependency holds: the manifest dependencies (numpy, scipy) do no I/O, the rule page's own exception; a real _scoped_minimize solve and a linprog solve raise no socket, subprocess or file-open audit event. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s3/io_paths.py`: dep_io_events=0 (perturbed 388)
- no async def of the package itself calls open, time.sleep, subprocess or Path read/write directly. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s3/io_paths.py`: blocking_calls_in_async_def=0
- strict-typing, mypy half: the pinned toolchain reports no error and the package has no type: ignore. `<typing venv>/bin/python tests/typing_ruler.py --mypy (on a git archive of the baseline)`: ALL 10 typing-ruler checks PASSED; errors 0, type_ignores 0
- strict-typing, dependency half: both manifest requirements carry types (numpy py.typed, scipy scipy-stubs). `PYTHONPATH=tests/hastub D10_MYPY_PY=<typing venv>/bin/python $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s3/tier_table.py`: untyped_requirements=0
- known open D10-s3-01 (threadpoolctl ships no types) does NOT reproduce at this baseline: the manifest requires numpy and scipy only. `PYTHONPATH=tests/hastub D10_MYPY_PY=<typing venv>/bin/python $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s3/tier_table.py`: requirements=2, threadpoolctl absent, untyped_requirements=0
- the register holds exactly the current official checklist, each rule in its tier, and passes D10-criteria Q1. `PYTHONPATH=tests/hastub D10_MYPY_PY=<typing venv>/bin/python $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s3/tier_table.py`: checklist_rules=54, missing_rows=0 (perturbed 1), extra_rows=0, wrong_tier=0, q1_failures=0
- no Platinum rule waits on a Home Assistant release newer than the hacs.json floor (2025.6.0): the one rule measured todo needs only the integration's own type alias. `PYTHONPATH=tests/hastub D10_MYPY_PY=<typing venv>/bin/python $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s3/entry_attr_types.py`: untyped_entry_attributes_typed=0 with no Home Assistant API added

## Handed over from the round before

- C1: not reached here. It names Gold rules, which are D10-s2's cells.
- C2, C3: examined for this seat's cells, all three Platinum rules.

## Harnesses

- `dev/audit/rounds/round13/D10/s3/entry_attr_types.py`
- `dev/audit/rounds/round13/D10/s3/io_paths.py`
- `dev/audit/rounds/round13/D10/s3/tier_table.py`

## Unfinished

Nothing. Exposure: none.
