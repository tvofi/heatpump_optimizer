Fix review: blocked 63d094e35e89b26de498b77bd787c35f2e4a1e0b test-failure: coordinator.py:464 _stored_isoformat and drift.py:153/manual_plan.py:86 break 4 tests/features.py checks; replay and mutation CI pending

Round: 2 (delta from `399b9f36002ab060fbc98b5850939b7602af87e9`)
PR: #4808 (`fix/r12-seam-kernel-time`)
Head: `63d094e35e89b26de498b77bd787c35f2e4a1e0b`
Merge base: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
Merge tree against `origin/main`: exit 0 (`d8685990866bed3362953ef505fcf10eb37a36d6`).
Protected files (`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/`): untouched.
Roles contract diff since merge base: `dev/governance/roles/fix-review.md` added step 17 (visual check for UI/SVG); N/A (no UI/SVG changes).

## Prior Round-1 `class-open` findings — resolved

All five `class-open` findings on `399b9f3600` (`wood_fuel.py:247,254,255,257,377,472,493`, `plan_step.py:69,77,78`, `debugger.py:583,584,734`), plus the additional bare wall-clock sites in `wood_fuel.py:286,406` and `debugger.py:335,337,365,377,378`, are fixed in `63d094e35e` (evidence: `evidence/r2_dst_and_mutations.txt`):

- `HASTUB_TZ=Europe/Stockholm tests/dst_checks.py`: `ALL 159 DST / QUARTER-GRID CHECKS PASSED`.
- All 5 Round-1 repro cases pass (`wood_slots_to_kw` `[5, 6]`, `step3=0.0`; `detected_wood_slots` autumn/spring true step widths; `cheaper_windows` merged runs; `covering_index` autumn fold/spring gap/`America/New_York`/numeric/empty; `debugger` `replay_window` `168.0`/`168.0` h and `fit_download` `[26.0, 24.0, 6.0]` h).
- Targeted Round-2 mutation proofs killed 11/15 directly against the DST check script, plus `wood_fuel.py:254` and `wood_fuel.py:406` proven via `ZoneInfo` `fold=0`/`fold=1` probes (`debugger.py:365,377,378` operate on fixed-offset ISO strings from `trace_encode` via `stored_instant`).
- AST scan of `wood_fuel.py`, `plan_step.py`, and `debugger.py` found no remaining live `ZoneInfo` wall-clock arithmetic/comparison defects (remaining bare operations are calendar `date()`/`hour`/`days=1`, epoch seconds, monotonic clocks, HA recorder UTC `last_updated`, or `stored_instant` fixed-offset stamps).

## Blocking findings (unchanged from Round 1)

Round 2 (`399b9f3600...63d094e35e`) touched only `debugger.py`, `plan_step.py`, `wood_fuel.py`, `tests/dst_checks.py`, and 21 deleted `tests/mutation_ledger/killed_by/` files (evidence: `evidence/delta_stat.txt`). The `tests / fast (3.14, 3/4)` failures from run `50876510813` (job `157038821947`) are NOT fixed and reproduce directly at `63d094e35e` (evidence: `evidence/r1_features_repro.txt`):

1. **`custom_components/heatpump_optimizer/coordinator.py:464` (`_stored_isoformat`)**
   - Changed from `datetime.fromisoformat(raw)` to `stored_instant(raw)` (default `naive_zone=timezone.utc`). Naive ISO strings now return UTC-aware datetimes instead of naive datetimes.
   - Breaks 3 checks in `tests/features.py` (`L53082`, `L53172`, `L53198`):
     - `a well-formed thermal-learning payload loads every key (null control)`
     - `a non-numeric snow accumulation is reset to zero, not left standing`
     - `an unparseable accumulator clock is cleared, not left standing`
   - Direct repro at `63d094e35e`: `_stored_isoformat('2026-01-02T03:04:05', None)` returns `datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)` (test expects naive `datetime(2026, 1, 2, 3, 4, 5)`).
   - Fix either passes `naive_zone=None` (preserving naive) or updates those 3 assertions if UTC-aware loading is intended.

