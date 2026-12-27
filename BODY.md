Add `P869` (`N-untranslated-splice`) and fix `P851` Spec 3's `posted-verdict` note in `dev/programme/triage/r12-roundend.md` (r2 on top of `81a6fb7a10`, base `origin/main` `5058e9d1086f91df5e33afec140ce3120f1197e2`).

Summary of r2 changes:
- **Blocker fixed (`P869`, `N-untranslated-splice`):**
  - Added `## P869:` ruling (`Verdict: ACCEPT -> R12-PROP-UNTRANSLATED-SPLICE-BARRIER`, size S, `gates_finders: false`, required class barrier) after verifying live seam state at `5058e9d108`:
    - `dev/audit/config/bugclasses.json` still lists `N-untranslated-splice` as `open`, `barrier: null`, `total: 9`, `class_rca_on_record: true` (and `_rca["R11-N-untranslated-splice"]` as `proposed`, `landed: null`); `dev/audit/rca/R11-N-untranslated-splice.md` passed the cost test by `105.3x` (`857 s/release` vs `8.1 s/release`).
    - All 18 R11 sweep seams in `services.py` (`501-504`, `831-837`, `451-466`/`923-929`, `1174-1181`, `1346-1354`, `1466-1475`) and `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`18464-18468`, `7446-7449`, `6044-6054`, `22677-22680`) are already closed after `#3821`, `#4196`, `#4222`, `#4237`, and `R12-SEAM-services-repairs-F` (`84346736a3`).
    - The Python AST barrier is already live in `tests/features_surface.py:5332-5639` (plus `6221-6257` live `simulate_plan` matrix).
    - Scoped `R12-PROP-UNTRANSLATED-SPLICE-BARRIER` (Spec 5) strictly to the remaining gaps: adding static `js-errmsg` and `js-errfield` arms directly in `tests/card.mjs` (`enumerate.py` is absent from the repo), and updating `N-untranslated-splice` and `_rca["R11-N-untranslated-splice"]` in `dev/audit/config/bugclasses.json` (distinct key from `P852`).
  - Updated Summary Triage Table + Totals line (`21` entries `P849`-`P869`: `5` `ACCEPT`, `1` `DUPLICATE` (`REJECT`), `15` `REFUSE` (`REJECT`: 3, `DEFER`: 7, `LOG`: 5)).
  - Updated `## Plan` header, Parallelism matrix, and Specs 1-4 parallelism lines to reflect all 5 `ACCEPT` groups and the shared `bugclasses.json` file (distinct keys between `P852` and `P869`).
  - Updated `## Sources Enumerated (Null Controls)` from 4 to 5 `sweep-*.md` files routed to round-end triage (`sweep-N-untranslated-splice.md` added).
- **Note fixed (`P851` Spec 3):** replaced the inaccurate claim that `merge_train.py posted-verdict` prints literal `NONE` when no prior verdict exists with its actual output (`no confirmed verdict on the bus (verdict/<n>)`, rc 1; `tools/audit/seat/merge_train.py:5191,14802-14808`).
- Added r2 bullet to `## Corrections from Pre-Triage Draft`.

## Head

`dbfc4f14e670ec599394600214810897e545f065` (parent `81a6fb7a10ad02f272dd26f6e4248f1d13116002`, base `origin/main` `5058e9d1086f91df5e33afec140ce3120f1197e2`)

## Mutation proof

n/a: documentation-only triage record (`dev/programme/triage/r12-roundend.md`, `INERT` in `tests/closure.py`); no production or instrument code modified. Negative controls run against `tools/audit/seat/roster_edit.py` confirmed `ruling_verdict(src, "P870") is None`, `RULING_CITE_RE` rejects `#P-R12-01`, and `VERDICT_LINE_RE` rejects `Verdict: **ACCEPT**`.

## Null control

Checks at `dbfc4f14e670ec599394600214810897e545f065`:
- `roster_edit.ruling_verdict` / `triage_refusal` over `P849`-`P869`: `RULING_VERDICT_OK: 21 P849-P869` (`ACCEPT`: 5, `REJECT`: 4, `DEFER`: 7, `LOG`: 5; `NEG_CONTROL_P870_NONE_OK`), matching Summary Triage Table rows and Totals line.
- `git merge-tree --write-tree origin/main HEAD`: clean (`4c7cc192bc2c123131af1192fb08fd5a72da126e`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `38 file(s) with a push site, 14 guarded, 433 line(s) added since 5058e9d1086f judged, 0 refused`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD, ledger lines added since 5058e9d1086f`.
- `python3 tests/closure.py select --diff 5058e9d1086f91df5e33afec140ce3120f1197e2`: `MODE: SCOPED -- 0 script(s) run, 44 scoped out.`
- `node tools/policy/policy_lint.mjs`: timed out (`EXIT=124` at 60 s after `fatal: Not a valid object name audit-round2-evidence` in fixture check); no policy file is touched in this diff.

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
