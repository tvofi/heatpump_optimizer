# fix-r13-numpy-typing

VERDICT: done. Commit `4ee90bafc7b884d12eed9d67ecac354da34f4f5d` on `handoff-wip/r13-numpy-typing`, based on origin/main `1af297f6c854`.
origin/main has since moved to `5009cc8a38c4`; the branch was not rebased and nothing was re-measured there.

#5056 bumps numpy to 2.6.0 (main pins 2.5.5) and scipy-stubs to 1.18.1.3. The seven errors come with those pins.

## Fix (types only)
- runs, zone_solver, valve_store, setup_history: annotated local, then return it.
- coordinator, dhw_planner: `np.asarray` around an `np.where` result (already an ndarray, so returned as is); no added line.
- zone_learning: `np.isnan(np.asarray(columns))`, the conversion isnan did itself; parameter type unchanged.

No ignore, cast or budget change. #5056 not touched, no pull request opened.

## mypy --strict before the fix, #5056 pins
```
custom_components/heatpump_optimizer/runs.py:151: error: Returning Any from function declared to return "ndarray[tuple[Any, ...], dtype[Any]]"  [no-any-return]
custom_components/heatpump_optimizer/zone_solver.py:585: error: Returning Any from function declared to return "ndarray[tuple[Any, ...], dtype[Any]]"  [no-any-return]
custom_components/heatpump_optimizer/valve_store.py:763: error: Returning Any from function declared to return "ndarray[tuple[Any, ...], dtype[Any]]"  [no-any-return]
custom_components/heatpump_optimizer/zone_learning.py:302: error: Argument 1 to "__call__" of "_ufunc_11_bifgcm_b" has incompatible type "Sequence[ndarray[tuple[Any, ...], dtype[Any]]]"; expected "Sequence[complex | number[Any, Any] | numpy.bool[builtins.bool] | datetime64[Any] | timedelta64[Any]]"  [arg-type]
custom_components/heatpump_optimizer/dhw_planner.py:158: error: Returning Any from function declared to return "ndarray[tuple[Any, ...], dtype[Any]]"  [no-any-return]
custom_components/heatpump_optimizer/coordinator.py:2311: error: Returning Any from function declared to return "ndarray[tuple[Any, ...], dtype[Any]]"  [no-any-return]
custom_components/heatpump_optimizer/setup_history.py:122: error: Returning Any from function declared to return "ndarray[tuple[Any, ...], dtype[Any]] | None"  [no-any-return]
Found 7 errors in 7 files (checked 160 source files)
```

## typing_ruler.py --mypy at the commit, main pins
```

=== typing ruler (mypy 2.4.1, homeassistant 2026.12.4, stub-free) ===
  ok   every recorded typing count is a finite non-negative integer
  ok   interpreter is at least Python 3.14.2
  ok   requirements-typing.txt pins homeassistant
  ok   mypy is pinned at 2.4.1
  ok   homeassistant is pinned at 2026.12.4
  ..   third-party resolution (chosen by the lock, recorded not asserted)  [aiohttp==3.14.5, homeassistant==2026.12.4, numpy==2.5.5, scipy-stubs==1.18.1.1, voluptuous==0.16.0]
  ok   every third-party requirement is installed
  ok   mypy exited 0 or 1 (clean, or errors found)
  ok   production-only by construction: every error line is under custom_components/heatpump_optimizer/

########## errors by module (reported, not ratcheted) ##########
  ok   errors did not grow
  ok   type_ignores did not grow

ALL 10 typing-ruler checks PASSED
```

## typing_ruler.py --mypy at the commit, #5056 pins
```

=== typing ruler (mypy 2.4.1, homeassistant 2026.12.4, stub-free) ===
  ok   every recorded typing count is a finite non-negative integer
  ok   interpreter is at least Python 3.14.2
  ok   requirements-typing.txt pins homeassistant
  ok   mypy is pinned at 2.4.1
  ok   homeassistant is pinned at 2026.12.4
  ..   third-party resolution (chosen by the lock, recorded not asserted)  [aiohttp==3.14.5, homeassistant==2026.12.4, numpy==2.6.0, scipy-stubs==1.18.1.3, voluptuous==0.16.0]
  ok   every third-party requirement is installed
  ok   mypy exited 0 or 1 (clean, or errors found)
  ok   production-only by construction: every error line is under custom_components/heatpump_optimizer/

########## errors by module (reported, not ratcheted) ##########
  ok   errors did not grow
  ok   type_ignores did not grow

ALL 10 typing-ruler checks PASSED
```

## Other proof
- Scoped gate, GOLDEN_MODE=drift, ref 1af297f6c854: `MODE: SCOPED`, 42 scripts passed, 4 scoped out, rc 0. tests/structure.py passed inside it.
- env_drift.py --all passed; no claim file changed.

## Not run
- The scripts the gate scoped out (frontend, ha_contract, layout, md_tables, open_meteo).
- prepr.sh (no pull request is opened here).
- The red history of main was not read.
