Fix review: blocked 8944040d933105530eb9313310aaca2b722e8fbf conflict: tests/features_plan.py conflicts with origin/main 9fcab2c0e8 (#4202's appended section)

bus-nonce: a962d469b425af45a71aa3f5457b245b

## Block

- `git merge-tree --write-tree origin/main 8944040d933105530eb9313310aaca2b722e8fbf` exits 1 with `CONFLICT (content): Merge conflict in tests/features_plan.py` (ev/merge_tree.txt). Both sides append a section at the file's end. Main's `R11-OUTSIDE-HYBRID-SOURCE-P2 part 2` section comes from #4202, merged at 9fcab2c0e8, main's tip. This PR's cause-language section sits there too, including 1fac69424's `_CL_MARK` change. The conflict is off the two claim files, so no MERGE-CLAIM driver applies (fix-review.md step 13). Both LEDGER-MERGE files (`tests/structure_budgets.json`, `tests/closures.json`) resolved. The repair is a main merge that keeps both sections whole, as 77d568caf did in the last round. The next round's delta is that resolution.

## Findings

- Follow-up: carried unchanged from the 70d74875 and 59319d80 verdicts. The base `comfort_band_contradiction` issue texts have no producer left, since `comfort_band.variant_key` returns a variant key whenever a finding exists. Carry: dismissed: unreachable text, no user sees it after the first cycle; removal is a cleanup, not a defect.

## Evidence

- Round 3, a delta round over the reviewed head 59319d80f6c2b058768e0797a8f10dddb01f702e (verdict merge).
  - Head measured: 8944040d933105530eb9313310aaca2b722e8fbf, which equals the PR head via REST.
  - Merge base: fdb191b008. origin/main is 9fcab2c0e8.
  - Roles are current: the three-dot diff over dev/governance/roles/ is empty.
  - VERSION, manifest.json, RELEASE_NOTES.md and tests/golden/ are untouched: the three-dot diff over them is empty.
- The delta's own commits:
  - 869cad1b5 (da/fi/nb translations).
  - 1fac69424 (`_CL_MARK`/`_SP_MARK` extended to da/nb/fi).
  - 8944040d9 (bot closures re-record).
  - The rest are merges of main.
- Translations: every language matches strings.json key for key and placeholder for placeholder: 0 missing, 0 extra and 0 placeholder mismatches in each of en/sv/de/da/fi/nb (ev/translation_parity.txt; reviewer-built script). The new da/fi/nb issue texts are translated, and none is identical to en.
- Tests at head (`git archive` copy, PYTHONPATH=tests/hastub):
  - tests/features_surface.py: `ALL 646 FEATURE CHECKS (surface) PASSED`.
  - tests/features_plan.py: `ALL 210 FEATURE CHECKS (PLAN SEAM) PASSED`.
- Perturbation (ev/mut_da.diff): dropping the `teknisk detalje` mark from da.json's `update_failed`.
  - Killed by tests/features_surface.py: 2 checks fail, naming `da.json:update_failed` (#3798) (ev/mutsurf.tail).
  - tests/features_plan.py stays green. That is expected: its `_CL_MARK` drive reads the issue slots, not the `exceptions` key (ev/mutplan.tail).
- Production delta: translation JSON only. No Python line under custom_components/ moved in the branch's delta, so nothing widens the review.
- CI at head: `merge_train.py classify 8944040d933105530eb9313310aaca2b722e8fbf --pr 4222` printed `WAIT 8944040d933105530eb9313310aaca2b722e8fbf pending: gate red: none` (rc 3). `tests / nightly-status` is red. It is not in the owed-reds set (ev/owed_reds.txt), so it is owed no answer. The check-runs snapshot is in ev/checks.txt. The brief records the earlier ciproxy tests/features.py line-count red as main's (#4238), which is inherited.
- CI was not waited out, because the block does not depend on it.
