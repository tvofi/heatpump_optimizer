# Review evidence for PR #4833

head: e90db99f9fd0bc644092963ff8c524fcdd9234ba
base: d7de0b05fb22349f9b7c58a4119450266cc92116
merge-base: d7de0b05fb22349f9b7c58a4119450266cc92116
round: 1
seat: local-rev-4833

## Diff and policy checks
- Three-dot files: `dev/programme/delivery/4833.md` (+1), `tests/replay.py` (+203/-136).
- `dev/governance/roles/` diff against `origin/main`: empty.
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`: untouched.
- `tests/golden/` claim files: untouched.
- `CODEOWNERS`: `tests/replay.py` is explicitly non-owned (`.github/CODEOWNERS:179`).
- `git merge-tree --write-tree origin/main HEAD`: clean (`dbc97fcdb47d41a172ecd4f1c0a9fb7591e998ec`).
- Commit history: `c387adb5223721607763dd5d67d5fae6dd0834f1` (fix), `e90db99f9fd0bc644092963ff8c524fcdd9234ba` (delivery row).
- Hygiene: PR body and diff contain zero local home paths, `Co-Authored-By`, or AI vendor names.

## Live CI state
- Head `e90db99f9fd0bc644092963ff8c524fcdd9234ba`: 68/68 check-runs green (`success` or `skipped`).
- Earlier commit `c387adb5223721607763dd5d67d5fae6dd0834f1`: 13 check-runs, 3 non-success (`sweep-self`, `gate`, `prelude`), all `cancelled` (superseded by delivery row commit). Zero owed reds.
- Live CI `tests / replay` (job `158019704961`):
  - `install-away.json`: `cpu_ratio: 940.2082`, `peak_kib: 3004.3`, `loop_cpu_ratio: 0.2037`, `ref_ms: 26.12`, `loop_ref_ms: 98.06` -> ok.
  - `synthetic-dhw-only.json`: `cpu_ratio: 2.3727`, `peak_kib: 1983.6`, `loop_cpu_ratio: 0.1403`, `ref_ms: 26.23` (class `ref28`), `loop_ref_ms: 97.92` -> ok (would have failed old `ref28` budget `2.2059`).
  - `synthetic-dhw-only.json` doubled arms: `cpu: 4.7805` (caught), `memory: 3958.6` (caught), `loop: 0.2787` (caught).

## Independent re-derivation of #3147 (3dd3697228)
- `3dd3697228dfac221f90915c6060bb8ad794e99f`: `Merge pull request #3147 from tvofi/fix/r10-deps-pip-bump` (`2026-11-02T03:43:18Z`), modified `tests/requirements-*.txt`.
- `pre` (`< 2026-11-02T03:43:18Z`): n=19, `cpu_ratio=1.4437-1.9586`, `ref_ms=22.79-54.61`, `loop_ref_ms=81.66-165.16`.
- `mid` (`[2026-11-02T03:43:18Z, 2026-11-08T17:14:34Z)`): n=97, `cpu_ratio=2.2558-3.5974`, `ref_ms=20.38-50.07`, `loop_ref_ms=75.18-172.29`.
- `post` (`>= 2026-11-08T17:14:34Z`): n=2, `cpu_ratio=1.5508-1.7266`, `ref_ms=40.22-45.90`, `loop_ref_ms=159.34-173.08`.
- Same-band geometric-midpoint ratios (`mid / pre`):
  - `ref23`: pre n=1 (`1.9586`), mid n=17 (`2.4141-3.5974`, gm `2.9469`), ratio `1.5046`, post n=0.
  - `ref28`: pre n=1 (`1.8924`), mid n=1 (`2.6870`), ratio `1.4199`, post n=0.
  - `ref31`: pre n=6 (`1.7608-1.9383`, gm `1.8474`), mid n=27 (`2.6145-3.0694`, gm `2.8328`), ratio `1.5334`, post n=0.
  - `ref53`: pre n=11, mid n=0, post n=0.
  - `ref_ms >= 44`: pre n=11 (`52.17-54.61`, loop `155.31-165.16`), mid n=48 (`45.66-50.07`, loop `152.77-162.49`), post n=1 (`45.90`, loop `159.34`).
  - `sqrt(1.4199 * 1.5334) = 1.4756`.