2. **`custom_components/heatpump_optimizer/drift.py:153` (`stored_instant`) via `custom_components/heatpump_optimizer/manual_plan.py:86` (`_coerce_awareness`)**
   - `result = when if when.tzinfo is not None else when.replace(tzinfo=naive_zone)` calls `when.replace(tzinfo=None)` when `when.tzinfo is None and naive_zone is None`, which allocates a new `datetime` object in CPython.
   - Breaks `tests/features.py:60963` (`a slot's awareness is matched to the reference before anything compares them`), which asserts `_g8_mp_coerce["naive into naive"] is _g8_mp_naive_ref`.
   - Direct repro at `63d094e35e`: `manual_plan._coerce_awareness(naive, naive) is naive` is `False` (`drift.stored_instant(naive, naive_zone=None) is naive` is `False`; aware-into-aware is `True`).
   - Fix: `when if when.tzinfo is not None or naive_zone is None else when.replace(tzinfo=naive_zone)`.

## Unresolved / pending CI checks (`tests / replay`, `tests / mutation`, `card_drift`)

Note: ci-pending: Live CI on `63d094e35e` (runs `50912759988` / `50912761094`) has `prelude` and `budget-raise-gate` `success`; `arch-score`, `tests / mutation`, `tests / nightly-status`, `governance/*`, `validate/*`, `hassfest/*`, `codeql/*` are `queued`; `fast` and `replay` have not started yet.
Note: replay-red-prior: Run `50876510813` job `157038821887` (`tests / replay` at `399b9f3600`) failed `synthetic-dhw-only.json: cycle_cost` (`cpu_ratio 2.3658`, confirmation `2.3338` over budget `2.206`, `loop_cpu_ratio 0.1584`, `ref_ms 26.06`, class `ref28`). Round 2 did not target `cpu_ratio`; note also `plan_step.covering_index` now allocates `[utc_instant(s) for s in starts]` per datetime call. Re-verify on `63d094e35e` CI.
Note: mutation-red-prior: Run `50876510813` job `157037742351` (`tests / mutation` at `399b9f3600`) refused `655 unpinned site(s) against 594 at the ratchet base 8178ae9f363ace2c6a66a59ee2322d0c08012cb7, 64 of them added by this diff`. Round 2 deleted 21 stale pins (`debugger.py` 8, `plan_step.py` 5, `wood_fuel.py` 8) and lists 90 added unpinned sites for `mutation-autofix` after push; remains pending CI.
Note: instrument-bug-unrelated: In run `50876510813` job `157038821947`, `node tests/card_drift.mjs 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` reported `has no custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. Confirmed unrelated pre-existing bug: the blob at `8178ae9f363a` is `1114050` bytes (> Node `execFileSync` 1 MiB default `maxBuffer`); `showAt` in `tests/card_drift.mjs:736` catches `ENOBUFS` and returns `null`.
Note: debugger-minor: `debugger.py:902` compares `self.started_at == started_at` without `utc_instant`; low risk (local assignment), noted without blocking.

## Ratchets, claims, and privacy checks (evidence: `evidence/checks_and_ratchets.txt`)

- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (all 21 metrics `<=` budgets, `import_cycle_modules=0`, `seam_cut_total=412`).
- `GOLDEN_REF=8178ae9f363ace2c6a66a59ee2322d0c08012cb7 PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only`: `claims hygiene: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 ok`.
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: `34 file(s) with a push site, 13 guarded, 581 line(s) added since 8178ae9f363a judged, 0 refused`.
- `git merge-tree --write-tree origin/main HEAD`: exit `0` (`d8685990866bed3362953ef505fcf10eb37a36d6`).

RESULT blocking_seams=2 sites (4 tests/features.py checks)
RESULT r1_class_open_fixed=5 of 5
RESULT r2_mutation_proofs_killed=11 of 15 (+2 direct ZoneInfo fold proofs)
RESULT dst_checks=159 of 159 passed
