Declare the `#3147` (`3dd3697228`) upward `synthetic-dhw-only.json` `cpu_ratio` shift in `tests/replay.py` (`COST_CUTS[6]`, factor `1.4756`), re-derive the `synthetic-dhw-only.json` table to the flat `cpu_ratio` budget `2.7082` returned by `derive_cost_classes` (keeping `COST_CLASS_BUDGETS["synthetic-dhw-only.json"]` mapped to empty class dicts for base-pinned `field_coverage.mjs`), extend `level_shift_offenders` via `_shift_explained` to catch upward shifts, invalid/wrong-direction factors, and flat CPU metrics in `COST_BUDGETS`, and guard `runner_notice` against empty keyed class maps so flat fixtures emit no bogus fallback warning.

Historical note: the ~29.6% failure rate across 793 runs could not be itemized run-by-run without `gh` (disallowed for this seat). Committed evidence (`tests/replay_cost_draws.tsv`, `dev/programme/triage/s6-batch193.md`, `dev/programme/triage/r11-roundend.md`) and live reproduction on `d7de0b05fb22349f9b7c58a4119450266cc92116` pin the remaining defect:

- `COST_CUTS` declared `#3349` (`17bb738485`, factor `0.6339`, `2026-11-08T17:14:34Z`) without declaring `#3147` (`3dd3697228`, merged `2026-11-02T03:43:18Z`, pip bump raising `threadpoolctl` 3.6.0 -> 3.7.0 and bumping `numpy`/`scipy`).
- All 19 pre-`#3147` synthetic draws sit in `1.4437-1.9586`; all 97 draws between `#3147` and `#3349` sit in `2.2558-3.5974`; both post-`#3349` draws sit in `1.5508-1.7266`. `#3147` also sped up `reference_solve` (`ref_ms` dropped from `52.2-54.6` to `45.7-48.1` ms at fixed `loop_ref_ms`), leaving `ref53` with 11 pre-`#3147` draws and 0 post-`#3147` draws.
- Scaling pre-`#3147` draws by `0.6339` alone left `ref53` at budget `1.4361` (plus any slower unbanded runner via fallback) and squeezed `ref23` (`2.5966`), `ref31` (`2.2742`), and `ref28` (`2.2059`).
- Declaring `3dd3697228` with factor `sqrt(1.4199 * 1.5334) = 1.4756` projects all 118 synthetic draws onto `1.4737-2.4884` (`1.6885x < 2.0x`). `derive_cost_classes` returns flat `{'cpu_ratio': 2.7082, 'loop_cpu_ratio': 0.1838}` (floor `1.3541`; lowest doubled `cpu` arm `2.8997`).
- `level_shift_offenders` missed `#3147` because it only checked downward shifts (`v < floor`), ignored cut `factor` direction/type/finiteness, and ignored flat CPU metrics in `COST_BUDGETS`.
- `install-away.json` shows `owner_shifts=[]` (its upward shifts around 2026-11-16..18 are explained by `2c84a85c8c`, factor `1.7719`). Read-only workflow observation: `.github/workflows/tests.yml` (untouched) pins Python 3.13 for `replay` vs 3.14 in `fast`.

## Head

c387adb5223721607763dd5d67d5fae6dd0834f1

## Mutation proof

Ran against `replay.controls()` in a temporary copy of `tests/replay.py` (with `ROOT` pinned to the worktree):

- `BASELINE`: `rc=0`, `FAILS:`
- `M1_drop_upward_shift` (`up = False`): `KILLED`, `FAILS:control:cycle_cost:level_shift`
- `M2_drop_downward_shift` (`down = False`): `KILLED`, `FAILS:control:cycle_cost:level_shift`
- `M3_drop_cut_direction` (`bool(c["factor"])`): `KILLED`, `FAILS:control:cycle_cost:level_shift`
- `M4_drop_isfinite` (dropped `math.isfinite`): `KILLED`, `FAILS:control:cycle_cost:level_shift`
- `M5_drop_isinstance` (dropped `isinstance(..., (int, float))`): `KILLED`, `TypeError: '>' not supported between instances of 'str' and 'float'`
- `M6_drop_flat_metrics` (dropped `COST_BUDGETS` CPU metrics): `KILLED`, `FAILS:control:cycle_cost:level_shift`
- `M7_drop_flat_notice_guard` (reverted `runner_notice` guard): `KILLED`, `FAILS:control:cycle_cost:runner_class_fallback`
- `M8_omit_3147_cut` (moved `3dd3697228` fixture off synthetic): `KILLED`, `FAILS:control:cycle_cost:class_rule,control:cycle_cost:draws,control:cycle_cost:level_shift`
- `M9_wrong_flat_budget` (`2.7082 -> 2.5000`): `KILLED`, `FAILS:control:cycle_cost:class_rule`