- Projected `cost_draws()` (118 synthetic clean draws): `1.4737-2.4884` (`1.6885x < 2.0x`).
  - `pre` projected: `1.4737-1.9991`
  - `mid` projected: `1.5604-2.4884`
  - `post` projected: `1.6922-1.8841`
  - `derive_cost_classes`: `flat={'cpu_ratio': 2.7082, 'loop_cpu_ratio': 0.1838}`, `keyed={c: {} for c in COST_RUNNER_CLASSES}`.
  - Projected doubled `cpu` arms: n=118, `2.8997-5.0858` (all > `2.7082`).
  - Chronological cut-sort sensitivity: `min=1.4736`, `max=2.4884`, budget `2.7081` (vs `2.7082` appended; 42 intermediate rounding diffs of `0.0001`).

## Targeted checks run
- `replay.controls()`: `controls: 48, failed: 0`.
- `python3 -I tools/audit/seat/replay_draws.py shift`: exit 0 (`synthetic-dhw-only.json: classes examined 7`).
- `python3 -I tools/audit/seat/replay_draws.py shift --no-cuts`: exit non-zero (14 offenders).
- `node tools/policy/field_coverage.mjs --only replay_cuts`: `RESULT read=5 ignored=1 declared_none=0 blind=0 dead=0 refused=0 runs=6`, `FIELD COVERAGE ok`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`.
- `python3 -I tools/audit/carry_audit.py check` on PR body: `0 finding item(s)`.

## Adversarial mutation and perturbation results
- `BASELINE`: `fails=[]`
- `M1_drop_upward`: KILLED (`control:cycle_cost:level_shift`)
- `M2_drop_downward`: KILLED (`control:cycle_cost:level_shift`)
- `M3_drop_direction`: KILLED (`control:cycle_cost:level_shift`)
- `M4_drop_isfinite`: KILLED (`control:cycle_cost:level_shift`)
- `M5_drop_isinstance`: KILLED (`TypeError: '>' not supported between instances of 'str' and 'float'`)
- `M6_drop_flat_metrics`: KILLED (`control:cycle_cost:level_shift`)
- `M7_drop_notice_guard`: KILLED (`control:cycle_cost:runner_class_fallback`)
- `M8_omit_3147`: KILLED (`control:cycle_cost:class_rule`, `control:cycle_cost:draws`, `control:cycle_cost:level_shift`)
- `M9_wrong_budget`: KILLED (`control:cycle_cost:class_rule`)
- Extra reviewer mutants (not in PR's claimed set):
  - `M10_neg_factor_allowed` (`0.0 < c["factor"] < 1.0` -> `c["factor"] < 1.0`): SURVIVED (`controls()` passes; `_shift_explained` itself DOES reject `-1.5` when called directly).
  - `M11_drop_evidence_check` (dropped `and c.get("evidence")`): SURVIVED (`controls()` passes; `_shift_explained` itself DOES reject `""` when called directly).
- Unrelated upward shift on flat `loop_cpu_ratio` (with `cuts=()`): caught 6/6 other classes (`loop_cpu_ratio over its cap`). Under default `COST_CUTS`, pre-existing `LOOP_CREEP_STEPS` cut `ed1cfa11e5` (`factor=1.0251`) masks it because `_shift_explained` checks direction, not magnitude.
- `_shift_explained` direct bad-factor check: rejected `None`, `True`, `False`, `0`, `0.0`, `1.0`, `-1.5`, `nan`, `inf`, `-inf`, `"1.5"`, and `evidence=""`.
- Regression checks on `synthetic-dhw-only.json` (`cpu_ratio` baseline `1.85`): `1.4x` (`2.590`) ok, `1.5x` (`2.775`) over budget `2.708`, `2.0x` (`3.700`) over budget `2.708`, `1.20` below floor (`cannot see a 2x cycle`).
- Unbanded `ref_ms=80.13`: passes on flat budget with no `WARNING` line.
- Non-finite `ref_ms=nan`: refused (`runner class unknown: ref_ms nan is not finite; no budget is assumed`).
