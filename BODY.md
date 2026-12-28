# hotfix: runner-calibrated stress/replay/timeout limits and O(n) mutant_guard scanner

Runner-calibrated stress, replay, and coverage timeout limits plus an O(n) replacement for the `mutant_guard.py` `_GIT_RESTORES` regex (CodeQL `py/redos` alerts #89 and #90), r2 sync of `tests/coverage_ratchet.py`'s `cap_problem` docstring with `tests/structure.py` plus removal of the retired `tools/audit/w5-partition/` fallback branch in `.github/workflows/tests.yml`, and r3 addition of `dev/audit/config/bundles.json` to `inert_reads["tests/entities.py"]` in `tests/closures.json`.

## Head

4c07356c2c8fb30273a69956d21ff1138e9121cf

Base (`origin/main`): `5316ce35843dce194572cc44c6ccf5796ab4b40a`

## Mutation proof

- `tests/stress.py`: disabling `blas_ratios` lookup in `_scenario_ratio_entry` turns Haswell `winter/tariff+cycle` at `229.15` red (`winter/tariff+cycle at 229.2x its reference vs its own budget 207.3x (recorded 69.1x x 3)`), whereas with `blas_ratios` enabled it returns `(None, None)` on Haswell and still fails on SkylakeX.
- `tests/replay.py`: grading PR #4982 job `161885683758` (`loop_ref_ms=81.76`, `loop_cpu_ratio=0.2685`) against the prior flat `0.2503` budget fails (`['loop_cpu_ratio 0.2685 over its budget 0.2503']`), whereas `COST_LOOP_CLASS_BUDGETS["install-away.json"]["lref83"]` (`0.3109`) returns `[]` and a 2x doubled `loop_cpu_ratio` fails on all 4 loop classes (`lref83`, `lref116`, `lref133`, `lref159`).
- `tests/host_probe.py`: forcing `runner_speed_factor` to `1.0` returns `60` minutes for a `45.0s` probe instead of `122` minutes.
- `dev/audit/harnesses/mutant_guard.py`: forcing `_has_git_restore` to `False` drops the `guard` defect on `subprocess.run("git -C /tmp checkout -- f.py", shell=True)` inside `finally:` (`defects=[]`).
- `tests/coverage_ratchet.py`: before restoring lines 193-194 of `cap_problem`, AST comparison against `tests/structure.py` reported `tests/coverage_ratchet.py` drifted (`2796` vs `2805` chars); after restoring them, all three grader copies match `tests/structure.py` character for character (`drifted=[]`), and `coverage_ratchet.main()` refuses a NaN `package_percent_floor` (`rc=1`) while passing the committed table (`rc=0`).
- `tests/closures.json`: removing `dev/audit/config/bundles.json` from `inert_reads["tests/entities.py"]` restores the `115`-entry list where `main` reports `INERT READS UNDER-APPROXIMATED: tests/entities.py: dev/audit/config/bundles.json`; restoring it yields `116` sorted unique entries with `closure.is_inert('dev/audit/config/bundles.json') == True`.

## Null control

- `tests/stress.py` on clean `origin/main` (`5316ce3584`) under `OPENBLAS_CORETYPE=Haswell OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`: `winter/tariff+cycle` measured `229.15` (`3.32x` vs SkylakeX `69.09`) and `winter/tariff+pv+cycle` measured `233.10` (`3.30x` vs SkylakeX `70.67`). On `OPENBLAS_CORETYPE=SkylakeX`, both scenarios stayed under `3.0x` (`148.73` and `149.43`, unpinned-thread run).
- `tests/replay.py`: before keying by `loop_ref_ms`, `install-away.json` clean draws spanned `0.1377..0.2275` across `loop_ref_ms` `75.18..173.86` with flat budget `0.2503`, refusing PR #4982 job `161885683758` (`0.2685` at `loop_ref_ms` `81.76`).
- `tests/host_probe.py`: missing or invalid `HPO_PROBE_S` returns factor `1.0` and fallback deadline `90` minutes; `tests/gate_lock.py` `wait_bound_for` stays unscaled (`2826.0` for `tests/stress.py`) when `HPO_PROBE_S` is unset.
- `dev/audit/harnesses/mutant_guard.py`: before the change, `--self-test` and `--check` passed (`530 files, 0 defect(s)`) with `_GIT_RESTORES` using nested quantifiers `(?:-[Cc]\s+\S+\s+)*`.
- `tests/coverage_ratchet.py`: `tests/mutation_table.py` and `tests/typing_ruler.py` already matched `tests/structure.py` (`2805` chars); `python3 tests/coverage_ratchet.py` passed the committed pragma cap (`10 <= 10`) before and after the docstring sync.
- `.github/workflows/tests.yml`: before removing the dead `if test -f tools/audit/w5-partition/coverage_tree.sh` branch, `python3 -I tests/layout.py --guard` reported `1 refusal(s)` (`new-reference`); after removing it, it reports `0 refusal(s)` against `5316ce35843d` and `tools/coverage/coverage_tree.sh` is the only path in the tree.
- `tests/closures.json`: at `56fa73cbe2f0` and `origin/main` (`5316ce3584`), `dev/audit/config/bundles.json` was already listed in `inert_reads["tests/class_ratchet.py"]` but absent from `inert_reads["tests/entities.py"]` (`115` entries).

## Figures

- `tests/stress.py`: `SCENARIO_BUDGET_FACTOR=3.0`, `SCENARIO_STALE_FACTOR=3.5`, `SCENARIO_WORK_FACTOR=1.80`, `SCENARIO_KERNEL_FACTOR=1.80` unchanged; Haswell 54-scenario sweep top 6 vs SkylakeX recorded: `winter/tariff+cycle` `229.15/69.09` (`3.32x`), `winter/tariff+pv+cycle` `233.10/70.67` (`3.30x`), `light_new/winter` `46.29/18.32` (`2.53x`), `winter/pv` `98.40/46.18` (`2.13x`), `winter/tariff+pv` `157.84/75.56` (`2.09x`), `winter/cycle` `170.05/84.45` (`2.01x`).
- Dual-arch proof (`OPENBLAS_CORETYPE=SkylakeX` and `OPENBLAS_CORETYPE=Haswell`): SkylakeX `winter/tariff+cycle` cap `207.27`, `winter/tariff+pv+cycle` cap `212.01`, `229.15` fails on SkylakeX; Haswell `winter/tariff+cycle` cap `687.45`, `winter/tariff+pv+cycle` cap `699.30`, `229.15` passes on Haswell, over/stale checks fire on both architectures.
- `PYTHONPATH=tests/hastub python3 -c "import sys; sys.path.insert(0, 'tests'); import replay as R; ..."` (`R.controls()`): `53 checks, 0 failed`; `COST_LOOP_RUNNER_CLASSES` (`COST_LOOP_CLASS_GAP_MS=10.0`): `lref83` `[71.42, 107.2)` cap `0.3109` (`n=45`), `lref116` `[107.2, 125.11)` cap `0.2749` (`n=7`), `lref133` `[125.11, 142.38)` cap `0.2269` (`n=44`), `lref159` `[142.38, 182.56)` cap `0.2261` (`n=65`). Unharvested columns for PR #4982 job `161885683758` stored outside `tests/replay_cost_draws.tsv` in `COST_LOOP_ONLY_DRAWS`: `run`, `event`, `created`, `jobname`, `ref_ms`, `cpu_ratio`, `peak_kib`.
- `node tools/policy/field_coverage.mjs --only replay_cuts`: `RESULT read=5 ignored=1 declared_none=0 blind=0 dead=0 refused=0 runs=6 seconds=0.9`, `FIELD COVERAGE ok`.
- `python3 tests/host_probe.py --self-test`: `HOST PROBE SELF-TEST PASSED`; `--deadline-minutes --base 60 --ceiling 130 --fallback 90 --py 3.13`: `22.12 -> 60m`, `30.00 -> 81m`, `40.00 -> 108m`, `45.00 -> 122m`, `50.00 -> 130m`, `unset -> 90m`.
- `gate_lock._wait_cases`: `9 checks, 0 failed` (`scaled=5652.0 unscaled=2826.0 recorded=2826.0`).
- `python3 dev/audit/harnesses/mutant_guard.py --self-test`: `MUTANT GUARD SELF-TEST PASSED` (3 adversarial 5000-repetition `git\t-C\t` inputs in `3.34 ms` total).
- `python3 dev/audit/harnesses/mutant_guard.py --check`: `530 files, 0 defect(s), 0 unreadable, 0 stale exemption(s), 7 exempt`.
- `tests/entities.py` `cap_problem` barrier check (direct AST comparison over `tests/structure.py`, `tests/mutation_table.py`, `tests/coverage_ratchet.py`, `tests/typing_ruler.py`): `2805` chars, `drifted=[]`; `coverage_ratchet.budget_problems` & `main()` NaN refusal: `rc_bad=1, rc_ok=0`.
- `python3 tests/coverage_ratchet.py` (no `--self-test` flag exists; default pragma check): `COVERAGE RATCHET PASSED` (`pragmas 10 <= 10`).
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 -I tests/layout.py --guard`: `layout: GUARD: 0 refusal(s) against 5316ce35843d`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 5316ce35843d (a data-file read is not seen)`.
- `PYTHONPATH=tests/hastub python3 -c "import json, sys; sys.path.insert(0, 'tests'); import closure; t=open('tests/closures.json').read(); d=json.loads(t); ent=d['inert_reads']['tests/entities.py']; assert t==json.dumps(d, indent=1, sort_keys=True)+'\n' and ent==sorted(set(ent)) and 'dev/audit/config/bundles.json' in ent and closure.is_inert('dev/audit/config/bundles.json'); print(len(ent))"`: `116`.
- `git merge-tree --write-tree HEAD <handoff/r12-owner-merge-methods-r3>`: `.github/workflows/tests.yml` auto-merges cleanly (conflict is only in `dev/governance/roles/standing-dispatch.md` on that branch).

## Red checks

- `code-scanning alert 89 (py/redos)` and `code-scanning alert 90 (py/redos)` at `dev/audit/harnesses/mutant_guard.py:193`: cause was nested repetition in `_GIT_RESTORES` regex `(?:-[Cc]\s+\S+\s+)*`; countermeasure replaces it with linear-time O(n) token scanner `_has_git_restore(line: str) -> bool` and adds adversarial `git\t-C\t` repetition self-tests in `mutant_guard.py --self-test` (cheaper detector: `--self-test` already runs in CI).
- `budget-raise-gate` (`budget_raise_gate.py file_raises` on `tests/stress_budgets.json`): flags `winter/tariff+cycle.blas_ratios.Haswell` (`None -> 229.15`) and `winter/tariff+pv+cycle.blas_ratios.Haswell` (`None -> 233.1`) as `FROZEN` new keys requiring owner approval; see `## Raise justification` (cheaper detector: `budget_raise_gate.py` already runs in `prepr.sh --body-check`).
- `tests/entities.py` (`every grader's copy of the barrier is the original, character for character`): caused on `main` `5316ce35843d` by `e287af2b2d` rewriting two docstring lines in `tests/coverage_ratchet.py`'s `cap_problem`; repaired in r2 by restoring those two lines verbatim from `tests/structure.py` (cheaper detector: the AST comparison check in `tests/entities.py` already guards all three single-file graders).
- `tests/layout.py --guard` (`new-reference` in `.github/workflows/tests.yml`): `11731e3db0` wrapped the dead `tools/audit/w5-partition/coverage_tree.sh` branch in `timeout`; repaired in r2 by calling `tools/coverage/coverage_tree.sh` directly (cheaper detector: `ci_predict.py` / `tests/layout.py --guard` runs in seconds before handoff).
- `tests / closures` (`INERT READS UNDER-APPROXIMATED: tests/entities.py: dev/audit/config/bundles.json`): `dev/audit/config/bundles.json` was missing from `inert_reads["tests/entities.py"]` in `tests/closures.json`; repaired in r3 by inserting it sorted (cheaper detector: `ci_predict.py` does not trace data-file reads under `strace`; CI's Linux `closures` / `closures-autofix` job is the standing detector).

## Raise justification

Payments tried: widening `SCENARIO_BUDGET_FACTOR` above `3.0` or raising `ratio` on `winter/tariff+cycle` (`69.09`) and `winter/tariff+pv+cycle` (`70.67`) was rejected because it weakens SkylakeX regression detection; adding optional per-row `blas_ratios.Haswell` keys preserves SkylakeX baselines (`69.09`, `70.67`), `SCENARIO_BUDGET_FACTOR=3.0`, `SCENARIO_STALE_FACTOR=3.5`, `SCENARIO_WORK_FACTOR=1.80`, and `SCENARIO_KERNEL_FACTOR=1.80`.
Architecture score: dS 0 NULL (no `custom_components/` files changed).

## Forward-carry

- PR #4982 job `161885683758` lacks harvested `run`, `event`, `created`, `jobname`, `ref_ms`, `cpu_ratio`, and `peak_kib` columns and sits in `tests/replay.py` `COST_LOOP_ONLY_DRAWS` until harvested into `tests/replay_cost_draws.tsv`. Carry: `tools/audit/seat/replay_draws.py`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
