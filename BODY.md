## Summary

Clears the four `mypy --strict` errors reported on `74b85c5292a3d18e67468c6443d2d9a08a99917f` (`R13-NZONE-ROOM-LAW`) by stating the actual types, with no `cast`, no `# type: ignore`, no `Any`, and no change of behaviour. None of the four errors exposed a value that can be missing at that site.

Base: `74b85c5292a3d18e67468c6443d2d9a08a99917f`
Head: `d54587cec616b24a1ecda25ff771b26b8f748616`

## Fixes

1. `custom_components/heatpump_optimizer/solve_gate.py:523` (`no-any-return`):
   The chained assignment `job = gate.yielding = asyncio.ensure_future(solve)` widened `job` through `gate.yielding: asyncio.Future[Any] | None`. Split into `job = asyncio.ensure_future(solve)` followed by `gate.yielding = job` so `job` retains its `asyncio.Future[T]` type and `await job` returns `T`.
2. `custom_components/heatpump_optimizer/room_law.py:71` (`no-any-return`):
   Typed `RoomLaw.ceilings` as `np.ndarray[tuple[int, ...], np.dtype[np.float64]]` and `RoomLaw.at`'s `rows` as `np.ndarray[tuple[int], np.dtype[np.intp]]` and return as `np.ndarray[tuple[int, ...], np.dtype[np.float64]]`. Under numpy 2.5.5 stubs, `ndarray.__getitem__(SupportsIndex)` returns `Any`, so replaced `self.ceilings[step][:, None]` with `self.ceilings[step, :, None]` and `self.ceilings[rows, step].T` with `self.ceilings[rows, [step]].T` (equivalent shape, dtype, values, and valid for negative `step`).
3. `custom_components/heatpump_optimizer/room_law.py:80` (`no-any-return`):
   Typed `_opened`'s parameters and return value as `np.ndarray[tuple[int, ...], np.dtype[np.float64]]`. The body is unchanged.
4. `custom_components/heatpump_optimizer/room_alloc.py:119` (`call-overload`):
   Typed `Day.scores` return and `_least_cost_ceilings.slope` parameter/gradient as `np.ndarray[tuple[int], np.dtype[np.float64]]`, gave `x0` type `np.ndarray[tuple[int], np.dtype[np.float64]]` via `np.asarray(start[at], dtype=float)` and `bounds` type `list[tuple[float, float]]`, and inlined `options={"maxiter": 60, "ftol": 1e-6}` so `scipy-stubs` matches `_MinimizeOptions` (removing the now-unused `_DESCENT` dict, whose inferred `dict[str, float]` did not match `_MinimizeOptions`).

## Note on mutation ledger

`RoomLaw.at`'s line was changed from `self.ceilings[step][:, None]` / `self.ceilings[rows, step].T` to `self.ceilings[step, :, None]` / `self.ceilings[rows, [step]].T`; `tests/mutation_ledger/killed_by/room_law.py/RoomLaw.at.RETURN_DEL.7531a3c0.json` was left untouched (not flagged by `entities.py`, `structure.py`, or `features_model.py`). All other mutation-ledger-pinned lines remain byte-identical.

## Verification

All head checks ran on `d54587cec616b24a1ecda25ff771b26b8f748616` with `nice -n 18`:

| Check | Command | rc | Result |
|---|---|---|---|
| base_typing | `env PYTHONDONTWRITEBYTECODE=1 nice -n 18 $HPO_TYPING_PYTHON tests/typing_ruler.py --mypy` | 1 | `3 of 12 typing-ruler checks FAILED` (4 errors: `room_law.py` 2, `room_alloc.py` 1, `solve_gate.py` 1; `call-overload` 1, `no-any-return` 3) |
| head_typing | `env PYTHONDONTWRITEBYTECODE=1 nice -n 18 $HPO_TYPING_PYTHON tests/typing_ruler.py --mypy` | 0 | `ALL 10 typing-ruler checks PASSED` (26s) |
| head_features_plan | `env PYTHONDONTWRITEBYTECODE=1 nice -n 18 python3 tests/features_plan.py` | 0 | `ALL 769 FEATURE CHECKS (PLAN SEAM) PASSED` (931s) |
| head_features_model | `env PYTHONDONTWRITEBYTECODE=1 nice -n 18 python3 tests/features_model.py` | 0 | `ALL 1253 FEATURE CHECKS (MODEL SEAM) PASSED` (280s) |
| head_structure | `env PYTHONDONTWRITEBYTECODE=1 nice -n 18 python3 tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` (39s) |
| head_entities | `env -u PYTHONDONTWRITEBYTECODE PATH=<venv>/bin:$PATH nice -n 18 python3 tests/entities.py` | 0 | `ALL 3530 ENTITY CHECKS PASSED` (783s) |
| base_golden | `env PYTHONDONTWRITEBYTECODE=1 nice -n 18 python3 tests/env_drift.py --capture <base> <tmp>/base_golden.json --all` | 0 | 57 scenarios captured (77s) |
| head_golden | `env PYTHONDONTWRITEBYTECODE=1 nice -n 18 python3 tests/env_drift.py --capture <repo> <tmp>/head_golden.json --all` | 0 | 57 scenarios captured (57s) |
| head_golden_cmp | `env PYTHONDONTWRITEBYTECODE=1 python3 cmp_golden.py` | 0 | `bytes_equal=True base_bytes=1720471 head_bytes=1720471 total=57 plan=50 coord=6 config_flow=1 diffs=0 []` (sha256 `d233da3699115fda0ec0ab3f010efdbf2f80b519c6b233d28033c7f2dfeb924f`) |

An earlier pre-commit run of `tests/entities.py` without `<venv>/bin` on `PATH` failed 1 of 3530 checks (`covtrust`, which calls plain `python`); re-running with `<venv>/bin` on `PATH` at `d54587cec6` passed all 3530 checks (`rc=0`).
