Fix review: blocked 11731e3db048007b8f37828df842173a33dd9cc6 test-regression: HPO_PROBE_S exported by host_probe.py breaks gate_lock.py --accept on slow runners and crashes all 6 entities.py _gl_stub_tree callers with ModuleNotFoundError
bus-nonce: c7deb54a

Reviewed commit: `11731e3db048007b8f37828df842173a33dd9cc6`
Base / `origin/main`: `5316ce35843dce194572cc44c6ccf5796ab4b40a`
Merge tree: `89df849822ee554ba2fd72100a076948731a2fd4` (exit 0, clean)
Round: 1
Roles diff (`merge-base...origin/main -- dev/governance/roles/`): empty
Version files (`VERSION`, `manifest.json`, `RELEASE_NOTES.md`): untouched

## Blockers

1. `tests/gate_lock.py:605-613` (`_speed_scale`) + `tests/host_probe.py:218` (`record_probe_env`) + `tests/entities.py:20895` (`_gl_stub_tree`):
   - `tests/host_probe.py:218` appends `HPO_PROBE_S=<dt>` to `$GITHUB_ENV` in every heavy CI job running `python3 tests/host_probe.py` (`.github/workflows/tests.yml`: `fast` line 304, `arch-instrument` line 576, `coverage` line 988, `closures` line 2245).
   - `tests/gate_lock.py:605-613` imports `host_probe` unconditionally whenever `HPO_PROBE_S` is non-empty in `os.environ`.
   - `tests/entities.py:20895` (`_gl_stub_tree`) copies only `tests/gate_lock.py` and `tests/closure.py` into a temp tree (no `tests/host_probe.py` or `tests/ci_ratchet.py`), and all six callers (`tests/entities.py:20930, 20989, 21062, 46290, 51718, 51766`) inherit `os.environ` without stripping `HPO_PROBE_S`.
   - Reproduced: running `gate_lock.py auto-lease --label t --script <scope>` inside a `_gl_stub_tree`-shaped directory containing only `gate_lock.py` and `closure.py` with `HPO_PROBE_S=40.0` exits `1` with `ModuleNotFoundError: No module named 'host_probe'` at `tests/gate_lock.py:612`.
   - Fix options: guard/fall back to `1.0` when `host_probe` (or `ci_ratchet`) cannot be imported (or inline the minimal parse/clamp), and/or copy `host_probe.py` + `ci_ratchet.py` in `_gl_stub_tree` and strip `HPO_PROBE_S` in `_gl_*` env setup where unscaled behavior is tested.

2. `tests/gate_lock.py:1442-1445`:
   - Existing acceptance check `"the bound is the recorded duration, else LEASE_SECONDS"` asserts `wait_bound_for(str(stress)) == recorded and wait_bound_for(str(unnamed)) == LEASE_SECONDS` without clearing `HPO_PROBE_S`.
   - Reproduced: `PYTHONPATH=tests/hastub python3 tests/gate_lock.py --accept` passes (`ALL 47 gate lock acceptance checks PASSED`, rc 0), whereas `PYTHONPATH=tests/hastub HPO_PROBE_S=40.0 python3 tests/gate_lock.py --accept` fails (`1 of 47 gate lock acceptance checks FAILED`, rc 1: `FAIL the bound is the recorded duration, else LEASE_SECONDS  [recorded=2826.0]`).
   - Any runner with `HPO_PROBE_S > PROBE_REFERENCE_S[py]` (22.12 s on 3.13, 22.40 s on 3.14) fails this acceptance check once `host_probe.py` writes `HPO_PROBE_S` to `$GITHUB_ENV`.

## Checks Executed

