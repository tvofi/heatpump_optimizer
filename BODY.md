Add the missing static JS untranslated-splice barrier arms (`js-errmsg`, `js-errfield`) to `tests/card.mjs` (`R12-PROP-UNTRANSLATED-SPLICE-BARRIER`, P869) and update `dev/audit/config/bugclasses.json` to mark `N-untranslated-splice` as `barriered` (`trigger.barriered_any: true`) and `_rca["R11-N-untranslated-splice"]` as `landed`.

No production files or closed Python/card seams are modified, and `dev/audit/rounds/round11/D14/N-untranslated-splice/enumerate.py` is not recreated.

What moved:
- `tests/card.mjs:19768-20297`: added an O(N) comment/string/regex-aware JS lexer (`lexJsForSplice`) plus `scanSpliceSites` covering:
  - `js-errmsg`: raw `.message`, `String(...)`, `.toString()`, `${...}` interpolation, `{ message }` destructuring, catch-bound parameter variants, and bare error objects passed into `L(key, vars)` outside `serviceFailureText`/`failedCall`, with `serviceFailureText` exempted after verifying it is bounded and calls `hass.localize(`.
  - `js-errfield`: `.error` property reads (including `?.`, bracket literal keys, multiline, template/fallback expressions, and one-hop same-scope alias/destructure) inside the placeholders argument of `L(key, vars)`.
  - Built-in precondition, `serviceFailureText` exemption-removal mutation control, planted live-card controls (`ManualPlan.planted` and `WhatIfPanel.run`), 26-case `js-errmsg` domain corpus, 14-case `js-errfield` domain corpus, and 16-case clean null control.
- `dev/audit/config/bugclasses.json`: updated `N-untranslated-splice` (`status: "barriered"`, `trigger.barriered_any: true`, `detector` and `barrier` citing `tests/features_surface.py:5332-5639` and `tests/card.mjs:19768-20297`) and `_rca["R11-N-untranslated-splice"]` (`status: "landed"`, `parts_missing: []`, `landed: "R12-PROP-UNTRANSLATED-SPLICE-BARRIER"`). Disclosed bounds: `_sp_cause_slots` traces at most one local assignment inside the same function; `serviceFailureText` keeps one `(err && err.message) || String(err)` fallback for rejections with no translation key or an unresolved key; `js-errmsg`/`js-errfield` do not resolve dynamic computed property keys or aliases beyond one hop.

## Head

b011ed5ab80a240632c4eaf9847eb8c00b18bc29

## Mutation proof

Running the `R12-PROP-UNTRANSLATED-SPLICE-BARRIER` block against live-card defect injections and rule-disable mutants:
- Planted `js-errmsg` defect in `ManualPlan.leaked`: `fails=1`, `FAIL js-errmsg: no raw err.message / String(err) / exception text splice outside serviceFailureText: 16366: err.message | 16366: L(..., { err })`.
- Planted `js-errfield` defect in `WhatIfPanel.run`: `fails=1`, `FAIL js-errfield: no .error field spliced into L(key, vars): 18434: L(..., { .error })`.
- Mutant disabling `msgRe` (`if (false) pushErr(...)`): `fails=3` (exemption-removal mutation control, planted live control, and `js-errmsg` domain corpus all red).
- Mutant disabling `.error` check (`if (false) pushField(...)`): `fails=2` (planted live control and `js-errfield` domain corpus both red).
- In-tree mutation control inside `tests/card.mjs`: running `scanSpliceSites(cardSrc, { prelex: liveLex, exemptServiceFailureText: false })` flags `serviceFailureText`'s fallback (`err.message` and `String(err)`).

## Null control

- Unmodified `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` passes both `js-errmsg` and `js-errfield` (`fails=0`, `687.3 ms` for the full block including 2 live-card lexes, 3 full-card scans, and all 56 corpus cases).
- All 16 clean spellings (including `failedCall`, `serviceFailureText`, `L("errors.no_answer")`, `L(CONFIG_CHECKS[key].error)`, `L("errors.could_not_save", { err: reason, error: reason })`, comments, strings, regex literals, translation-key metadata interpolation, and array literal `["message"]`) pass with 0 false positives.

## Figures

- `tests/card.mjs` full run (`node tests/card.mjs` after `PYTHONPATH=tests/hastub python3 tests/plan_view.py`): 2,389 lines logged, `ALL CARD CHECKS PASSED` (exit 0).
- `R12-PROP-UNTRANSLATED-SPLICE-BARRIER` block runtime: `687.3 ms` clean (`node` standalone extraction of `tests/card.mjs:19768-20297`).
- Domain corpus counts: 26 planted `js-errmsg` spellings caught, 14 planted `js-errfield` spellings caught, 16 clean null-control spellings passed (`tests/card.mjs:19768-20297`).
- `python3 tools/audit/fold_ledger.py check`: `fold_ledger: 88 classes, 1232 instances, 336 in-tree judge survivors (rounds [8, 10, 11]), 201 rca entries`, `0 violation(s)`.
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (measured on `5058e9d1086f`; `closure.py select` skips `tests/structure.py` because neither `tests/card.mjs` nor `dev/audit/config/bugclasses.json` is in its 148-file closure).
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=27 controls_run=25 void=1 failed=0`.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 5058e9d1086f (a data-file read is not seen)`.
- `python3 tools/audit/seat/ref_privacy.py --check`: `38 file(s) with a push site, 14 guarded, 448 line(s) added since 5058e9d1086f judged, 0 refused`.
- `PYTHONPATH=tests/hastub python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 6 script(s) run, 38 scoped out` (`class_ratchet.py`, `doc_claims.py`, `entities.py`, `plan_view.py`, `card.mjs`, `card_drift.mjs`). Note: `doc_claims.py`, `entities.py`, and `card_drift.mjs` are left to CI under VM load (`doc_claims.py` timed out at the 600 s shell limit while `card.mjs` and `structure.py` ran concurrently).

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
