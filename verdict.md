Fix review: merge d74b1e1e1da5724f28473d1318dcba434b02fa3c

PR: #4799 (`fix/r12-process-flow-beta-badge`)
Reviewed head: `d74b1e1e1da5724f28473d1318dcba434b02fa3c`
Merge parents: `791146bd7b0adbb04f240f85c8180b16cb113061` (round 3 merge verdict) and `954510d617df987f472eaa025d18f43b611bc9a9` (`origin/main` at merge time, #4806)
PR baseRefOid: `954510d617df987f472eaa025d18f43b611bc9a9`
Live `origin/main`: `89df4c1b29d87e25e92ff3b0a435cff51c461535` (#4802, finder-cut artifacts, `corpus_excluded.json`, `tests/closures.json`, `class_ratchet.py.json`)
Review round: 4 (delta conflict-resolution review of main merge into round 3 approved head `791146bd7b0adbb04f240f85c8180b16cb113061`)
Governance roles diff (`merge-base...origin/main`): empty

## Summary

- `tests/card_drift.mjs` conflict resolution is clean: keeps `origin/main` comment at line 737 (`// heatpump-optimizer-card.js passed Node's 1 MiB execFileSync default at v11.0.0.`), applies shared `MAX_BUFFER = 64 << 20` across `git` (line 724), `showAt` (line 739), and `diffText` (line 888), and rethrows `ENOBUFS` in `showAt` (line 741) while still returning `null` for missing-file lookups. Reading `954510d617`'s card (`1124110` bytes; HEAD `1124746` bytes) fails with `ENOBUFS` at 1 MiB and succeeds at 64 MiB (`ev/card_drift_checks.txt`).
- `tests/golden/card_claimed_drift.txt` conflict resolution is clean: `# claims-for: 11.0.0` matches `VERSION`, all 49 active claim lines are unique with zero duplicates and zero `may-drift` entries, the 49 state names match `node tests/card_drift.mjs --list` minus `editor_schema`, there is zero overlap with `#4806`'s 49 claim lines from `954510d617`, lines 1-78 match `791146bd7b` verbatim, and `#4806`'s 10-line comment note (lines 912-921) matches `954510d617` verbatim. `env_drift.py --claims-only` exits 0 (`claims hygiene: origin/main ok`), `judgeCardClaims` returns `fails=0, notes=[], excusingCount=49`, and `claimVersionError("11.0.0", "11.0.0")` returns `null` (`ev/claims_checks.txt`).
- `node tests/card_drift.mjs origin/main` (`89df4c1b29d8`) and `node tests/card_drift.mjs 954510d617df987f472eaa025d18f43b611bc9a9` both exit 0 with `card_drift: 49 state(s) moved and claimed, 1 identical` (`editor_schema` identical). Byte-level delta analysis across all 49 claimed states against `954510d617` finds `diff_pairs=98` and `distinct_deltas=2` (333-byte normalized and 392-byte escaped pure `.pv-beta` CSS insertions, 0 bytes removed; `ev/card_drift_checks.txt`).
- `PYTHONPATH=tests/hastub python3 tests/plan_view.py && node tests/card.mjs` exits 0 (`ALL CARD CHECKS PASSED`), including `process view control (4)`, `process view switch: Process tab carries the BETA badge only when a plant is published`, and all 15 `R12 #4414/#4415/#4419/#4420/#4421/#4427/#4429` checks from `#4806` (`ev/card_mjs_summary.txt`).
- Non-conflicted PR diff across all 6 remaining files (`README.md`, `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `dev/programme/delivery/4799.md`, `docs/dashboard-card.md`, `tests/card.mjs`, `tests/doc_claims.py`) is identical (123 lines each, ignoring `@@` and `index` headers) to `8178ae9f363ace2c6a66a59ee2322d0c08012cb7..791146bd7b0adbb04f240f85c8180b16cb113061`. All `#4799` `.pv-beta` hunks and `#4806` visual/token/accessibility hunks in `heatpump-optimizer-card.js` are preserved (`ev/preserved_hunks.txt`).
- `VERSION` (`11.0.0`), `custom_components/heatpump_optimizer/manifest.json` (`11.0.0`), and `RELEASE_NOTES.md` (`## v11.0.0`) are untouched three-dot. `git merge-tree --write-tree origin/main d74b1e1e1da5724f28473d1318dcba434b02fa3c` exits 0 (`df1c56d0c9e2ded43df74ad304f22cb5eef4b177`). `python3 tests/structure.py` exits 0 (`STRUCTURE RATCHET PASSED`, 21/21 metrics within `tests/structure_budgets.json`).
- Targeted in-memory checks on `tests/card_rig.mjs` confirm wrong `claims-for` (`9.9.9`) is rejected, dropping `no_plan` leaves `excusingCount=48`, and adding `editor_schema` yields `excusingCount=50`. Both `STATELESS_EXEMPT` needles match once in `README.md:1057` and `docs/dashboard-card.md:1019` (`ev/claims_checks.txt`).

## Blocking findings

none

## Non-blocking notes

- `Note: review-round`: This is round 4 (main-merge conflict resolution delta over round 3 `merge` verdict `2b2de2dbc4401e76d1e9e1efb859d1ffc8a7db40`). No production lines changed in the merge resolution relative to `791146bd7b0adbb04f240f85c8180b16cb113061` plus `#4806`.
- `Note: ci-in-progress`: At snapshot time (`ev/ci_checks.txt`), PR #4799 (`mergeable=MERGEABLE`, `mergeStateStatus=BLOCKED`) has run `50902457351` (`prelude` `IN_PROGRESS`, `cancel-superseded` `QUEUED`) and run `50902457847` (`prelude` `SUCCESS`, `cancel-superseded` `SUCCESS`, `arch-score / arch-score` and `budget-raise-gate / budget-raise-gate` `QUEUED`, remaining jobs `SKIPPED`). Merge waits on required CI checks completing green.
- `Note: mutation-coverage`: Carried from round 3: `process view switch` checks `data-setup-view="process"` carries `.pv-beta` and `without` omits `.pv-beta`; the mutant rendering `.pv-beta` on both `setup` and `process` tabs is not directly asserted by `tests/card.mjs`. Current `processSwitchHtml` guards `m === "process"`.
- `Note: docs-consistency`: Carried from round 3: `README.md:1057` and `docs/dashboard-card.md:1019` carry the Round 12 BETA redesign notice; `docs/configuration.md:1781` references the Setup tab's Process view without a BETA note.
- `Note: review-ref-non-ff`: `refs/heads/review/4799` already points to unrelated orphan commit `94a0eef0a02e4bc79412e3f0d650150e47acd2c6` (round 1). Because this verdict commit is parentless, it is pushed to `refs/heads/probe/rev-4799-d74b1e1e` without force-pushing `refs/heads/review/4799`.

## RESULT lines

RESULT tests_card_mjs=pass exit=0
RESULT tests_card_drift_origin_main=pass exit=0 drift_states=49 identical_states=1 base=89df4c1b29d8
RESULT tests_card_drift_954510d617=pass exit=0 drift_states=49 identical_states=1 distinct_deltas=2
RESULT env_drift_claims_only=pass exit=0
RESULT tests_structure_py=pass exit=0
RESULT version_files_untouched=pass
RESULT claims_for_matches_version=pass version=11.0.0
RESULT merge_tree_origin_main=pass tree=df1c56d0c9e2ded43df74ad304f22cb5eef4b177
RESULT six_file_diff_identical=pass lines=123
RESULT mutant_default_1mib=killed code=ENOBUFS
RESULT mutant_enobufs_rethrow=pass code=ENOBUFS missing=null
RESULT mutant_wrong_claims_for=killed
RESULT mutant_drop_no_plan_excusing=48
RESULT mutant_add_editor_schema_excusing=50
RESULT preserved_pv_beta_and_4806_hunks=pass
RESULT review_ref_4799=skipped_non_ff existing=94a0eef0a02e4bc79412e3f0d650150e47acd2c6
