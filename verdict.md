Fix review: merge 6d14bfaa644ad94a9e9452ac3df5d39dc57500d7
bus-nonce: 131384f7

Reviewed commit: `6d14bfaa644ad94a9e9452ac3df5d39dc57500d7`
Prior reviewed commit: `11731e3db048007b8f37828df842173a33dd9cc6` (`origin/probe/rev-hotfix-runner-calibrated-c7deb54a`)
Merge base / `origin/main`: `5316ce35843dce194572cc44c6ccf5796ab4b40a` / `020edc4029`
Merge tree: `d0c4762dd92d6a4f2f8960f66f8d6e1cdddff07a` (rc 0, clean)
Round: 2 (review round 2 after `c7deb54a`; branch iteration r4)
Version files (`VERSION`, `manifest.json`, `RELEASE_NOTES.md`): untouched
`custom_components/` diff: empty

## Prior Blockers Resolved

1. `tests/gate_lock.py` standalone `_gl_stub_tree` with `HPO_PROBE_S=40.0`:
   - `_speed_scale()` now guards `import ci_ratchet` and `import host_probe` with `except ImportError:` and falls back to an inline finite-number parse clamped to `[1.0, 2.0]` over `_FALLBACK_PROBE_REF_S = 22.40` (and supplies `_FALLBACK_PROBE_REF_S` when `PROBE_REFERENCE_S` lacks the running `major.minor`, fixing Python 3.12 `KeyError`).
   - Verified standalone directory (`gate_lock.py` + `closure.py` only, `PYTHONPATH` unset) across `HPO_PROBE_S` values `40.0` (`1.785714`), `60.0` (`2.000000`), `""`, `bad`, `-5`, `nan`, `inf`, and `10.0` (`1.000000`), plus mocked Python 3.12 (`scale(40.0)=1.785714`, `scale(60.0)=2.500000`).
   - Verified all 6 `_gl_stub_tree` callers extracted from `tests/entities.py` (`20930`, `20989`, `21062`, `46290`, `51718`, `51766`) pass under `HPO_PROBE_S=40.0` (`_gl_run_sh_leases_stress` ok, `_gl_stress_off_pull_requests` 8/8 eq, `_gl_run_sh_wait_unrun` ok, `_mut_lease_arm` `local=(False, True)` `ci=(True, True)`, `_csel_routes` 24/24 eq, `_csel_keys` 6/6 exact match).
   - Mutation proof (`mut1`): replacing `except ImportError:` with `except LookupError:` fails standalone `gate_lock.py auto-lease` with `rc=1` and `ModuleNotFoundError: No module named 'ci_ratchet'`.

2. `tests/gate_lock.py` `--accept` with `HPO_PROBE_S=40.0`:
   - Saves and pops `HPO_PROBE_S` around the unscaled check (`"the bound is the recorded duration, else LEASE_SECONDS"`), restores in `finally`, adds explicit `HPO_PROBE_S=40.0` scaling assertion, and adds 48th check `"standalone _gl_stub_tree runs with HPO_PROBE_S=40.0 without host_probe"`.
   - Verified `PYTHONPATH=tests/hastub python3 tests/gate_lock.py --accept` passes (`48/48`, rc 0) and `PYTHONPATH=tests/hastub HPO_PROBE_S=40.0 python3 tests/gate_lock.py --accept` passes (`48/48`, rc 0).
   - Mutation proof (`mut2`): removing `os.environ.pop("HPO_PROBE_S", None)` before `bound_stress` fails `"the bound is the recorded duration, else LEASE_SECONDS"` (`recorded=2826.0 bound=5046.428571428572 unnamed=3214.2857142857147`).

## Delta & Requested Checks

