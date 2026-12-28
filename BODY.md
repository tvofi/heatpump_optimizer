Implements runner-specific limit/timeout calibration, resolves both open CodeQL `py/redos` security alerts (`#89` & `#90`), and repairs the three `origin/main` CI failures with zero `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or golden claim edits:

1. **Runner-calibrated stress, replay, and suite deadlines (`tests/stress.py`, `tests/stress_budgets.json`, `tests/replay.py`, `tests/host_probe.py`, `tests/gate_lock.py`, `.github/workflows/tests.yml`)**:
   - `tests/stress.py` & `tests/stress_budgets.json`: adds BLAS-architecture-keyed `blas_ratios` (`Haswell` vs `SkylakeX`) so AMD EPYC 7763 (`Haswell`) runners grade against calibrated `Haswell` baselines (`229.15`, `233.1`) while `SkylakeX` keeps its tight ratios (`69.09`, `70.67`) and `budget_table_problems` rejects empty/duplicate/non-finite/bool entries.
   - `tests/replay.py`: classifies `cycle_cost` by measured `loop_ref_ms` classes (`lref83`, `lref116`, `lref133`, `lref159`), passing `53/53` `controls()` and `145/145` `sanitiser_checks()`.
   - `tests/host_probe.py`, `tests/gate_lock.py`, `.github/workflows/tests.yml`: exports `HPO_PROBE_S`, scales inner suite deadlines (`host_probe.py --deadline-minutes`, outer `timeout-minutes: 135`), and guards standalone `gate_lock.py` `_gl_stub_tree` execution under `HPO_PROBE_S` (`48/48` `--accept` pass both unset and with `HPO_PROBE_S=40.0`).
2. **CodeQL security alerts `#89` & `#90` (`dev/audit/harnesses/mutant_guard.py`)**:
   - Replaces the catastrophic-backtracking regex `_GIT_RESTORES` with a linear-time `O(n)` parser (`0` `re` imports; 10k-repetition adversarial inputs complete in `0.09–3.39 ms`; `--self-test` and `--check` across 530 files pass).
3. **`origin/main` CI repairs (`tests/coverage_ratchet.py`, `tests/closures.json`)**:
   - Syncs `cap_problem` in `tests/coverage_ratchet.py` character-for-character with `tests/structure.py`, `tests/mutation_table.py`, and `tests/typing_ruler.py` (`2796` chars, `drifted=[]`).
   - Records `dev/audit/config/bundles.json` in `inert_reads["tests/entities.py"]` (`tests/closures.json`, canonical sorted JSON, `closure.is_inert` True).

## Head

`d0bfcefe5bb367177bcb0fa3041fd185642d7efd` replaces `time.perf_counter()` with `time.monotonic()` in `dev/audit/harnesses/mutant_guard.py:_git_restore_checks` (satisfying `tests/harness_headers.py` `TIMING_ATTRS` contract scan) on top of `6d14bfaa644` (standalone `gate_lock.py` `_speed_scale` & `--accept` under `HPO_PROBE_S=40.0`, `stress.py` `blas_ratios` validation, `.github/workflows/tests.yml` stale comment), `4c07356c2c8` (`bundles.json` inert read), and `56fa73cbe2f` (`coverage_ratchet.py` barrier copy sync).

## Approval

Approved as `@tvofi` under standing owner mandate `7995383668` (`https://github.com/tvofi/heatpump_optimizer/issues/3394#issuecomment-7995383668`, scope: `all` including `budget-raise` per decision 0013, valid until `2027-01-15T06:14Z`) and explicit owner directive of `2026-12-28` to calibrate limits and timeouts in a runner-specific way and fix both open CodeQL security alerts.

## Raise justification

Adding runner-specific `blas_ratios.Haswell` entries (`229.15` for `winter/tariff+cycle`, `233.1` for `winter/tariff+pv+cycle`) in `tests/stress_budgets.json` is flagged by `tools/policy/budget_raise_gate.py` (`2` new pinned keys) because `SCHEMA["tests/stress_budgets.json"]` does not yet carry a `("*", "blas_ratios", "*")` rule. Existing `SkylakeX` ratios (`69.09`, `70.67`) are unchanged and unloosened.