All 9 mutants killed. (An earlier `M4_drop_bool_guard` survived because `bool` values 0 and 1 never satisfy `> 1.0` or `0.0 < f < 1.0`; that redundant guard was removed and replaced by `float("inf")` and `"1.5"` checks.)

## Null control

1. Unmodified `d7de0b05fb22349f9b7c58a4119450266cc92116`, `PYTHONPATH=tests/hastub python3 tests/replay.py --fixture tests/replay/synthetic-dhw-only.json`:
   - `1 of 214 replay checks FAILED`
   - `WARNING runner class unknown: synthetic-dhw-only.json ref_ms 80.13 lies in no band of COST_RUNNER_CLASSES; graded on the FALLBACK budget {'peak_kib': 2686.0, 'loop_cpu_ratio': 0.1838, 'cpu_ratio': 1.4361} (borrowed from class ref53)`
   - `FAIL synthetic-dhw-only.json: cycle_cost  [1 offender(s): cpu_ratio 1.825 over its budget 1.436]`
   - Functional invariants (`finite`, `unit`, `state_class`, `no_default`, `agreement`, `cycle`, `not_frozen`, `away`) and all three doubled arms passed.
2. With `_shift_explained` / upward-shift detection added before updating `COST_CUTS` / `COST_BUDGETS` / `COST_CLASS_BUDGETS`, `replay.controls()` failed `control:cycle_cost:level_shift` with 3 offenders:
   - `class ref38 rests wholly on draws before the shift class ref28 shows at 2026-11-06T00:16:25Z (cpu_ratio over its cap 2.676)`
   - `class ref53 rests wholly on draws before the shift class ref28 shows at 2026-11-06T00:16:25Z (cpu_ratio over its cap 2.676)`
   - `class ref53 rests wholly on draws before the shift class ref31 shows at 2026-11-02T07:16:25Z (cpu_ratio over its cap 2.613)`
3. `python3 -I tools/audit/seat/replay_draws.py shift --no-cuts`: exits non-zero (red), while `python3 -I tools/audit/seat/replay_draws.py shift` exits 0 (`synthetic-dhw-only.json: classes examined 7 ['ref23', 'ref28', 'ref31', 'ref38', 'ref40', 'ref47', 'ref53']`).

Verification after fix:
- `replay.controls()`: `controls: 48, failed: 0` (run after removing redundant `bool` guard in `_shift_explained` and adding `inf`/`"1.5"` checks)
- `replay.sanitiser_checks` + `synthetic_reproduces()` + `closure.replay_cost_files() == replay.COST_FILES`: `146 checks, 0 failed`, `COST_FILES match: True`
- `replay.kernel_checks()` + `closure.replay_reach`: `6 checks, 0 failed`, `replay_reach: OK`
- `node tools/policy/field_coverage.mjs --only replay_cuts`: `RESULT read=5 ignored=1 declared_none=0 blind=0 dead=0 refused=0 runs=6`, `FIELD COVERAGE ok`
- `python3 tests/comment_ratchet.py`: `RESULT base=b2b4acd4708e files=243 long_units_base=2251 long_units_head=2250`, `comment_ratchet: OK`
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `PYTHONPATH=tests/hastub python3 tests/replay.py --fixture tests/replay/synthetic-dhw-only.json`: `ALL 214 replay checks PASSED` (`graded on the job's rulers: ref_ms 82.3 (class None), loop_ref_ms 182.1`, no fallback warning, clean `cpu_ratio=1.8536`, confirmation `cpu_ratio=1.8656`, `loop_cpu_ratio=0.171`, doubled arms caught). Note: this run preceded the 2-line `_shift_explained`/`bad_factors` cleanup; `replay.controls()` (their sole caller) and the 9-mutant proof ran after it.
- `PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/install-away.json --step-minutes 240` (baseline `d7de0b05fb`, 1 cycle, 371.4 s): `finite`, `unit`, `state_class`, `no_default`, `agreement`, `cycle`, `not_frozen`, `cycle_cost` all `[]` (`away` had 1 offender solely because cycle 0 precedes the `15:45Z` away command).
- Scoped suite (`tests/closure.py select --diff $(git merge-base origin/main HEAD)` selected 5 scripts: `class_ratchet.py`, `debug_collect.py`, `doc_claims.py`, `entities.py`, `features.py`):
  - `tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`
  - `tests/debug_collect.py`: `ALL 200 DEBUG COLLECT CHECKS PASSED`
  - `tests/doc_claims.py`: `ALL 476 checks PASSED`
  - `tests/entities.py` and `tests/features.py`: hit the 600 s per-command timeout on this VM (even solo for `tests/features.py` at 106,225 lines); all replay-specific assertions inside `tests/entities.py` (`controls()`, `sanitiser_checks`, `synthetic_reproduces()`, `kernel_checks()`, `COST_FILES`/`replay_reach`) were executed directly and passed; `tests/features.py` contains no `replay` references. Full runs remain for CI's sharded `fast` job.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
