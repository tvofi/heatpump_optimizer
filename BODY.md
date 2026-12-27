Joins two independently reviewed round-12 documentation and translation updates onto `main`, re-merged with `origin/main` at `0e3e1740ef6ed58f5418322dc091dc8d2911876d` (23 files, 670 insertions, 382 deletions):

1. `R12-TEXT-product-strings` — `8fa82d2dd265eb85d57773d6d9532476bcc994f2` (`Fix review: merge`, 0 blockers, 8 files): aligns `strings.json` and all six shipped translations (`da`, `de`, `en`, `fi`, `nb`, `sv`) with current code behavior and option bounds, restores omitted constraint sentences and locale quoting, fixes garbled characters in `sv` `dhw_enabled`, and adds regression checks in `tests/entities.py`.
2. `R12-TEXT-docs-setup` r2 — `920181f25fcb139d5b0948382f17ea648a3dca35` (`Fix review: merge`, 0 blockers, 11 files): aligns `README.md`, `docs/setup.md`, `docs/configuration.md`, `docs/heat-curve.md`, `docs/CONTRIBUTING.md`, `docs/index.html`, `dev/audit/config/supported_installs.json`, the setup first-screen screenshot and generator, and the README figure source with current code behavior; completes the setup-page and Options-page Modbus pre-fill lists; notes the `zone_groups` refusal in `sysid.py:seed_from_plant()`; and adds shipped-language count and named-list checks to `tests/doc_claims.py`.

Re-merge and repair commits on top of `40e45671a7a39ff10eaee96ea52c24385e548681`: `5a6dcbbf6f5be1670ee3f0c0c935d9ea2b43cedd` merges `origin/main` (`0e3e1740ef6ed58f5418322dc091dc8d2911876d`) and combines the `tests/doc_claims.py:tree_count_facts()` docstring; `369cc16c18b43133044b19c6c8f0f623598353fb` updates `tests/features.py` (`_RT_QUOTED_SPEC`) to match straight double quotes and German low-high quotes (plus straight single quotes) for `dhw_windows` examples after `#4547`, and re-records `dev/audit/rounds/round4/D6/claims.{json,md}` (`C108`: 116 -> 117 relative links).

Excluded from this batch:
- `R12-TEXT-docs-mechanics` r2 (`c7a4891f8d2aa013c1379079e7be3ec84b68f1a9`): left for a follow-up batch after rebase due to conflicts with `R12-TEXT-docs-setup`.

No production Python modules, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, `.github/`, `CODEOWNERS`, or `*_budgets.json` files are modified.

## Head

`369cc16c18b43133044b19c6c8f0f623598353fb`

## Mutation proof

Each included branch passed independent review (`Fix review: merge`, 0 blockers) and brought regression checks in `tests/entities.py` and `tests/doc_claims.py`. The repair commit `369cc16c18b43133044b19c6c8f0f623598353fb` updates `_RT_QUOTED_SPEC` in `tests/features.py` so the UI-example check matches straight single, straight double, and German low-high quotes instead of returning `0/0`; the regex was tested directly on planted examples in all three quote styles plus all 7 shipped catalogues (`2/2` valid specs found in all 7 files).

## Null control

Base commit `0e3e1740ef6ed58f5418322dc091dc8d2911876d` holds `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, and all `*_budgets.json` unchanged relative to `369cc16c18b43133044b19c6c8f0f623598353fb`:

- `tests/features.py` `_RT_QUOTED_SPEC` probe across `strings.json` and all 6 translations -> 2 unique examples found across all 7 files, both `is_valid_spec=True`; planted single/double/German quotes each match
- Catalogue R12 leaf probe across `strings.json` and all 6 translations -> 0 straight single-quote example spans, 0 stray non-Latin script hits, `no_plan_after_start` present in all 7 files
- `dev/audit/rounds/round4/D6/claims.py` -> `125` extracted, `123` true, `0` false, `0` stale, `2` unverifiable (`C108`: 117 relative links, `broken=[]`)
- `python3 -I tests/structure.py` -> `STRUCTURE RATCHET PASSED` (0 budget raises)
- `python3 -I tests/closure.py no-copies` -> `closure: no test file defines a symbol production also defines`
- `python3 -I tests/env_drift.py --claims-only origin/main` -> `claims hygiene: origin/main ok`
- `python3 -I tests/doc_claims.py` -> 488/489 checks passed; the lone failure (`F - buffer (toggles buffer): no plan`) followed `ProcessWorkerTimeout: process worker gave no reply within 1800 s` under heavy host contention (load avg 27-36), while `tests/doc_claims.py` passed in 326 s in CI run `52139652277` and `tests/entities.py --sample` passed in 980 s in the same run
- `python3 -I tools/audit/seat/ref_privacy.py --check --base origin/main --head HEAD` -> 5005 added lines judged; 1 local false positive on `translations/fi.json:423` (the assistant JSON format tag matched the container login name), 0 real leaks

## Figures

- `python3 -I tests/structure.py`
- `python3 -I tests/closure.py no-copies`
- `python3 -I tests/env_drift.py --claims-only origin/main`
- `python3 -I tests/doc_claims.py`
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`
- `python3 -I tools/audit/seat/ref_privacy.py --check --base origin/main --head HEAD`

## Red checks

- `tests / fast (3.14, 2/4)` (run `52139652277`, prior head `40e45671a7a39ff10eaee96ea52c24385e548681`): `tests/features.py:6320` failed `every window spec the UI text tells the user to type is accepted by the form (0/0)` because `#4547` switched `dhw_windows` examples from straight single quotes to locale double/German quotes. Fixed in `369cc16c18b43133044b19c6c8f0f623598353fb` by updating `_RT_QUOTED_SPEC` to match straight single, straight double, and German low-high quotes.
- `tests / fast (3.14, 4/4)` (run `52139652277`, prior head `40e45671a7a39ff10eaee96ea52c24385e548681`): `tests/harness_headers.py` failed because `dev/audit/rounds/round4/D6/claims.{json,md}` was stale (`C108` 116 vs 117 relative links). Fixed in `369cc16c18b43133044b19c6c8f0f623598353fb` by re-recording via `dev/audit/rounds/round4/D6/claims.py`.
- `gate` (runs `52139652277` and `52139666806`, cancelled in `52139655213`): rolled up the two `fast` failures above (and run-in-progress ordering). Re-run on `369cc16c18b43133044b19c6c8f0f623598353fb`.
- `tests / nightly-status` (run `52139652277`): unrequired nightly status check reporting scheduled `slow` failure in run `52033890447` on `main` (`aa618b5`), outside this PR.
- `governance / instrument-self-tests` (run `52139652277`): cancelled after 45m16s during `Show the pre-PR self-check refusing its own fixtures`; unrelated to this PR.
- `code-scanning alert 89 (py/redos)` (`dev/audit/harnesses/mutant_guard.py:193`): pre-existing open alert on `origin/main`; `mutant_guard.py` is untouched by this PR.
- `code-scanning alert 90 (py/redos)` (`dev/audit/harnesses/mutant_guard.py:193`): pre-existing open alert on `origin/main`; `mutant_guard.py` is untouched by this PR.

## Approval

Not required on code-owner paths: none of the 23 modified files match `.github/CODEOWNERS`, and no `*_budgets.json` file is raised or modified. Both included branches carry `Fix review: merge` with 0 blockers.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