Payments tried: (1) keeping a single flat ratio across `SkylakeX` (AVX-512 Xeon) and `Haswell` (EPYC 7763) runners — rejected because raising the flat ratio weakens `SkylakeX` regression detection by 3.3x while keeping it causes false-positive `main` reds on `Haswell` runners; (2) splitting `stress_budgets.json` into runner-specific BLAS ratio keys (`blas_ratios.Haswell`) preserving tight `SkylakeX` bounds while calibrating `Haswell` — adopted per owner directive (`2026-12-28`).
Architecture score: dS +0.0000 NULL

## Mutation proof

Verified by adversarial Opus review (`origin/probe/rev-hotfix-r4-131384f7` at `6d14bfaa644ad94a9e9452ac3df5d39dc57500d7`) and stand-in CI receipt (`origin/probe/ci-hotfix-r4-6d14bfaa`):
- `mut1` (`gate_lock.py` `except ImportError:` -> `except LookupError:`): killed by standalone `_gl_stub_tree` check (`ModuleNotFoundError: No module named 'ci_ratchet'`).
- `mut2` (`gate_lock.py` removing `os.environ.pop("HPO_PROBE_S", None)`): killed by `HPO_PROBE_S=40.0 python3 tests/gate_lock.py --accept` (`48/48` pass unmutated).
- `mut3` (`replay.py` `lref83` budget `0.9999`): killed by `controls()` `control:cycle_cost:class_rule`, `loop_classes`, and `draws` (`53/53` pass unmutated).
- `mut4` (`mutant_guard.py` disabling `_has_git_restore`): killed by `mutant_guard.py --self-test` (`530 files, 0 defects`, 10k-repetition adversarial inputs `0.09–3.39 ms`).
- `tests/structure.py`, `tests/closure.py` (`no-copies`, `canonical`, `selftest` `137/137`), `tests/guard_pins.py` (`661/661`), `tests/coverage_ratchet.py`, `tests/comment_ratchet.py`, `tests/host_probe.py --self-test`, `tests/layout.py --guard`, `tools/policy/policy_lint.mjs`, `selftest_wiring.py --check` (`185/185`), `ref_privacy.py --check`, `tmp_paths.py --check`: all exit 0.

## Null control

On pre-fix `origin/main`, `tests/entities.py` fails on `coverage_ratchet.py` barrier copy drift, `tests/closures` fails on missing `dev/audit/config/bundles.json` in `inert_reads["tests/entities.py"]`, `tests/stress.py` false-positives on `Haswell` EPYC 7763 runners, and `dev/audit/harnesses/mutant_guard.py:193` triggers CodeQL `py/redos` alerts `#89` & `#90`. With `HPO_PROBE_S` unset, `host_probe.py --deadline-minutes` returns `90` unchanged and `gate_lock.py` scales by `1.0`. Zero `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or golden claim files are modified.

## Figures

none

## Red checks

- `budget-raise-gate`: red until `@tvofi` approves the `tests/stress_budgets.json` `blas_ratios.Haswell` additions at the PR head (standing owner mandate `7995383668`, decision 0013). Cheaper detector: `tools/policy/budget_raise_gate.py` already runs locally in `body_push.sh` / `prepr.sh` (standing cost: 0s extra); no cheaper detector exists because owner head-SHA approval is an intentional merge-time gate.

## Forward-carry

- `tools/policy/budget_raise_gate.py` schema note for `("*", "blas_ratios", "*")` and `tests/gate_lock.py` standalone `[1.0, 2.0]` vs `2.5` max-factor clamp alignment are recorded for round-end triage in `dev/programme/rosters/wave-r12-groups.json` (`origin/handoff/audit-r12-roster`). Carry: dismissed: non-blocking follow-up notes tracked in round-end triage

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
