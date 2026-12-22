Fix review: merge e90db99f9fd0bc644092963ff8c524fcdd9234ba
bus-nonce: 83e9214b0ec50c527ec766230f062e29

Round 1 review at `e90db99f9fd0bc644092963ff8c524fcdd9234ba` (base `d7de0b05fb22349f9b7c58a4119450266cc92116`, PR diff touches only `tests/replay.py` and `dev/programme/delivery/4833.md`; neither is code-owned per `.github/CODEOWNERS:179`).

RESULT head=e90db99f9fd0bc644092963ff8c524fcdd9234ba checks=68/68_green merge_tree=clean
RESULT controls=48/48 replay_draws_shift=ok replay_draws_no_cuts=red field_coverage=ok tmp_paths=ok
RESULT mutations_pr=9/9_killed mutations_extra_survivors=M10_neg_factor_allowed,M11_drop_evidence_check
RESULT rederive_3147=1.4756 projected_span=1.4737-2.4884 flat_budget=2.7082 ci_replay_ref28=2.3727_ok_doubled_4.7805_caught

Verification summary:
- Re-derived `#3147` (`3dd3697228`, `2026-11-02T03:43:18Z`, `tests/requirements-*.txt` pip bump): pre n=19 (`1.4437-1.9586`), mid n=97 (`2.2558-3.5974`), post n=2 (`1.5508-1.7266`). Same-band geometric-midpoint ratios `ref23=1.5046`, `ref28=1.4199`, `ref31=1.5334`; `sqrt(1.4199 * 1.5334) = 1.4756`. Projected across all 118 synthetic draws: `1.4737-2.4884` (`1.6885x < 2.0x`), deriving flat `cpu_ratio=2.7082` (floor `1.3541`; lowest projected doubled `cpu` arm `2.8997`).
- Live CI `tests / replay` (job `158019704961`) drew `cpu_ratio=2.3727` on `ref_ms=26.23` (`ref28`) — above the prior `ref28` budget (`2.2059`) and below `2.7082`, with the doubled `cpu` arm (`4.7805`) caught.
- Keeping `COST_CLASS_BUDGETS["synthetic-dhw-only.json"]` mapped to empty class dicts preserves compatibility with `tools/policy/field_coverage.mjs`.
- Re-ran all 9 mutations named by the PR in a scratch copy of `tests/replay.py`: all 9 killed. Verified directly that `_shift_explained` rejects `None`, `True`, `False`, `0`, `0.0`, `1.0`, `-1.5`, `nan`, `inf`, `-inf`, `"1.5"`, and empty `evidence`.
- Confirmed unrelated upward `loop_cpu_ratio` shift (with `cuts=()`) flags 6/6 other classes; `1.5x` (`2.775`) and `2.0x` (`3.700`) regressions from `1.85` fail; `1.20` fails floor check; unbanded `ref_ms=80.13` emits no warning; `ref_ms=nan` is still refused.
- Policy checks: `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/` claim files, and `dev/governance/roles/` are untouched. Earlier commit `c387adb522` had only 3 cancelled jobs (`sweep-self`, `gate`, `prelude`); zero owed reds. PR body and diff are free of local home paths, `Co-Authored-By`, and AI vendor names.

Note: test-gap: `controls()` does not test a negative `factor` or empty `evidence` in `_shift_explained` (extra reviewer mutants `M10_neg_factor_allowed` and `M11_drop_evidence_check` survived, though `_shift_explained` itself rejects `-1.5` and `""`).
Carry: dismissed: evidence, not a finding
Note: test-gap: `_shift_explained` checks direction rather than cut magnitude against shift magnitude, so a pre-existing `1.0251x` `LOOP_CREEP_STEPS` cut (`ed1cfa11e5`) masks a planted `3x` upward `loop_cpu_ratio` shift under default `COST_CUTS` (outside this diff's change).
Carry: dismissed: evidence, not a finding
Note: comment-precision: `COST_CUTS[6]` states post-`#3147` `ref_ms` dropped to `45.7-48.1 ms`, while all 48 `mid` draws with `ref_ms >= 44` span `45.66-50.07 ms` (7 jobs read `48.14-50.07 ms`); appending `3dd3697228` after later cuts shifts 42 rounded intermediate values by `0.0001` (`2.7081` chronological vs `2.7082` appended).
Carry: dismissed: evidence, not a finding