- `git merge-tree --write-tree origin/main HEAD`: rc 0 (`89df849822ee554ba2fd72100a076948731a2fd4`)
- `python3 tests/host_probe.py --self-test`: PASS (9/9 ok, rc 0)
- `PYTHONPATH=tests/hastub python3 tests/gate_lock.py --accept`: PASS (47/47 ok, rc 0)
- `PYTHONPATH=tests/hastub HPO_PROBE_S=40.0 python3 tests/gate_lock.py --accept`: FAIL (1/47 failed, rc 1)
- `_gl_stub_tree` repro (`gate_lock.py` + `closure.py` only, `HPO_PROBE_S=40.0`): FAIL (rc 1, `ModuleNotFoundError: No module named 'host_probe'`)
- `tests/replay.py` `controls()`: PASS (all controls OK, rc 0; `control:cycle_cost:loop_classes` reports `classes=['lref83', 'lref116', 'lref133', 'lref159'] clean_ok=[True, True, True, True] 2x_red={'lref83': True, 'lref116': True, 'lref133': True, 'lref159': True} fallback_ok=True`)
- `dev/audit/harnesses/mutant_guard.py --self-test`: PASS (incl. adversarial tab-`-C` repetition in 3.24 ms, rc 0)
- `dev/audit/harnesses/mutant_guard.py --check`: PASS (530 files, 0 defect(s), 0 unreadable, 0 stale exemption(s), 7 exempt, rc 0)
- `tests/structure.py`: PASS (`STRUCTURE RATCHET PASSED`, rc 0)
- `python3 -I tools/audit/seat/tmp_paths.py --check --ref HEAD`: PASS (0 refused, 0 stale allow entries)
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: PASS (38 file(s) with a push site, 14 guarded, 475 line(s) added since `5316ce35843d` judged, 0 refused)
- `python3 -I tools/policy/agreement_py.py --restore`: PASS (29 closure file(s), 29 covered, 0 missing)
- Targeted `tests/stress.py` checks (`load_budget_table`, `budget_table_problems`, `scenario_recorded_ratio`, `scenario_budget`, `scenario_verdict`, `live_blas_arch` = `Haswell`, factors `3.0, 3.5, 1.8, 1.8`, `live_solve_budget_ratio` = `387.365`): PASS
- Full `tests/stress.py`: killed after 10 min timeout (exit -1, 0 bytes buffered; CI recorded 2826 s)

## Notes

Note: budget-raise-gate-schema: `tools/policy/budget_raise_gate.py` `SCHEMA["tests/stress_budgets.json"]` omits `("*", "blas_ratios", "*")`, so `file_raises` flags `winter/tariff+cycle.blas_ratios.Haswell: None -> 229.15` and `winter/tariff+pv+cycle.blas_ratios.Haswell: None -> 233.1` as `(a pinned value the gate cannot sign as routine)` (fail-closed; requires owner approval or schema rule). Carry: tools/policy/budget_raise_gate.py
Note: stress-blas-edge-cases: `tests/stress.py` `budget_table_problems` accepts duplicate case-insensitive `blas_ratios` keys (e.g. `{"Haswell": 1.0, "haswell": 999.0}`) and empty `blas_ratios` dicts (`{}`); `scenario_verdict` accepts raw `bool` `True` (returns `(None, None)`) when called directly bypassing `load_budget_table`; `--record-budgets` overwrites rows without preserving `blas_ratios`. Carry: tests/stress.py
Note: replay-loop-only-draw: `tests/replay.py` `COST_LOOP_ONLY_DRAWS` entry `("161885683758", "install-away.json", 81.76, 0.2685)` is absent from `COST_DRAWS`, so its remaining columns cannot be re-derived in-tree; without it `lref83` (`n=44`, `[0.1800, 0.2275]`) yields `cost_centre` `0.2862` (already above `0.2685`), and with it (`n=45`) yields `0.3109` (still below 2x min `0.3600`). Spreads across the four loop classes are `1.492x`, `1.178x`, `1.358x`, `1.309x`. Carry: tools/audit/seat/replay_draws.py
Note: replay-loop-classes-nulls: `tests/replay.py` `controls()` has no mutated-table null control specifically targeting `COST_LOOP_RUNNER_CLASSES` or `COST_LOOP_CLASS_BUDGETS`, `COST_LOOP_RUNNER_CLASSES` is module-level rather than per-fixture, and `level_shift_offenders` groups `loop_cpu_ratio` by `ref_ms` classes rather than `loop_ref_ms` classes. Carry: tests/replay.py
Note: tests-yml-stale-comment: `.github/workflows/tests.yml` lines 1021-1023 still reference ``the `|| true` below`` after the step changed to capture `cov_rc` and exit on `124`/`137`; line 1043 `--py 3.13` matches `setup-python` `"3.13"`. Carry: .github/workflows/tests.yml
Note: mutant-guard-minor-parity: `dev/audit/harnesses/mutant_guard.py` `_has_git_restore` splits on `[;&|(]` unconditionally, differing from the removed regex on 2/39 synthetic cases (`git -C "a;b" checkout f.py`: old True / new False; `  git   checkout   f`: old False / new True); self-test and `--check` pass and no `re.` references remain. Carry: dev/audit/harnesses/mutant_guard.py
Note: gate-lock-py312-key: `tests/gate_lock.py:1449` indexes `ci_ratchet.PROBE_REFERENCE_S[major.minor]` directly, which raises `KeyError` on Python 3.12 (only `3.13` and `3.14` are defined; this review ran on Python 3.14.7). Carry: tests/gate_lock.py
Note: stress-full-timeout: full `tests/stress.py` exceeded the 10-minute review timeout on Haswell (exit -1, 0 bytes), so live Haswell readings for `winter/tariff+cycle` (`229.15`) and `winter/tariff+pv+cycle` (`233.1`) were not re-measured here; targeted `stress.py` unit checks passed. Carry: CI stress lane on Haswell