- `tests/entities.py` barrier copy (`tests/coverage_ratchet.py`): PASS — AST source comparison confirms `cap_problem` is character-for-character identical across `tests/structure.py`, `tests/mutation_table.py`, `tests/coverage_ratchet.py`, and `tests/typing_ruler.py` (`2796` chars, `drifted=[]`); `tests/coverage_ratchet.py` passes (`pragmas 10 <= 10`); `tests/comment_ratchet.py` passes (`long_units_base=1908 long_units_head=1905`, `comment_ratchet: OK`).
- `tests/closures.json` `inert_reads["tests/entities.py"]`: PASS — canonical JSON (`indent=1, sort_keys=True`), sorted and unique (`116` entries), contains `dev/audit/config/bundles.json` (file exists in tree), `closure.is_inert('dev/audit/config/bundles.json')` is True; `closure.py canonical`, `no-copies`, and `selftest` (`137` pins) pass; `closure.py select --diff` reports `MODE: FULL` because `.github/workflows/tests.yml` changed.
- `dev/audit/harnesses/mutant_guard.py` ReDoS `#89`/`#90`: PASS — `re` import absent; `--self-test` passes (adversarial `git\t-C\t` repetition `2.32 ms`); `--check` passes (`530 files, 0 defect(s), 0 unreadable, 0 stale exemption(s), 7 exempt`); adversarial 10k-repetition inputs complete in `0.09..3.39 ms`; mutation proof (`mut4`, disabling `_has_git_restore` return True) fails both positive and adversarial checks.
- `tests/replay.py` controls: PASS — `controls()` `53/53` (`control:cycle_cost:loop_classes` passes `['lref83', 'lref116', 'lref133', 'lref159']`, `clean_ok=[True, True, True, True]`, `2x_red` all True, `fallback_ok=True`); `sanitiser_checks()` `145/145`; mutation proof (`mut3`, setting `lref83` budget to `0.9999`) fails `control:cycle_cost:class_rule`, `control:cycle_cost:loop_classes`, and `control:cycle_cost:draws`.
- `tests/host_probe.py --self-test`: PASS (`HOST PROBE SELF-TEST PASSED`); `--deadline-minutes` unset returns `90`; `entities.py` `host_probe` workflow regex check passes across `fast`, `arch-instrument`, `coverage`, and `closures` (`{'3.13': 22.12, '3.14': 22.4}`).
- `tests/structure.py`: PASS (`STRUCTURE RATCHET PASSED`).
- `.github/workflows/tests.yml`: stale comment fixed (`|| cov_rc=$?`); retired `tools/audit/w5-partition/` branch removed; valid YAML (`20` jobs); `tests/layout.py` and `tests/layout.py --guard` pass (`0 refusal(s)`).
- `tests/stress.py` targeted unit checks: PASS (`live_blas_arch=Haswell`, `committed_problems=[]`; rejects non-dict, `{}`, blank/whitespace keys, case-insensitive and whitespace-padded duplicate arch keys, NaN, Inf, `0.0`, negative, and bool; `scenario_verdict` returns `None` for raw `bool` in both `blas_ratios` and `ratio`; SkylakeX `69.09`/`70.67`, Haswell `229.15`/`233.1`, factors `3.0 3.5 1.8 1.8`).
- Additional checks PASS: `guard_pins.py` (`661` checks), `ci_predict.py`, `ci_ratchet.py --self-test` (`89/89`), `selftest_scope.py static` (`145` steps) and `--self-test` (`188/188`), `selftest_wiring.py --check` (`185/185`), `prelude.py --self-test` (`181/181`), `agreement_py.py --self-test` (`7/7`) and `--restore` (`29/29`), `policy_lint.mjs` (`0` errors across `58` files; `98` fixture errors / `325` pins), `tmp_paths.py --check` (`0` refused), `ref_privacy.py --check` (`0` refused) and `--self-test` (`175/175`).

## Notes

Note: gate-lock-clamp-mismatch: `tests/gate_lock.py` standalone `_speed_scale()` fallback clamps to `[1.0, 2.0]` whereas full `host_probe.runner_speed_factor()` defaults to `max_factor=2.5` (at `HPO_PROBE_S=60.0`: standalone `2.000000` vs full `2.500000`; at `40.0` both yield `1.785714`). Carry: tests/gate_lock.py
Note: budget-raise-gate-schema: `tools/policy/budget_raise_gate.py` `SCHEMA["tests/stress_budgets.json"]` omits `("*", "blas_ratios", "*")`, so `file_raises` flags `winter/tariff+cycle.blas_ratios.Haswell: None -> 229.15` and `winter/tariff+pv+cycle.blas_ratios.Haswell: None -> 233.1` (2 raises, fail-closed; requires owner approval or schema rule). Carry: tools/policy/budget_raise_gate.py
Note: stress-bool-fallback: `tests/stress.py` `_scenario_ratio_entry` returns `None` rather than falling back to `ratio` if a matching `blas_ratios` value is a raw `bool`, and `--record-budgets` does not preserve `blas_ratios` when rewriting rows. Carry: tests/stress.py
Note: replay-loop-only-draw: `tests/replay.py` `COST_LOOP_ONLY_DRAWS` entry `("161885683758", "install-away.json", 81.76, 0.2685)` remains unharvested from `tests/replay_cost_draws.tsv`, and `COST_LOOP_RUNNER_CLASSES` has no mutated-table null control distinct from `COST_CLASS_BUDGETS` (though `mut3` confirms `controls()` catches `lref83` mutations). Carry: tools/audit/seat/replay_draws.py
Note: mutant-guard-quoted-sep: `dev/audit/harnesses/mutant_guard.py` `_has_git_restore` splits on `;`, `&`, `|`, and `(` without shell-quote awareness (`git -C "a;b" checkout f.py` -> `False`). Carry: dev/audit/harnesses/mutant_guard.py
Note: stress-full-timeout: full 54-combo `tests/stress.py`, full `tests/entities.py`, and full `tests/replay.py` exceed the 10-minute review timeout on this host; targeted checks, all 6 `_gl_stub_tree` callers under `HPO_PROBE_S=40.0`, `cap_problem` parity, and `host_probe` workflow checks ran here, leaving full sweeps to CI. Carry: CI stress/entities/replay lanes
Note: round-recut: branch iteration is r4 (review round 2 after `c7deb54a`); per `fix-review.md`, a re-cut is noted from round 4. Carry: orchestrator
