Design review: approve 7f7d3254b50c88d752a11ef70b16c9b2de5648e0

Second review, against `Design review: revise 795215d5be` (design-verdict/r11-seam-cycle-reporting-p2, 5aca9bb339). Read at origin/main 7a9d34db47, roster 576124696c, F at 880b015c8b and part 1's head 8b7a4d2e18.

Prior revise point (Shape 3 and Sibling sites, class-open): answered.
- The measured limit now reaches both reads of the constant. `limit = INLINE_CAP_BYTES - rest_bytes(sections)` goes through `async_bundle(..., limit=None)` into `fit_download(..., limit=None)` and `_fits(bundle, limit)`, and `capped` takes the same value as `cap`. Checked against F: `_fits` (debugger.py:652) and `capped` (:555, :559) are the only production readers of `DOWNLOAD_HEADROOM_BYTES`. `fit_download` (:701) reaches `_fits` only at :715. diagnostics.py:414 is the only production call of `async_bundle`. The note names `_fits`. At main the reader is `fit_replay` (:476), which the port replaces, and part 1's head adds none.
- The arithmetic holds. `debug` is the last key of the literal at diagnostics.py at F, so `download_bytes(bundle) + rest_bytes(sections)` is the pre-wrapper file's exact size. The difference between `debug: bundle` and `debug: None` does not depend on the keys before it at the same depth.
- The null is the one asked for. With the constant in `_fits` and `capped` measured, the same near-cap bundle comes back as the summary with no trace day dropped. That null fails at round 1's shape, and the main test passes only when the limit reaches `fit_download`.
- The test sites cited exist as described at F: debug_collect.py:787–:799 (the double count under the measured limit), :2489 `_fit` (holds through call-time `None`), nightly_ha.py:998 and d15_trace_budget.py:86.
- Redaction runs first on the sections. `_without_private_ids`, `async_redact_data` and `_without_values` (diagnostics.py:116, :143) are idempotent, so measuring after the sections' own pass is sound. The redaction-growth carry is restated to match.
- No other open design/* ref names `fit_download`, `capped`, `async_bundle` or `DOWNLOAD_HEADROOM_BYTES`.

Notes for the fixer (carried, not revise points):
- The rows weigh twice. F's `async_bundle` stores its `diagnostics` argument in the bundle (`"diagnostics": diagnostics`), and diagnostics.py:414 passes it `snapshot`. So carry 6's draw_range rows sit inside the debug bundle as well as under `coordinator`. Shape 3 says they "sit outside the debug bundle", and that is only half true. The sum stays exact. P7's re-measure and d15_trace_budget's pricing must count both copies, and the body should say whether the bundle gets the redacted or the raw snapshot. Carry: R11-SEAM-cycle-reporting-p2 (item rows-twice)
- `async_bundle` has more callers than diagnostics.py: dev/audit/harnesses/r10_diag_ages_export.py:256, r9_dbg2_selftest_price.py:113 and the tests (debug_collect.py:599, :792, :908; nightly_ha.py:997; features.py:77236). With `limit=None` resolving at call time they keep today's meaning. The fixer re-runs those that pass `entry`. Carry: R11-SEAM-cycle-reporting-p2 (item async-bundle-callers)
- Carried unchanged from round 1 and kept in the note: measure-depth, redaction-growth (restated) and p7-remeasure. Carry: R11-SEAM-cycle-reporting-p2 (item round1-carries)

Decision routed in the note (the edge to the group that lands `last_sweep`): decision: orchestrator, unchanged. It is not a revise point.
